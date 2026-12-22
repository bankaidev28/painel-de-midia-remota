# Instalação local

## Dependências

No Manjaro/Arch Linux:

```bash
sudo pacman -S python gtk4 python-gobject android-tools scrcpy
```

O scrcpy é opcional para o painel de metadados, mas necessário para a transmissão de áudio.

## Instalação no usuário atual

Na raiz do repositório:

```bash
bash scripts/instalar-local.sh
```

O instalador copia o programa para `~/.local/share/painel-de-midia-remota`, cria comandos em `~/.local/bin`, registra um atalho no menu de aplicativos e instala uma unidade systemd de usuário para a transmissão opcional.

O serviço de áudio **não é ativado automaticamente**. Para usar o botão de saída de áudio do painel e iniciar a transmissão em segundo plano no login:

```bash
systemctl --user enable --now painel-de-midia-remota-audio.service
```

Para parar e desativar:

```bash
systemctl --user disable --now painel-de-midia-remota-audio.service
```

## Desinstalação

```bash
bash scripts/desinstalar-local.sh
```

A desinstalação preserva os arquivos pessoais em `~/.config/painel-de-midia-remota` e o cache em `~/.cache/painel-de-midia-remota`.
