#!/usr/bin/python3
import os, re, json, urllib.parse, urllib.request, subprocess, threading, difflib, math, colorsys, shutil
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, GLib, Gdk

APP_NAME = "Painel de Mídia Remota"
APP_ID = "org.paineldemidiaremota.app"
ADB = shutil.which("adb") or "/usr/bin/adb"
CONFIG_DIR = os.path.expanduser("~/.config/painel-de-midia-remota")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
CACHE = os.path.expanduser("~/.cache/painel-de-midia-remota")
os.makedirs(CACHE, exist_ok=True)

def load_settings():
    defaults = {"android_device": ""}
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        if isinstance(saved, dict):
            defaults.update({k: v for k, v in saved.items() if k in defaults and isinstance(v, str)})
    except (OSError, ValueError):
        pass
    return defaults

SETTINGS = load_settings()

def detect_android_device():
    configured = SETTINGS.get("android_device", "").strip()
    result = subprocess.run([ADB, "devices"], capture_output=True, text=True, timeout=5)
    devices = []
    for line in result.stdout.splitlines()[1:]:
        fields = line.split()
        if len(fields) >= 2 and fields[1] == "device":
            devices.append(fields[0])
    if configured:
        if configured in devices:
            return configured
        # ADB over Wi-Fi pode ainda não estar conectado; tenta conectar o serial configurado.
        if ":" in configured:
            subprocess.run([ADB, "connect", configured], capture_output=True, text=True, timeout=5)
            check = subprocess.run([ADB, "-s", configured, "get-state"], capture_output=True, text=True, timeout=5)
            if check.returncode == 0 and check.stdout.strip() == "device":
                return configured
        raise RuntimeError("O dispositivo configurado não está conectado: " + configured)
    if len(devices) == 1:
        return devices[0]
    if len(devices) == 0:
        raise RuntimeError("Nenhum dispositivo Android encontrado pelo ADB.")
    raise RuntimeError("Mais de um Android conectado. Defina android_device em config.json.")

def adb(*args):
    serial = detect_android_device()
    return subprocess.run([ADB, "-s", serial, "shell", *args], capture_output=True, text=True, timeout=6).stdout

class PainelMidiaRemota(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        self.updating = False
        self.art_key = None
        self.window = None
        self.theme_file = os.path.expanduser("~/.config/painel-de-midia-remota/theme.json")
        self.theme = {"outer": "#20232b", "inner": "#242832", "visualizer": "synthwave"}
        try:
            with open(self.theme_file, "r", encoding="utf-8") as f:
                saved = json.load(f)
            for key in ("outer", "inner"):
                if isinstance(saved.get(key), str) and re.fullmatch(r"#[0-9a-fA-F]{6}", saved[key]):
                    self.theme[key] = saved[key]
            if saved.get("visualizer") in ("classic", "synthwave", "mirror", "wave", "neon", "pulse"):
                self.theme["visualizer"] = saved["visualizer"]
        except Exception:
            pass
        self.css_provider = None

    def do_activate(self):
        if self.window:
            self.window.present()
            return
        self.window = Gtk.ApplicationWindow(application=self, title=APP_NAME)
        self.window.set_default_size(760, 430)
        self.window.set_resizable(True)
        self.window.connect("close-request", self.on_close_request)

        self.css_provider = Gtk.CssProvider()
        self.apply_theme()

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        root.set_margin_top(18); root.set_margin_bottom(18)
        root.set_margin_start(20); root.set_margin_end(20)
        self.window.set_child(root)

        theme_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        theme_row.set_halign(Gtk.Align.END)
        theme_button = Gtk.Button(label="Tema")
        theme_button.set_tooltip_text("Escolher as cores do painel")
        theme_button.connect("clicked", self.open_theme_dialog)
        theme_row.append(theme_button)
        root.append(theme_row)

        shell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        shell.add_css_class("player-shell")
        root.append(shell)

        content = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        content.set_halign(Gtk.Align.CENTER)
        shell.append(content)

        cover_frame = Gtk.Box()
        cover_frame.add_css_class("cover-frame")
        content.append(cover_frame)
        self.cover = Gtk.Picture()
        self.cover.set_size_request(230, 230)
        self.cover.set_content_fit(Gtk.ContentFit.COVER)
        self.cover.set_can_shrink(True)
        cover_frame.append(self.cover)

        info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        info.set_valign(Gtk.Align.CENTER)
        info.set_size_request(390, -1)
        content.append(info)

        self.app_label = Gtk.Label(label="AGUARDANDO APLICATIVO")
        self.app_label.add_css_class("app-name")
        self.app_label.set_xalign(0)
        info.append(self.app_label)

        self.track = Gtk.Label(label="Aguardando reprodução")
        self.track.add_css_class("track-title")
        self.track.set_wrap(True)
        self.track.set_xalign(0)
        self.track.set_justify(Gtk.Justification.LEFT)
        info.append(self.track)

        self.artist_label = Gtk.Label(label="")
        self.artist_label.add_css_class("artist-album")
        self.artist_label.set_xalign(0)
        self.artist_label.set_wrap(True)
        info.append(self.artist_label)

        self.album_label = Gtk.Label(label="")
        self.album_label.add_css_class("artist-album")
        self.album_label.set_xalign(0)
        self.album_label.set_wrap(True)
        info.append(self.album_label)

        self.is_playing = False
        self.visualizer_phase = 0.0
        self.visualizer = Gtk.DrawingArea()
        self.visualizer.set_content_width(390)
        self.visualizer.set_content_height(54)
        self.visualizer.set_hexpand(True)
        self.visualizer.set_draw_func(self.draw_visualizer)
        info.append(self.visualizer)

        controls_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        controls_row.set_halign(Gtk.Align.CENTER)
        controls_row.add_css_class("transport")
        shell.append(controls_row)

        for icon, key, tip, style in [
            ("media-skip-backward-symbolic", "previous", "Faixa anterior", ""),
            ("media-playback-start-symbolic", "play-pause", "Reproduzir ou pausar", "play"),
            ("media-skip-forward-symbolic", "next", "Próxima faixa", ""),
        ]:
            b = Gtk.Button.new_from_icon_name(icon)
            b.set_tooltip_text(tip)
            if key == "play-pause":
                self.play_button = b
            if style:
                b.add_css_class(style)
            b.connect("clicked", self.media_action, key)
            controls_row.append(b)

        self.audio_button = Gtk.Button.new_from_icon_name("audio-speakers-symbolic")
        self.audio_button.add_css_class("route-button")
        self.audio_button.set_tooltip_text("Ouvir no celular")
        self.audio_button.set_halign(Gtk.Align.CENTER)
        self.audio_button.connect("clicked", self.toggle_audio_route)
        root.append(self.audio_button)

        self.connection = Gtk.Label(label="")
        self.window.present()
        self.refresh()
        GLib.timeout_add_seconds(3, self.refresh)
        GLib.timeout_add(40, self.animate_visualizer)

    def apply_theme(self):
        outer = self.theme["outer"]
        inner = self.theme["inner"]
        r, g, b = (int(inner[i:i+2], 16) / 255.0 for i in (1, 3, 5))
        hue, saturation, lightness = colorsys.rgb_to_hls(r, g, b)
        # Cor na mesma família cromática do fundo, mas com luminosidade oposta.
        # Evita preto/branco puros e mantém a mesma cor nos três textos.
        saturation = max(0.28, min(0.58, saturation * 0.78 + 0.18))
        text_lightness = 0.30 if lightness > 0.52 else 0.76
        tr, tg, tb = colorsys.hls_to_rgb(hue, text_lightness, saturation)
        text_color = "#{:02x}{:02x}{:02x}".format(round(tr*255), round(tg*255), round(tb*255))
        css = f"""
        window {{ background-color: {outer}; color: #f4f5f8; }}
        .player-shell {{ background-color: {inner}; border: none; border-radius: 18px; padding: 22px; }}
        .app-name {{ color: #a7b8ff; font-size: 14px; font-weight: 800; letter-spacing: 1px; }}
        .track-title {{ color: {text_color}; font-size: 25px; font-weight: 800; }}
        .artist-album {{ color: {text_color}; font-size: 15px; font-weight: 650; }}
        .cover-frame {{ background: #090a0e; border: 1px solid #414653; border-radius: 12px; padding: 5px; }}
        .transport button {{ min-width: 66px; min-height: 58px; border-radius: 14px; background: #303642; color: #f5f6fa; border: 1px solid #454c5b; }}
        .transport button:hover {{ background: #46516a; }}
        .transport button.play {{ min-width: 82px; min-height: 68px; background: #536dfe; color: white; border: 1px solid #7185ff; }}
        .transport button.play:hover {{ background: #6a80ff; }}
        .route-button {{ min-width: 54px; min-height: 46px; border-radius: 12px; background: #242a35; color: #cbd3e6; border: 1px solid #3c4351; }}
        .route-button:hover {{ background: #343d4d; }}
        """
        self.css_provider.load_from_data(css.encode("utf-8"))
        if not getattr(self, "_css_installed", False):
            Gtk.StyleContext.add_provider_for_display(
                Gdk.Display.get_default(), self.css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            self._css_installed = True

    def animate_visualizer(self):
        if getattr(self, "visualizer", None) and self.is_playing:
            self.visualizer_phase += 0.18
            self.visualizer.queue_draw()
        return True

    def draw_visualizer(self, area, cr, width, height):
        if not self.is_playing or width <= 0 or height <= 0:
            return
        mode = self.theme.get("visualizer", "synthwave")
        phase = self.visualizer_phase
        palettes = {
            "classic": [(0.22, 0.88, 0.42), (0.48, 0.94, 0.30), (0.78, 0.96, 0.36)],
            "synthwave": [(0.15, 0.88, 0.96), (0.48, 0.40, 1.00), (1.00, 0.28, 0.72)],
            "mirror": [(0.22, 0.70, 1.00), (0.42, 0.48, 1.00), (0.76, 0.38, 0.98)],
            "wave": [(0.18, 0.92, 0.80), (0.24, 0.68, 1.00), (0.68, 0.48, 1.00)],
            "neon": [(0.20, 1.00, 0.64), (0.18, 0.86, 1.00), (0.92, 0.30, 1.00)],
            "pulse": [(1.00, 0.42, 0.22), (1.00, 0.68, 0.22), (1.00, 0.32, 0.52)],
        }
        colors = palettes.get(mode, palettes["synthwave"])
        count = 30
        gap = 4.0
        bar_width = max(2.0, (width - gap * (count - 1)) / count)

        if mode == "wave":
            cr.set_line_width(2.4)
            for j, color in enumerate(colors):
                cr.set_source_rgb(*color)
                cr.move_to(0, height / 2)
                for x in range(int(width) + 1):
                    y = height / 2 + math.sin(x * 0.035 + phase * (1.0 + j * 0.16) + j) * (7 + j * 3) * math.sin(x * math.pi / max(1, width))
                    cr.line_to(x, y)
                cr.stroke()
            return

        if mode == "pulse":
            cx, cy = width / 2, height / 2
            pulse = (math.sin(phase * 1.6) + 1) / 2
            for j, color in enumerate(colors):
                radius = 7 + j * 5 + pulse * (8 + j * 3)
                cr.set_source_rgba(*color, 0.9 - j * 0.18)
                cr.set_line_width(3.0)
                cr.arc(cx, cy, radius, 0, math.tau)
                cr.stroke()
            return

        for i in range(count):
            wave = (math.sin(phase + i * 0.48) + 1.0) / 2.0
            wave2 = (math.sin(phase * 0.63 - i * 0.23) + 1.0) / 2.0
            level = 0.18 + 0.82 * wave * wave2
            bar_h = 5.0 + level * (height - 8.0)
            x = i * (bar_width + gap)
            color = colors[min(2, int(i * 3 / count))]
            cr.set_source_rgb(*color)
            if mode == "mirror":
                half = max(2.0, bar_h / 2.0)
                center_gap = 3.0
                cr.rectangle(x, height / 2 - half, bar_width, max(1.0, half - center_gap))
                cr.rectangle(x, height / 2 + center_gap, bar_width, max(1.0, half - center_gap))
            elif mode == "neon":
                cr.set_source_rgba(*color, 0.20)
                cr.rectangle(x - 1, (height - bar_h) / 2 - 2, bar_width + 2, bar_h + 4)
                cr.fill()
                cr.set_source_rgb(*color)
                cr.rectangle(x, (height - bar_h) / 2, bar_width, bar_h)
            else:
                y = height - bar_h if mode == "classic" else (height - bar_h) / 2.0
                cr.rectangle(x, y, bar_width, bar_h)
            cr.fill()

    def open_theme_dialog(self, button):
        dialog = Gtk.Dialog(title="Personalizar tema", transient_for=self.window, modal=True)
        dialog.add_button("Cancelar", Gtk.ResponseType.CANCEL)
        dialog.add_button("Salvar", Gtk.ResponseType.ACCEPT)
        dialog.set_default_size(420, 220)
        area = dialog.get_content_area()
        area.set_spacing(14)
        area.set_margin_top(18); area.set_margin_bottom(18)
        area.set_margin_start(18); area.set_margin_end(18)

        outer_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        outer_label = Gtk.Label(label="Fundo externo")
        outer_label.set_xalign(0)
        outer_label.set_hexpand(True)
        outer_color = Gtk.ColorButton.new_with_rgba(self.rgba_from_hex(self.theme["outer"]))
        outer_color.set_use_alpha(False)
        outer_row.append(outer_label); outer_row.append(outer_color)
        area.append(outer_row)

        inner_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        inner_label = Gtk.Label(label="Fundo do painel da música")
        inner_label.set_xalign(0)
        inner_label.set_hexpand(True)
        inner_color = Gtk.ColorButton.new_with_rgba(self.rgba_from_hex(self.theme["inner"]))
        inner_color.set_use_alpha(False)
        inner_row.append(inner_label); inner_row.append(inner_color)
        area.append(inner_row)

        visualizer_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        visualizer_label = Gtk.Label(label="Estilo do visualizador")
        visualizer_label.set_xalign(0)
        visualizer_label.set_hexpand(True)
        visualizer_names = ["Equalizador clássico", "Synthwave", "Espelhado", "Ondas", "Espectro neon", "Pulso"]
        visualizer_ids = ["classic", "synthwave", "mirror", "wave", "neon", "pulse"]
        visualizer_model = Gtk.StringList.new(visualizer_names)
        visualizer_choice = Gtk.DropDown.new(visualizer_model, None)
        visualizer_choice.set_selected(visualizer_ids.index(self.theme.get("visualizer", "synthwave")))
        visualizer_row.append(visualizer_label)
        visualizer_row.append(visualizer_choice)
        area.append(visualizer_row)

        def response(dlg, response_id):
            if response_id == Gtk.ResponseType.ACCEPT:
                self.theme["outer"] = self.hex_from_rgba(outer_color.get_rgba())
                self.theme["inner"] = self.hex_from_rgba(inner_color.get_rgba())
                selected = visualizer_choice.get_selected()
                if selected >= len(visualizer_ids):
                    selected = 1
                self.theme["visualizer"] = visualizer_ids[selected]
                try:
                    os.makedirs(os.path.dirname(self.theme_file), exist_ok=True)
                    temp_file = self.theme_file + ".tmp"
                    with open(temp_file, "w", encoding="utf-8") as f:
                        json.dump(self.theme, f, ensure_ascii=False, indent=2)
                    os.replace(temp_file, self.theme_file)
                    self.apply_theme()
                    if getattr(self, "visualizer", None):
                        self.visualizer_phase += 0.37
                        self.visualizer.queue_draw()
                        GLib.idle_add(self.visualizer.queue_draw)
                    print("Tema aplicado:", self.theme)
                except Exception as exc:
                    print("Não foi possível salvar/aplicar o tema:", exc)
            dlg.destroy()

        dialog.connect("response", response)
        dialog.present()

    @staticmethod
    def rgba_from_hex(value):
        rgba = Gdk.RGBA()
        rgba.parse(value)
        return rgba

    @staticmethod
    def hex_from_rgba(rgba):
        return "#{:02x}{:02x}{:02x}".format(
            round(rgba.red * 255), round(rgba.green * 255), round(rgba.blue * 255))

    def toggle_audio_route(self, button):
        flag = os.path.expanduser("~/.cache/painel-de-midia-remota/audio-paused")
        try:
            if not os.path.exists(flag):
                with open(flag, "w") as f:
                    f.write("paused\n")
                subprocess.run(["/usr/bin/pkill", "-INT", "-x", "scrcpy"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.audio_button.set_icon_name("audio-headphones-symbolic")
                self.audio_button.set_tooltip_text("Transmitir áudio para o PC")
                self.connection.set_text("Transmissão pausada • o áudio deve voltar ao celular")
            else:
                os.remove(flag)
                self.audio_button.set_icon_name("audio-speakers-symbolic")
                self.audio_button.set_tooltip_text("Ouvir no celular")
                self.connection.set_text("Solicitando transmissão de áudio para o PC…")
        except Exception as e:
            self.connection.set_text("Não foi possível alterar a saída de áudio: " + str(e))

    def on_close_request(self, window):
        # O X apenas esconde o painel; o monitor continua ativo em segundo plano.
        window.set_visible(False)
        return True

    def media_action(self, button, action):
        try:
            adb("cmd", "media_session", "dispatch", action)
            GLib.timeout_add(500, self.refresh)
        except Exception as e: self.connection.set_text("Falha no comando: " + str(e))

    def load_soundcloud_cover(self, title, artist):
        """Busca a faixa no catálogo oficial do SoundCloud sem bloquear a interface GTK."""
        key = "soundcloud:" + (title + " " + artist).strip()
        if key == self.art_key:
            return
        self.art_key = key
        def worker():
            path = os.path.join(CACHE, re.sub(r"[^a-zA-Z0-9_-]+", "_", key)[:90] + ".jpg")
            try:
                if not os.path.exists(path):
                    query = (title + " " + artist).strip()
                    search_url = "https://soundcloud.com/search/sounds?q=" + urllib.parse.quote(query)
                    req = urllib.request.Request(search_url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=12) as response:
                        html = response.read().decode("utf-8", "ignore")
                    match = re.search(r"window\.__sc_hydration\s*=\s*(\[.*?\])\s*;</script>", html, re.S)
                    if not match:
                        raise RuntimeError("O SoundCloud não entregou os dados da busca")
                    hydration = json.loads(match.group(1))
                    client_id = next(x["data"]["id"] for x in hydration if x.get("hydratable") == "apiClient")
                    api_url = "https://api-v2.soundcloud.com/search/tracks?" + urllib.parse.urlencode({"q": query, "client_id": client_id, "limit": 10})
                    req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=12) as response:
                        results = json.loads(response.read().decode("utf-8")).get("collection", [])
                    def norm(value):
                        return re.sub(r"[^a-z0-9]+", " ", (value or "").lower()).strip()
                    target_title, target_artist = norm(title), norm(artist)
                    def score(track):
                        t = norm(track.get("title"))
                        a = norm((track.get("user") or {}).get("username"))
                        return 0.82 * difflib.SequenceMatcher(None, target_title, t).ratio() + 0.18 * difflib.SequenceMatcher(None, target_artist, a).ratio()
                    if not results:
                        raise RuntimeError("Nenhuma faixa encontrada no SoundCloud")
                    item = max(results, key=score)
                    art = item.get("artwork_url") or (item.get("user") or {}).get("avatar_url")
                    if not art:
                        raise RuntimeError("A faixa encontrada não tem capa disponível")
                    art = re.sub(r"-large\.(jpg|png)$", r"-t500x500.\1", art)
                    with urllib.request.urlopen(urllib.request.Request(art, headers={"User-Agent": "Mozilla/5.0"}), timeout=12) as response:
                        raw = response.read()
                    with open(path, "wb") as f:
                        f.write(raw)
                GLib.idle_add(self.apply_soundcloud_cover, key, path, None)
            except Exception as exc:
                GLib.idle_add(self.apply_soundcloud_cover, key, None, str(exc))
        threading.Thread(target=worker, daemon=True).start()

    def apply_soundcloud_cover(self, key, path, error):
        if self.art_key != key:
            return False
        try:
            if path and os.path.exists(path):
                self.cover.set_paintable(Gdk.Texture.new_from_filename(path))
                self.connection.set_text("")
            else:
                self.cover.set_paintable(None)
                self.connection.set_text("")
        except Exception:
            self.cover.set_paintable(None)
        return False

    def load_cover(self, title, artist):
        key = (title + " " + artist).strip()
        if not key or key.lower().startswith("spotify, anúncio") or key == self.art_key:
            return
        self.art_key = key
        path = os.path.join(CACHE, re.sub(r"[^a-zA-Z0-9_-]+", "_", key)[:90] + ".jpg")
        try:
            if not os.path.exists(path):
                query = urllib.parse.urlencode({"term": key, "entity": "song", "limit": 5})
                req = urllib.request.Request("https://itunes.apple.com/search?" + query,
                    headers={"User-Agent": "PainelDeMidiaRemota/1.0"})
                with urllib.request.urlopen(req, timeout=6) as response:
                    data = json.loads(response.read().decode("utf-8"))
                results = data.get("results", [])
                if not results:
                    self.cover.set_paintable(None); return
                item = results[0]
                art = item.get("artworkUrl600") or item.get("artworkUrl100")
                if not art:
                    self.cover.set_paintable(None); return
                with urllib.request.urlopen(art, timeout=8) as response:
                    raw = response.read()
                with open(path, "wb") as f: f.write(raw)
            texture = Gdk.Texture.new_from_filename(path)
            self.cover.set_paintable(texture)
        except Exception:
            self.cover.set_paintable(None)

    def refresh(self):
        try:
            out = adb("dumpsys", "media_session")
            blocks = out.split("      package=")[1:]
            candidates = []
            for block in blocks:
                pkg = block.splitlines()[0].strip()
                desc = ""; state = "DESCONHECIDO"
                for line in block.splitlines():
                    if "metadata:" in line and "description=" in line:
                        desc = line.split("description=", 1)[1].strip()
                    if "state=PlaybackState {state=" in line:
                        state = line.split("state=PlaybackState {state=", 1)[1].split("(", 1)[0].split("}", 1)[0]
                if desc:
                    candidates.append((pkg, desc, state))
            # Exibe o painel somente para apps reconhecidos como reprodutores de música.
            # Apps de vídeo (YouTube comum, navegadores, players genéricos) ficam de fora.
            music_packages = {
                "com.spotify.music", "com.soundcloud.android",
                "com.google.android.apps.youtube.music", "com.miui.player",
                "com.android.music", "com.google.android.music",
                "com.maxmpz.audioplayer", "deezer.android.app",
                "com.amazon.mp3", "com.apple.android.music",
                "com.aspiro.tidal", "com.neutroncode.mp",
                "com.jetappfactory.jetaudio", "com.kodarkooperativet.kodarkooperativet",
            }
            # Mantém o painel para música tocando OU pausada.
            # Só esconde quando a sessão ativa deixa de ser um app de música.
            music_session = next((x for x in candidates if x[0] in music_packages and x[2] in ("PLAYING", "PAUSED", "2", "3")), None)
            if music_session:
                pkg, desc, state = music_session
                if self.window and not self.window.get_visible():
                    self.window.present()
                parts = [p.strip() for p in desc.split(",")]
                title = parts[0] if parts else "Faixa desconhecida"
                artist = parts[1] if len(parts) > 1 else pkg
                album = parts[2] if len(parts) > 2 else ""
                app_names = {
                    "com.spotify.music": "SPOTIFY",
                    "com.soundcloud.android": "SOUNDCLOUD",
                    "com.google.android.apps.youtube.music": "YOUTUBE MUSIC",
                    "com.miui.player": "MÚSICA",
                    "com.android.music": "MÚSICA",
                    "com.google.android.music": "GOOGLE PLAY MUSIC",
                    "com.maxmpz.audioplayer": "POWERAMP",
                    "deezer.android.app": "DEEZER",
                    "com.amazon.mp3": "AMAZON MUSIC",
                    "com.apple.android.music": "APPLE MUSIC",
                    "com.aspiro.tidal": "TIDAL",
                    "com.neutroncode.mp": "NEUTRON",
                    "com.jetappfactory.jetaudio": "JETAudio",
                }
                self.app_label.set_text(app_names.get(pkg, pkg.rsplit(".", 1)[-1].upper()))
                self.track.set_text(title)
                self.artist_label.set_text(artist if artist != pkg else "")
                self.album_label.set_text(album if album and album != title else "")
                is_playing = state in ("PLAYING", "3")
                self.is_playing = is_playing
                self.visualizer.queue_draw()
                self.play_button.set_icon_name(
                    "media-playback-pause-symbolic" if is_playing
                    else "media-playback-start-symbolic")
                self.play_button.set_tooltip_text(
                    "Pausar" if is_playing else "Reproduzir")
                if pkg == "com.soundcloud.android":
                    self.load_soundcloud_cover(title, artist)
                elif title.lower() != "spotify" and "anúncio" not in artist.lower():
                    self.load_cover(title, artist)
            else:
                # Mantém o painel aberto em espera; o áudio do celular é transmitido
                # separadamente pelo serviço scrcpy, inclusive quando é vídeo/outro app.
                self.app_label.set_text("AGUARDANDO APLICATIVO")
                self.track.set_text("Aguardando reprodução")
                self.artist_label.set_text("")
                self.album_label.set_text("")
                self.is_playing = False
                self.visualizer.queue_draw()
                self.cover.set_paintable(None); self.art_key = None
            self.connection.set_text("")
        except Exception:
            self.connection.set_text("Android indisponível • verificando conexão")
        return True

app = PainelMidiaRemota()
app.run()
