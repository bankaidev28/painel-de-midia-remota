# Configuração detalhada

## Dispositivo Android

O painel utiliza ADB para consultar as sessões de mídia e enviar comandos de reprodução.

Arquivo:

`~/.config/painel-de-midia-remota/config.json`

Campo `android_device`:
- vazio: detecção automática se houver exatamente um dispositivo ADB autorizado;
- serial USB: seleciona o aparelho conectado por cabo;
- serial de rede: pode ser um endereço ADB por Wi-Fi no formato `host:porta`, desde que o Android já permita essa conexão.

Se houver dois ou mais dispositivos e o campo estiver vazio, o programa informa que é necessário escolher um.

## Tema

Arquivo:

`~/.config/painel-de-midia-remota/theme.json`

Campos:
- `outer`: cor do fundo externo em hexadecimal;
- `inner`: cor do painel principal em hexadecimal;
- `visualizer`: `classic`, `synthwave`, `mirror`, `wave`, `neon` ou `pulse`.

O próprio diálogo **Tema** salva essas opções.

## Cache

As capas ficam no cache do usuário em `~/.cache/painel-de-midia-remota`. É seguro apagar esse diretório com o aplicativo fechado; as imagens poderão ser baixadas novamente.

## Privacidade

O repositório não deve conter a configuração real do usuário. O arquivo `config.example.json` contém apenas valores genéricos. Não publique IPs, seriais ADB, identificadores KDE Connect, nomes de usuário do sistema ou logs locais.
