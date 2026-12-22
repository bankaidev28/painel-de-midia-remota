# Como contribuir

Que bom ter você por aqui! O Painel de Mídia Remota é um projeto aberto a ideias, melhorias e diferentes formas de usar o painel.

## Antes de começar

1. Procure nas Issues se a ideia ou o problema já foi registrado.
2. Para mudanças grandes, abra uma Issue antes de implementar. Assim podemos conversar sobre a solução.
3. Faça um fork e crie uma branch com um nome claro, como `correcao-deteccao-adb` ou `novo-visualizador`.

## Preparando o ambiente

Instale Python 3, GTK4, PyGObject, ADB e, opcionalmente, scrcpy. Consulte o README para os pacotes da sua distribuição.

## Boas práticas

- Mantenha o código legível e prefira funções pequenas.
- Não inclua IPs privados, identificadores de dispositivos, tokens, senhas, logs pessoais ou arquivos de configuração do seu computador.
- Não altere o controle físico de volume do Android sem discutir a mudança.
- Preserve a possibilidade de usar diferentes aparelhos Android.
- Explique o motivo da mudança e como testou.
- Atualize a documentação quando alterar a instalação, a configuração ou o comportamento.

## Verificações antes do Pull Request

```bash
python3 -m py_compile src/painel_midia_remota.py
bash -n scripts/transmitir-audio.sh
```

## Pull Requests

Descreva:
- O problema que a mudança resolve;
- O que foi alterado;
- Como reproduzir ou testar;
- Capturas de tela, se forem úteis e não revelarem dados pessoais.

Toda contribuição será analisada com respeito. Obrigado por ajudar a construir o projeto!
