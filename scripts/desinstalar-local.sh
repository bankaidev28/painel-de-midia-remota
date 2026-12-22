#!/usr/bin/env bash
set -euo pipefail

rm -rf "$HOME/.local/share/painel-de-midia-remota"
rm -f "$HOME/.local/bin/painel-de-midia-remota" "$HOME/.local/bin/painel-de-midia-remota-audio"
rm -f "$HOME/.local/share/applications/painel-de-midia-remota.desktop"
systemctl --user disable --now painel-de-midia-remota-audio.service >/dev/null 2>&1 || true
rm -f "$HOME/.config/systemd/user/painel-de-midia-remota-audio.service"
systemctl --user daemon-reload

echo "Aplicativo e serviço removidos."
echo "As configurações e o cache do usuário foram preservados em ~/.config e ~/.cache."
