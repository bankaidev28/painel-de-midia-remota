# Arquitetura

## Visão geral

O projeto é um aplicativo desktop Linux construído com Python e GTK4.

### Interface

A classe principal cria a janela, a área da capa, os rótulos de metadados, os controles de mídia e o visualizador animado. O CSS GTK é aplicado em tempo de execução e o tema é persistido em arquivo JSON.

### Integração Android

O ADB é usado para:
- descobrir dispositivos autorizados;
- consultar `dumpsys media_session`;
- enviar comandos de mídia para a sessão ativa.

A seleção automática é intencionalmente conservadora: o aplicativo escolhe sozinho apenas quando há um único dispositivo conectado.

### Capas

As capas são consultadas por metadados da faixa e armazenadas em cache. O carregamento do SoundCloud ocorre em uma thread separada para evitar bloquear a interface. A busca genérica utiliza o catálogo de pesquisa do iTunes.

### Áudio

A transmissão de áudio é uma função opcional baseada no scrcpy. O script auxiliar é separado da interface para facilitar manutenção e execução independente.

## Decisões de projeto

- Nenhum IP ou serial de aparelho deve ser fixado no código.
- Configurações pessoais ficam no diretório do usuário.
- O volume do celular permanece sob controle físico do usuário.
- O aplicativo não exige uma conta ou serviço em nuvem próprio.
- Dependências nativas devem ser instaladas pelo gerenciador de pacotes da distribuição.
