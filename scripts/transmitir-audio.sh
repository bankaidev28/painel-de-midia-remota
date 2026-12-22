#!/usr/bin/env bash
# Serviço auxiliar opcional: transmite o áudio do Android ao computador via scrcpy.
set -u

APP_CONFIG="$HOME/.config/painel-de-midia-remota/config.json"
PAUSE_FILE="$HOME/.cache/painel-de-midia-remota/audio-paused"
ADB="$(command -v adb || printf '%s' /usr/bin/adb)"
SCRCPY="$(command -v scrcpy || true)"
mkdir -p "$HOME/.cache/painel-de-midia-remota"

if [[ -z "$SCRCPY" ]]; then
    echo "scrcpy não foi encontrado. Instale-o pelo gerenciador de pacotes da sua distribuição."
    exit 1
fi

get_configured_device() {
    python3 - "$APP_CONFIG" <<'PY'
import json, sys
try:
    with open(sys.argv[1], encoding="utf-8") as f:
        print((json.load(f).get("android_device") or "").strip())
except (OSError, ValueError, AttributeError):
    print("")
PY
}

find_device() {
    local configured
    configured="$(get_configured_device)"
    if [[ -n "$configured" ]]; then
        "$ADB" connect "$configured" >/dev/null 2>&1 || true
        if "$ADB" -s "$configured" get-state 2>/dev/null | grep -qx device; then
            printf '%s' "$configured"
            return 0
        fi
        return 1
    fi

    mapfile -t devices < <("$ADB" devices | awk 'NR>1 && $2=="device" {print $1}')
    if [[ ${#devices[@]} -eq 1 ]]; then
        printf '%s' "${devices[0]}"
        return 0
    fi
    if [[ ${#devices[@]} -gt 1 ]]; then
        echo "Mais de um Android conectado. Configure android_device em $APP_CONFIG." >&2
    fi
    return 1
}

while true; do
    if [[ -e "$PAUSE_FILE" ]]; then
        sleep 2
        continue
    fi

    if serial="$(find_device)"; then
        echo "Android conectado ($serial); iniciando transmissão de áudio."
        "$SCRCPY" -s "$serial" --no-video --no-window --no-control --audio-source=output --audio-buffer=20
        status=$?
        if [[ -e "$PAUSE_FILE" ]]; then
            echo "Transmissão pausada pelo painel."
        else
            echo "scrcpy encerrou (status $status); tentando novamente."
        fi
    else
        echo "Aguardando um dispositivo Android ADB..."
    fi
    sleep 2
done
