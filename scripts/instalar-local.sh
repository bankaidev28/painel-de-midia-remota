#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="$HOME/.local/share/painel-de-midia-remota"
BIN_DIR="$HOME/.local/bin"
APP_DIR_PARENT="$HOME/.local/share"
DESKTOP_DIR="$HOME/.local/share/applications"
SYSTEMD_DIR="$HOME/.config/systemd/user"

command -v python3 >/dev/null || { echo "Python 3 não encontrado."; exit 1; }
python3 -m py_compile "$ROOT/src/painel_midia_remota.py"

mkdir -p "$APP_DIR_PARENT" "$BIN_DIR" "$DESKTOP_DIR" "$SYSTEMD_DIR" "$HOME/.config/painel-de-midia-remota"
rm -rf "$APP_DIR"
mkdir -p "$APP_DIR/src" "$APP_DIR/scripts"
cp "$ROOT/src/painel_midia_remota.py" "$APP_DIR/src/"
cp "$ROOT/scripts/transmitir-audio.sh" "$BIN_DIR/painel-de-midia-remota-audio"
chmod +x "$BIN_DIR/painel-de-midia-remota-audio"

cat > "$BIN_DIR/painel-de-midia-remota" <<EOF
#!/usr/bin/env bash
exec python3 "$APP_DIR/src/painel_midia_remota.py" "\$@"
EOF
chmod +x "$BIN_DIR/painel-de-midia-remota"

cat > "$DESKTOP_DIR/painel-de-midia-remota.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Painel de Mídia Remota
Comment=Controle e informações de reprodução do Android
Exec=$BIN_DIR/painel-de-midia-remota
Terminal=false
Categories=AudioVideo;Audio;Player;
StartupNotify=true
EOF

cp "$ROOT/systemd/painel-de-midia-remota-audio.service" "$SYSTEMD_DIR/"
systemctl --user daemon-reload

echo "Instalação concluída."
echo "Abra o Painel de Mídia Remota pelo menu de aplicativos ou execute:"
echo "  $BIN_DIR/painel-de-midia-remota"
echo
echo "Para ativar a transmissão de áudio automaticamente no login (opcional):"
echo "  systemctl --user enable --now painel-de-midia-remota-audio.service"
echo
echo "Dependências: GTK 4, PyGObject e ADB. O scrcpy é necessário para transmissão."
