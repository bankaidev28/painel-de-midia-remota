# Transmissão de áudio do Android para Linux

A transmissão usa o scrcpy com vídeo e controle remoto desativados. O objetivo é encaminhar o áudio de saída do Android ao computador.

## Requisitos

- ADB instalado e autorizado;
- scrcpy instalado;
- Android e versão do scrcpy compatíveis com captura de áudio;
- conexão USB ou ADB por Wi-Fi estável.

## Execução manual

```bash
bash scripts/transmitir-audio.sh
```

O script:
1. Lê o dispositivo configurado em `~/.config/painel-de-midia-remota/config.json`;
2. Se não houver seleção, usa o único dispositivo ADB autorizado;
3. Aguarda se não houver dispositivo;
4. Inicia scrcpy sem vídeo;
5. Tenta novamente quando o processo termina.

Se houver vários dispositivos, preencha `android_device` com o serial correto.

## Limitações

A disponibilidade da captura de áudio depende da versão do Android, das políticas do aplicativo que está reproduzindo e da versão do scrcpy. Alguns aplicativos podem restringir a captura. O áudio pode apresentar latência variável conforme o aparelho, conexão e buffer.

O controle de volume permanece no próprio telefone. O projeto não deve mudar o volume do aparelho automaticamente.
