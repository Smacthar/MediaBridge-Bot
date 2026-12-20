# MediaBridge Bot

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Discord.py](https://img.shields.io/badge/Discord.py-2.x-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discordpy.readthedocs.io/)
[![Docker](https://img.shields.io/badge/Docker-Supported-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Oracle Cloud](https://img.shields.io/badge/Oracle_Cloud-Ready-F80000?style=for-the-badge&logo=oracle&logoColor=white)](https://www.oracle.com/cloud/)
[![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-success?style=for-the-badge)](https://github.com/Smacthar)

O **MediaBridge Bot** é uma solução desenvolvida em Python para integrar plataformas de mídia social ao Discord através
do compartilhamento automatizado de conteúdo.

O projeto detecta automaticamente links compartilhados em canais, processa o conteúdo utilizando uma arquitetura
assíncrona e republica a mídia diretamente no Discord, proporcionando uma experiência mais fluida para os usuários.

Atualmente o projeto oferece suporte ao **Instagram Reels**, com arquitetura preparada para futuras integrações com
**TikTok**, **YouTube Shorts** e outras plataformas.

---

## 📸 Demonstração

🚧 Demonstração visual em preparação.
<!--
<p align="center">
  <img src="assets/demo.gif" alt="MediaBridge Bot em funcionamento" width="900">
</p>

<p align="center">
  <em>Detecção automática de links do Instagram Reels e repostagem direta no Discord.</em>
</p>
-->
---

## 🚀 Funcionalidades

- ✅ Detecção automática de links do Instagram Reels
- ✅ Download de mídia utilizando yt-dlp
- ✅ Repostagem automática de vídeos diretamente no Discord
- ✅ Remoção automática da mensagem original
- ✅ Controle de downloads simultâneos com AsyncIO
- ✅ Validação automática dos limites de upload do servidor
- ✅ Sistema de logs detalhados
- ✅ Configuração por variáveis de ambiente
- ✅ Compatível com Docker
- ✅ Preparado para Oracle Cloud VPS
- ✅ Estrutura planejada para múltiplas plataformas

---

## 📱 Plataformas

### Atualmente suportadas

- Instagram Reels

### Planejadas para versões futuras

- X (Twitter) Videos
- Facebook Reels
- Outras plataformas de mídia social

---

## 🛠 Tecnologias Utilizadas

### Backend

- Python 3.12+
- discord.py
- yt-dlp
- python-dotenv
- asyncio

### Infraestrutura

- Docker
- Docker Compose
- Oracle Cloud Infrastructure (OCI)
- Ubuntu Linux
- systemd
- FFmpeg

### Ferramentas

- Git
- GitHub
- PyCharm

---

## 🏗 Arquitetura

```text
Mensagem no Discord
         │
         ▼
Detecção do Link
         │
         ▼
Identificação da Plataforma
         │
         ▼
Processamento com yt-dlp
         │
         ▼
Armazenamento Temporário
         │
         ▼
Upload para o Discord
         │
         ▼
Limpeza Automática
```

---

## 📁 Estrutura do Projeto

```text
MediaBridge-Bot/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── config/
│   └── guilds.example.json
│
├── providers/
│   ├── __init__.py
│   ├── instagram.py
│   ├── tiktok.py
│   ├── youtube.py
│   └── provider_manager.py
│
├── utils/
│   ├── __init__.py
│   ├── compression.py
│   ├── downloader.py
│   ├── exceptions.py
│   └── limits.py
│
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_instagram.py
│   ├── test_tiktok.py
│   ├── test_youtube.py
│   ├── test_provider_manager.py
│   ├── test_process_media.py
│   ├── test_on_message.py
│   ├── test_duplicate_upload.py
│   ├── test_compression.py
│   ├── test_limits.py
│   ├── test_downloader.py
│   ├── test_downloader_integration.py
│   ├── test_process_tree.py
│   ├── test_ffmpeg_process_tree.py
│   └── test_exceptions.py
│
├── main.py
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── Dockerfile
├── docker-compose.yaml
├── .dockerignore
├── .gitignore
└── README.md
```
---
### Organização dos módulos

| Diretório / Arquivo | Responsabilidade |
|---|---|
| `main.py` | Inicialização do bot, eventos do Discord, processamento de mensagens e Slash Commands. |
| `providers/` | Implementações específicas para Instagram, TikTok e YouTube Shorts. |
| `provider_manager.py` | Identificação das plataformas e seleção dos downloaders. |
| `utils/compression.py` | Compressão automática de vídeos utilizando FFmpeg e FFprobe. |
| `utils/downloader.py` | Execução de downloads em processos isolados, com controle de timeout. |
| `utils/exceptions.py` | Exceções específicas para falhas de download e processamento. |
| `utils/limits.py` | Limites de tamanho, tempo e concorrência. |
| `config/` | Configurações individuais dos servidores Discord. |
| `tests/` | Testes unitários, testes assíncronos e testes de integração. |
| `.github/workflows/` | Automação de testes utilizando GitHub Actions. |
| `Dockerfile` | Construção da imagem Docker com Python e FFmpeg. |
| `docker-compose.yaml` | Configuração do container, volumes persistentes e limites de recursos. |
---

## ⚙️ Instalação

### Clonar o repositório

```bash
git clone https://github.com/Smacthar/MediaBridge-Bot.git

cd MediaBridge-Bot
```

### Criar ambiente virtual

```bash
python -m venv .venv
```

### Ativar o ambiente virtual

Windows:

```bash
.venv\Scripts\activate
```

Linux:

```bash
source .venv/bin/activate
```

### Instalar dependências

```bash
pip install -r requirements.txt
```

---

## 🔐 Configuração

Crie um arquivo `.env` na raiz do projeto:

```env
DISCORD_TOKEN=seu_token_aqui
```

---

## ▶️ Executando Localmente

```bash
python main.py
```

---

## 🐳 Docker

Construir e iniciar o container:

```bash
docker compose up --build -d
```

Visualizar logs:

```bash
docker compose logs -f
```

Parar o container:

```bash
docker compose down
```

---

## ☁️ Deploy em Oracle Cloud

O projeto foi desenvolvido para execução contínua em instâncias Ubuntu na Oracle Cloud Infrastructure (OCI).

### Ambiente recomendado

- Ubuntu Server 24.04 LTS
- Python 3.12+
- Docker Engine
- Docker Compose
- FFmpeg
- systemd

---

## 💡 Destaques Técnicos

Este projeto demonstra experiência prática com:

- Programação assíncrona utilizando AsyncIO
- Integração com APIs e serviços externos
- Manipulação automatizada de mídia
- Containers Docker
- Deploy em ambientes Linux
- Versionamento com Git e GitHub
- Boas práticas de configuração e segurança
- Arquitetura preparada para expansão multi-plataforma

---

## 🗺️ Roadmap

### Versão 1.0

- [x] Suporte ao Instagram Reels
- [x] Repostagem automática de vídeos
- [x] Sistema de logs
- [x] Suporte a Docker

### Versão 1.1

- [X] Remoção automática da mensagem original
- [x] Configuração por servidor
- [x] Comandos Slash
- [X] Configuração avançada via arquivo

### Versão 2.0

- [X] Suporte ao TikTok
- [x] Suporte ao YouTube Shorts
- [x] Arquitetura multi-plataforma
- [X] Sistema de provedores (plugins)
- [X] Compressão automática
- [X] Testes automatizados

### Versão 3.0

- [ ] Painel Web
- [ ] Dashboard administrativo
- [ ] Analytics
- [ ] Cache inteligente de mídia
- [ ] Ferramentas de moderação

---

## 🎯 Motivação do Projeto

O MediaBridge Bot foi criado para resolver um problema comum em comunidades do Discord: a necessidade de sair da
plataforma para consumir conteúdos compartilhados através de links externos.

Ao recuperar e republicar automaticamente os vídeos diretamente nos canais, o bot melhora a experiência dos usuários,
aumenta o engajamento da comunidade e estabelece uma base sólida para futuras integrações entre plataformas.

Além de solucionar um problema real, este projeto também foi desenvolvido como parte do meu portfólio profissional,
demonstrando conhecimentos em:

- Desenvolvimento Backend com Python
- Programação Assíncrona
- Integração com APIs e serviços externos
- Docker
- Linux
- Oracle Cloud
- Git e GitHub
- Arquitetura de Software
- Automação de Processos

---

## 📝 Changelog

### v2.0.0

- Implementada arquitetura modular baseada em Providers.
- Adicionado suporte ao TikTok.
- Adicionado suporte ao YouTube Shorts.
- Implementada compressão automática com FFmpeg.
- Implementado downloader isolado com controle de timeout.
- Adicionado encerramento de processos e subprocessos.
- Implementadas exceções específicas para downloads.
- Ampliada a cobertura de testes automatizados.
- Atualizada a infraestrutura Docker.


### v1.1.0

- Adicionados Slash Commands.
- Adicionada configuração por servidor.
- Implementado armazenamento persistente em JSON.
- Implementado controle de permissões para administradores.
- Adicionada configuração de exclusão automática de mensagens.
- Adicionada configuração de mensagens de processamento.

### v1.0.1

- Adicionada remoção automática da mensagem original.

### v1.0.0

- Primeira versão pública.

---

## 👨‍💻 Autor

### Herbert Sena

Desenvolvido em Python | Automação de Processos | Bots para Discord

![LinkedIn](https://img.shields.io/badge/LinkedIn-Herbert%20Sena-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white) [![GitHub](https://img.shields.io/badge/GitHub-Smacthar-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Smacthar)

---

⭐ Caso este projeto tenha sido útil ou interessante, considere deixar uma estrela no repositório.
