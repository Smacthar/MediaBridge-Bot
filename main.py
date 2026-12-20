import asyncio
import json
import logging
import os
import subprocess
import tempfile
from logging.handlers import RotatingFileHandler
from pathlib import Path
from utils.downloader import download_with_timeout

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from yt_dlp.utils import DownloadError

from providers.instagram import extract_instagram_links
from providers.provider_manager import (
    get_provider,
    get_downloader,
)
from providers.tiktok import extract_tiktok_links
from providers.youtube import extract_youtube_links
from utils.compression import compress_video
from utils.limits import (
    DOWNLOAD_TIMEOUT,
    MAX_CONCURRENT_DOWNLOADS,
    MAX_CONCURRENT_COMPRESSIONS,
    MAX_UPLOAD_MARGIN,
)

from utils.exceptions import (
    MediaDownloadError,
    MediaDownloadTimeout,
    MediaFileNotFound,
    MediaProviderError,
    MediaProcessError,
)

load_dotenv()

# Configurações

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError(
        "DISCORD_TOKEN não configurado no arquivo .env"
    )

CONFIG_FILE = Path(
    "config/guilds.json"
)

LOG_FILE = Path(
    "logs/bot.log"
)

DEFAULT_CONFIG = {
    "delete_original": True,
}

DOWNLOAD_LIMIT = asyncio.Semaphore(
    MAX_CONCURRENT_DOWNLOADS
)

COMPRESSION_LIMIT = asyncio.Semaphore(
    MAX_CONCURRENT_COMPRESSIONS
)

MAX_UPLOAD_MARGIN = 256 * 1024

# Configuração de logs

LOG_FILE.parent.mkdir(
    parents=True,
    exist_ok=True,
)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(
    "mediabridge"
)

logger.setLevel(
    logging.INFO
)

logger.propagate = False

if not logger.handlers:

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )

    console_handler = logging.StreamHandler()

    for handler in (
            file_handler,
            console_handler,
    ):
        handler.setFormatter(formatter)
        logger.addHandler(handler)


# Configuração por servidor

def load_guild_config():
    if not CONFIG_FILE.exists():
        return {}

    try:

        with CONFIG_FILE.open(
                "r",
                encoding="utf-8",
        ) as file:

            return json.load(file)

    except (
            json.JSONDecodeError,
            OSError
    ):

        logger.exception(
            "Erro ao carregar configurações."
        )

        return {}


def save_guild_config(
        config: dict
):
    CONFIG_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with CONFIG_FILE.open(
            "w",
            encoding="utf-8",
    ) as file:
        json.dump(
            config,
            file,
            indent=4,
            ensure_ascii=False,
        )


def get_guild_settings(
        guild_id: int
):
    config = load_guild_config()

    return {
        **DEFAULT_CONFIG,
        **config.get(
            str(guild_id),
            {}
        ),
    }


def update_guild_settings(
        guild_id: int,
        settings: dict,
):
    config = load_guild_config()

    guild_key = str(
        guild_id
    )

    config[guild_key] = {
        **DEFAULT_CONFIG,
        **config.get(
            guild_key,
            {}
        ),
        **settings,
    }

    save_guild_config(
        config
    )


# Configuração do Discord

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
)


# Envio de mensagens de erro

async def send_error(
    channel,
    message: str,
):

    try:
        await channel.send(
            message,
            allowed_mentions=discord.AllowedMentions.none(),
        )

    except discord.HTTPException:
        logger.exception(
            "Não foi possível enviar mensagem de erro."
        )


# Processamento de mídia

# Processamento de mídia

async def process_media(
    message: discord.Message,
    url: str,
) -> bool:

    provider = get_provider(url)

    if provider is None:
        logger.warning(
            "Provider não encontrado: %s",
            url,
        )
        return False

    downloader = get_downloader(provider)

    if downloader is None:
        logger.warning(
            "Downloader não encontrado: %s",
            provider,
        )
        return False

    async with DOWNLOAD_LIMIT:

        max_size = max(
            1,
            message.guild.filesize_limit - MAX_UPLOAD_MARGIN,
        )

        with tempfile.TemporaryDirectory(
            prefix="mediabridge_",
        ) as temp_dir:

            try:
                logger.info(
                    "URL processada: %s | Provider: %s | Usuário: %s | Canal: %s",
                    url,
                    provider,
                    message.author,
                    message.channel,
                )

                video_path = await asyncio.to_thread(
                    download_with_timeout,
                    provider,
                    url,
                    temp_dir,
                    max_size,
                )

                if video_path.stat().st_size > max_size:

                    logger.info(
                        "Vídeo acima do limite. Iniciando compressão | URL: %s",
                        url,
                    )

                    async with COMPRESSION_LIMIT:

                        video_path = await asyncio.to_thread(
                            compress_video,
                            video_path,
                            max_size,
                        )

                    logger.info(
                        "Compressão concluída | Tamanho: %.2f MiB | URL: %s",
                        video_path.stat().st_size / (1024 * 1024),
                        url,
                    )

                if video_path.stat().st_size > max_size:
                    raise ValueError(
                        "O vídeo ultrapassa o limite de upload do Discord."
                    )

                await message.channel.send(
                    content=(
                        f"🎬 Conteúdo compartilhado por "
                        f"{message.author.mention}"
                    ),
                    file=discord.File(
                        str(video_path),
                        filename=f"mediabridge_{provider}{video_path.suffix}",
                    ),
                    allowed_mentions=discord.AllowedMentions.none(),
                )

                logger.info(
                    "Vídeo enviado com sucesso | Provider: %s | URL: %s",
                    provider,
                    url,
                )

                return True

            except MediaDownloadTimeout:

                logger.warning(
                    "Tempo máximo de download excedido | URL: %s",
                    url,
                )

                await send_error(
                    message.channel,
                    "⚠️ O download demorou mais que o permitido.",
                )

            except MediaFileNotFound as error:

                logger.warning(
                    "Arquivo não encontrado | Provider: %s | Erro: %s",
                    provider,
                    error,
                )

                await send_error(
                    message.channel,
                    "⚠️ O vídeo não foi encontrado após o download.",
                )

            except MediaProviderError as error:

                logger.error(
                    "Erro no Provider %s: %s",
                    provider,
                    error,
                )

                await send_error(
                    message.channel,
                    "⚠️ Não foi possível identificar o processador desse conteúdo.",
                )

            except MediaProcessError as error:

                logger.error(
                    "Falha interna no processo de download: %s",
                    error,
                )

                await send_error(
                    message.channel,
                    "⚠️ Ocorreu uma falha interna ao processar o vídeo.",
                )

            except MediaDownloadError as error:

                logger.warning(
                    "Falha no download | Provider: %s | URL: %s | Erro: %s",
                    provider,
                    url,
                    error,
                )

                await send_error(
                    message.channel,
                    "⚠️ Não consegui baixar esse conteúdo. "
                    "Verifique se ele está público e disponível.",
                )

            except subprocess.TimeoutExpired:

                logger.warning(
                    "Tempo máximo de compressão excedido | URL: %s",
                    url,
                )

                await send_error(
                    message.channel,
                    "⚠️ O vídeo demorou demais para ser comprimido.",
                )

            except DownloadError as error:

                logger.warning(
                    "Falha direta do yt-dlp | Provider: %s | Erro: %s",
                    provider,
                    error,
                )

                await send_error(
                    message.channel,
                    "⚠️ Não consegui acessar esse conteúdo.",
                )

            except (ValueError, FileNotFoundError) as error:

                logger.warning(
                    "Processamento não concluído: %s",
                    error,
                )

                await send_error(
                    message.channel,
                    "⚠️ Não consegui enviar esse vídeo. "
                    "Ele pode exceder o limite de tamanho do Discord.",
                )

            except discord.HTTPException:

                logger.exception(
                    "Erro ao enviar arquivo ao Discord."
                )

                await send_error(
                    message.channel,
                    "⚠️ O Discord recusou o upload do vídeo.",
                )

            except Exception:

                logger.exception(
                    "Erro inesperado no processamento."
                )

                await send_error(
                    message.channel,
                    "⚠️ Ocorreu um erro inesperado ao processar o conteúdo.",
                )

    return False

# Eventos do bot

@bot.event
async def on_ready():
    await bot.tree.sync()

    logger.info(
        "Slash Commands sincronizados."
    )

    logger.info(
        "Bot conectado como %s",
        bot.user,
    )

    logger.info(
        "Monitoramento ativo."
    )


@bot.event
async def on_message(
    message: discord.Message
):

    if message.author.bot or message.guild is None:
        return

    instagram_links = extract_instagram_links(
        message.content
    )

    tiktok_links = extract_tiktok_links(
        message.content
    )

    youtube_links = extract_youtube_links(
        message.content
    )

    links = list(dict.fromkeys(
        instagram_links
        + tiktok_links
        + youtube_links
    ))

    if not links:
        await bot.process_commands(message)
        return

    all_successful = True

    for url in links:

        success = await process_media(
            message,
            url,
        )

        if not success:
            all_successful = False

    settings = get_guild_settings(
        message.guild.id
    )

    if all_successful and settings["delete_original"]:

        try:
            await message.delete()

            logger.info(
                "Mensagem original removida."
            )

        except discord.Forbidden:
            logger.warning(
                "Sem permissão para apagar a mensagem original."
            )

        except discord.HTTPException:
            logger.exception(
                "Falha ao apagar mensagem original."
            )

    await bot.process_commands(message)


# Slash Command: Status

@bot.tree.command(
    name="status",
    description="Verifica se o MediaBridge Bot está online",
)
async def status_command(
        interaction: discord.Interaction
):
    await interaction.response.send_message(
        "✅ MediaBridge Bot online!"
    )


# Slash Command: Configuração

@bot.tree.command(
    name="config",
    description="Configura o MediaBridge Bot",
)
@app_commands.describe(
    deletar_mensagem="Ativar ou desativar a exclusão da mensagem original",
)
async def config_command(
        interaction: discord.Interaction,
        deletar_mensagem: bool,
):
    if not interaction.guild:
        await interaction.response.send_message(
            "❌ Este comando só pode ser utilizado em servidores.",
            ephemeral=True,
        )

        return

    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "❌ Você precisa ser administrador para utilizar este comando.",
            ephemeral=True,
        )

        return

    update_guild_settings(
        interaction.guild.id,
        {
            "delete_original":
                deletar_mensagem
        },
    )

    await interaction.response.send_message(
        (
            "✅ Configuração salva com sucesso.\n"
            f"Excluir mensagem original: "
            f"{deletar_mensagem}"
        ),
        ephemeral=True,
    )


# Slash Command: Configurações

@bot.tree.command(
    name="settings",
    description="Mostra as configurações atuais",
)
async def settings_command(
        interaction: discord.Interaction
):
    settings = get_guild_settings(
        interaction.guild.id
    )

    await interaction.response.send_message(
        (
            "⚙️ Configuração atual\n\n"
            f"Excluir mensagem original: "
            f"{settings['delete_original']}"
        ),
        ephemeral=True,
    )


# Slash Command: Ajuda

@bot.tree.command(
    name="help",
    description="Mostra os recursos do bot",
)
async def help_command(
    interaction: discord.Interaction
):

    await interaction.response.send_message(
        """
📱 **Plataformas suportadas**

✅ Instagram Reels
✅ Instagram Posts com vídeo
✅ TikTok Videos
✅ YouTube Shorts

🚧 **Em desenvolvimento**

• YouTube Shorts
• Compressão automática com FFmpeg
        """
    )

# Inicialização do bot

if __name__ == "__main__":

    try:

        logger.info(
            "Inicializando MediaBridge Bot..."
        )

        bot.run(TOKEN)

    except KeyboardInterrupt:

        logger.info(
            "Bot encerrado manualmente."
        )

    except Exception:

        logger.exception(
            "Falha fatal durante a inicialização."
        )
