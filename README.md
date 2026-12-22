<div align="center">

# 🎵 Painel de Mídia Remota

### Seu áudio, suas escolhas, seu painel.

Um painel de mídia para Linux que acompanha a reprodução em dispositivos Android, mostra capa e informações da faixa, oferece controles de reprodução e pode transmitir o áudio do celular para o computador.

[Recursos](#-recursos) · [Instalação](#-instalação) · [Configuração](#-configuração) · [Como usar](#-como-usar) · [Contribuir](#-comunidade-e-contribuições)

</div>

---

## ✨ Sobre o projeto

O **Painel de Mídia Remota** nasceu de uma ideia simples: deixar as informações e os controles da música sempre à mão no computador, sem perder o controle físico do áudio no celular.

O projeto é desenvolvido para Linux, com interface GTK4 e integração com Android por meio do Android Debug Bridge (ADB). A transmissão de áudio é opcional e utiliza o scrcpy.

> **Este projeto é independente e comunitário.** Não é afiliado, patrocinado ou endossado pelo Android, Google, GTK, KDE, SoundCloud, Apple ou pelos desenvolvedores do scrcpy.

## 🚀 Recursos

- **Informações da reprodução:** aplicativo, título, artista e álbum.
- **Capas de álbuns:** busca automática de imagens para a faixa atual, com cache local.
- **Controles de mídia:** faixa anterior, reproduzir/pausar e próxima faixa.
- **Transmissão de áudio:** opção para ouvir no computador usando scrcpy, sem espelhar o vídeo.
- **Seis visualizadores animados:** Equalizador clássico, Synthwave, Espelhado, Ondas, Espectro neon e Pulso.
- **Tema personalizável:** cores do fundo externo e do painel da música.
- **Detecção de Android:** seleção automática quando apenas um dispositivo ADB está conectado; configuração manual quando houver mais de um.
- **Execução em segundo plano:** fechar a janela oculta o painel, sem encerrar o monitoramento.

## 🖥️ Ambiente e dependências

O alvo inicial é Linux com:

- Python 3.10 ou superior;
- GTK 4;
- PyGObject;
- Android Debug Bridge (ADB);
- scrcpy (opcional, necessário somente para transmitir o áudio);
- conexão USB ou ADB por Wi-Fi já autorizada no Android.

O projeto foi desenvolvido e testado inicialmente em um ambiente Manjaro Linux com XFCE. Outras distribuições podem exigir nomes de pacotes diferentes.

## 📦 Instalação

### 1. Instale as dependências

No Manjaro/Arch Linux:

```bash
sudo pacman -Syu
sudo pacman -S python gtk4 python-gobject android-tools scrcpy
```

Em outras distribuições, instale os equivalentes de **Python 3**, **GTK 4**, **PyGObject**, **ADB** e, se desejar transmissão de áudio, **scrcpy**.

### 2. Obtenha o projeto

```bash
git clone https://github.com/bankaidev28/painel-de-midia-remota.git
cd painel-de-midia-remota
```

### 3. Autorize o Android

Ative as opções de desenvolvedor e a depuração USB no Android. Conecte o aparelho ao computador e aceite a autorização exibida na tela do telefone.

Confira a conexão:

```bash
adb devices
```

O dispositivo deve aparecer com o estado `device`. Se usar ADB por Wi-Fi, conecte o aparelho pelo método suportado pela sua versão do Android/ADB antes de iniciar o painel.

### 4. Instale e inicie o painel

Para instalar no seu usuário, criar o atalho no menu e preparar o serviço opcional de áudio:

```bash
bash scripts/instalar-local.sh
```

Depois, abra **Painel de Mídia Remota** no menu de aplicativos ou execute `painel-de-midia-remota`. Para executar sem instalar, use `python3 src/painel_midia_remota.py`. Consulte [docs/INSTALACAO.md](docs/INSTALACAO.md) para detalhes e desinstalação.

## ⚙️ Configuração

O arquivo de configuração do usuário fica em:

```
~/.config/painel-de-midia-remota/config.json
```

Crie a pasta e copie o exemplo:

```bash
mkdir -p ~/.config/painel-de-midia-remota
cp config.example.json ~/.config/painel-de-midia-remota/config.json
```

Exemplo:

```json
{
  "android_device": ""
}
```

- Com `android_device` vazio, o programa seleciona automaticamente o único dispositivo ADB conectado.
- Se houver mais de um dispositivo, informe o serial exato, por exemplo `"R58M123456A"` ou `"192.168.1.50:5555"`.
- Não copie o endereço de exemplo sem substituí-lo pelo serial do seu próprio aparelho.

O tema é salvo separadamente em:

```
~/.config/painel-de-midia-remota/theme.json
```

O cache de capas e o estado temporário da transmissão ficam em:

```
~/.cache/painel-de-midia-remota/
```

## 🎛️ Como usar

1. Conecte e autorize o Android pelo ADB.
2. Abra o Painel de Mídia Remota.
3. Inicie uma música em um aplicativo compatível.
4. Veja o aplicativo, a faixa, o artista, o álbum e a capa no painel.
5. Use os botões de anterior, reproduzir/pausar e próxima faixa.
6. Abra **Tema** para mudar as cores e escolher um dos seis visualizadores.
7. Use o botão de saída de áudio para alternar entre ouvir no celular e transmitir para o computador. A transmissão depende do scrcpy e da compatibilidade do Android.

**Importante:** o volume continua sendo controlado fisicamente no próprio celular. O painel não pretende substituir os controles de volume do aparelho.

## 🔊 Transmissão de áudio

O script auxiliar opcional está em `scripts/transmitir-audio.sh`. Ele procura um dispositivo ADB, inicia o scrcpy sem vídeo e tenta novamente caso a conexão caia.

```bash
bash scripts/transmitir-audio.sh
```

O script pode ser usado em um serviço de usuário do systemd, mas a configuração automática desse serviço ainda é uma etapa de empacotamento futura. Consulte [docs/TRANSMISSAO-DE-AUDIO.md](docs/TRANSMISSAO-DE-AUDIO.md).

## 🧩 Estrutura do projeto

```text
painel-de-midia-remota/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/
├── docs/
├── packaging/
├── scripts/
│   ├── instalar-local.sh
│   ├── desinstalar-local.sh
│   └── transmitir-audio.sh
├── src/
│   └── painel_midia_remota.py
├── systemd/
│   └── painel-de-midia-remota-audio.service
├── tests/
├── config.example.json
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── requirements.txt
```

## 🛠️ Desenvolvimento

Verifique a sintaxe do programa:

```bash
python3 -m py_compile src/painel_midia_remota.py
bash -n scripts/transmitir-audio.sh
```

GTK4 e PyGObject são dependências do sistema. Por isso, a instalação por pacotes da distribuição costuma ser a forma mais simples de preparar o ambiente.

## 🗺️ Próximos passos

- [ ] Assistente visual para selecionar entre vários dispositivos Android.
- [ ] Instalador e pacote para diferentes distribuições.
- [ ] Serviço systemd de usuário com ativação/desativação simples.
- [ ] Mais opções de visualização e personalização.
- [ ] Testes automatizados da detecção de dispositivos e das configurações.
- [ ] Traduções e documentação em outros idiomas.

## 🤝 Comunidade e contribuições

Ideias, correções, melhorias, traduções e novos recursos são bem-vindos. Antes de abrir uma contribuição, leia [CONTRIBUTING.md](CONTRIBUTING.md).

Se o projeto for útil, considere deixar uma ⭐ no repositório e compartilhar com outras pessoas.

---

## 🌱 Uma mensagem para quem chegou até aqui

**Faça as suas modificações. Coloque do seu jeito.**

Adapte a interface, acrescente recursos, mude os visualizadores, melhore a compatibilidade ou crie uma experiência completamente diferente. O projeto está aqui para ser explorado e transformado pela comunidade.

# Isso é só o início. Crie do seu modo.

Feito com curiosidade, aprendizado e vontade de construir algo junto. 💜
