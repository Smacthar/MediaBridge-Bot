import os
import re
import asyncio
import logging
import tempfile
import json

from pathlib import Path
from logging.handlers import RotatingFileHandler

import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

load_dotenv()

CONFIG_FILE = Path(
    "config/guilds.json"
)

DEFAULT_CONFIG = {
    "delete_original": True,
    "max_downloads": 2,
    "send_processing_message": True
}

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError(
        "DISCORD_TOKEN não configurado no arquivo .env"
    )


def load_guild_config():
    if not CONFIG_FILE.exists():
        return {}

    with open(
            CONFIG_FILE,
            "r",
            encoding="utf-8"
    ) as file:
        return json.load(file)


def save_guild_config(config):
    with open(
            CONFIG_FILE,
            "w",
            encoding="utf-8"
    ) as file:
        json.dump(
            config,
            file,
            indent=4
        )


def get_guild_settings(
        guild_id: int
):
    config = load_guild_config()

    return config.get(
        str(guild_id),
        DEFAULT_CONFIG
    )


# Configuração de logs

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

file_handler = RotatingFileHandler(
    "logs/bot.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=5,
    encoding="utf-8"
)

file_handler.setFormatter(formatter)

console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

logger = logging.getLogger("mediabridge")
logger.setLevel(logging.INFO)

logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Detecta links convencionais de Instagram Reels

INSTAGRAM_PATTERN = re.compile(
    r"https?://(?:www\.)?instagram\.com/[^\s<>]+",
    re.IGNORECASE,
)

# Limita downloads simultâneos

DOWNLOAD_LIMIT = asyncio.Semaphore(2)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# Download do Reel

def download_reel(
        url: str,
        directory: str,
        max_size: int
) -> Path:
    options = {
        "format": "best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "outtmpl": str(Path(directory) / "reel.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 2,
        "max_filesize": max_size,
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            )
        },
    }

    # Caso utilize cookies futuramente:
    #
    # if Path("instagram_cookies.txt").exists():
    #     options["cookiefile"] = "instagram_cookies.txt"

    with YoutubeDL(options) as ydl:
        ydl.extract_info(url, download=True)

    files = [
        path
        for path in Path(directory).glob("reel.*")
        if path.is_file() and not path.name.endswith(".part")
    ]

    if not files:
        raise FileNotFoundError(
            "Vídeo não encontrado após o download."
        )

    video = max(
        files,
        key=lambda path: path.stat().st_size
    )

    if video.stat().st_size > max_size:
        raise ValueError(
            "O vídeo ultrapassa o limite de upload do Discord."
        )

    return video


@bot.event
async def on_ready():
    await bot.tree.sync()

    logger.info(
        "Slash Commands sincronizados."
    )

    logger.info(
        "Bot conectado como %s",
        bot.user
    )

    logger.info(
        "Monitoramento de Reels ativo."
    )


@bot.event
async def on_message(message: discord.Message):
    # Ignora mensagens do próprio bot e mensagens privadas

    if message.author.bot or message.guild is None:
        return

    links = list(
        dict.fromkeys(
            match.group(0).rstrip(".,!?)\"]}")
            for match in INSTAGRAM_PATTERN.finditer(
                message.content
            )
        )
    )

    if not links:
        return

    for url in links:

        async with DOWNLOAD_LIMIT:

            max_size = max(
                1,
                message.guild.filesize_limit - 256 * 1024
            )

            # Diretório temporário removido automaticamente

            with tempfile.TemporaryDirectory(
                    prefix="instareels_"
            ) as temp_dir:

                try:

                    logger.info(
                        "Reel detectado | Usuário: %s | Canal: %s",
                        message.author,
                        message.channel
                    )

                    video_path = await asyncio.to_thread(
                        download_reel,
                        url,
                        temp_dir,
                        max_size
                    )

                    await message.channel.send(
                        content=(
                            f"🎬 Reel compartilhado por "
                            f"{message.author.mention}"
                        ),
                        file=discord.File(
                            str(video_path),
                            filename=(
                                    "instagram_reel"
                                    + video_path.suffix
                            )
                        ),
                        allowed_mentions=discord.AllowedMentions.none()
                    )

                    if processing_message:
                        await processing_message.delete()

                    logger.info(
                        "Vídeo enviado com sucesso."
                    )

                    guild_settings = get_guild_settings(
                        message.guild.id
                    )

                    processing_message = None

                    if guild_settings["send_processing_message"]:
                        processing_message = await message.channel.send(
                            "⏳ Processando conteúdo..."
                        )

                    if guild_settings["delete_original"]:

                        try:

                            await message.delete()

                            logger.info(
                                "Mensagem original removida."
                            )

                        except discord.Forbidden:

                            if processing_message:
                                await processing_message.delete()

                            logger.warning(
                                "Sem permissão para apagar mensagens."
                            )

                        except discord.HTTPException:

                            if processing_message:
                                await processing_message.delete()

                            logger.warning(
                                "Falha ao apagar mensagem."
                            )

                except DownloadError:

                    if processing_message:
                        await processing_message.delete()

                    logger.warning(
                        "Não foi possível obter o Reel."
                    )

                    await message.channel.send(
                        "⚠️ Não consegui acessar esse Reel. "
                        "Verifique se ele é público e está disponível.",
                        allowed_mentions=discord.AllowedMentions.none()
                    )

                except (

                        ValueError,
                        FileNotFoundError
                ) as error:

                    logger.warning(
                        "Download não concluído: %s",
                        error
                    )

                    await message.channel.send(
                        "⚠️ Não consegui enviar esse vídeo. "
                        "Ele pode exceder o limite de tamanho do Discord.",
                        allowed_mentions=discord.AllowedMentions.none()
                    )

                except discord.HTTPException:

                    if processing_message:
                        await processing_message.delete()

                    logger.exception(
                        "Erro ao enviar arquivo ao Discord."
                    )

                    await message.channel.send(
                        "⚠️ O Discord recusou o upload do vídeo.",
                        allowed_mentions=discord.AllowedMentions.none()
                    )

                except Exception:

                    if processing_message:
                        await processing_message.delete()

                    logger.exception(
                        "Erro inesperado no processamento."
                    )

                    await message.channel.send(
                        "⚠️ Ocorreu um erro inesperado ao processar o Reel.",
                        allowed_mentions=discord.AllowedMentions.none()
                    )

    await bot.process_commands(message)


@bot.tree.command(
    name="status",
    description="Verifica se o MediaBridge Bot está online"
)
async def status_command(
        interaction: discord.Interaction
):
    await interaction.response.send_message(
        "✅ MediaBridge Bot online!"
    )


@bot.tree.command(
    name="config",
    description="Configura o MediaBridge Bot"
)
@app_commands.describe(
    deletar_mensagem="Ativar ou desativar a exclusão da mensagem original"
)
async def config_command(
        interaction: discord.Interaction,
        deletar_mensagem: bool
):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "❌ Você precisa ser administrador para utilizar este comando.",
            ephemeral=True
        )

        return

    config = load_guild_config()

    guild_id = str(
        interaction.guild.id
    )

    guild_config = config.get(
        guild_id,
        DEFAULT_CONFIG.copy()
    )

    guild_config[
        "delete_original"
    ] = deletar_mensagem

    config[guild_id] = guild_config

    save_guild_config(config)

    await interaction.response.send_message(
        (
            "✅ Configuração salva com sucesso.\n"
            f"Excluir mensagem original: "
            f"{deletar_mensagem}"
        ),
        ephemeral=True
    )


@bot.tree.command(
    name="processamento",
    description="Ativa ou desativa a mensagem de processamento"
)
@app_commands.describe(
    ativo="Exibir mensagem de processamento"
)
async def processamento_command(
        interaction: discord.Interaction,
        ativo: bool
):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "❌ Você precisa ser administrador para utilizar este comando.",
            ephemeral=True
        )

        return

    config = load_guild_config()

    guild_id = str(
        interaction.guild.id
    )

    guild_config = config.get(
        guild_id,
        DEFAULT_CONFIG.copy()
    )

    guild_config[
        "send_processing_message"
    ] = ativo

    config[guild_id] = guild_config

    save_guild_config(config)

    await interaction.response.send_message(
        (
            "✅ Configuração salva com sucesso.\n"
            f"Mensagem de processamento: "
            f"{ativo}"
        ),
        ephemeral=True
    )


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
