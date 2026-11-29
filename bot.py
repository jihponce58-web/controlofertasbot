import os
import re
import emoji
import logging

from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)

TOKEN = os.environ["BOT_TOKEN"]

LINKS = re.compile(
    r"(?:t\.me/|telegram\.me/|chat\.whatsapp\.com/)",
    re.IGNORECASE
)

SALUDOS = re.compile(
    r"^(hola|buenas|buenos dias|buenos días|buenas tardes|buenas noches|gracias|ok|vale|perfecto|saludos|me interesa)[\s.!?,]*$",
    re.IGNORECASE
)

async def moderar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if not msg:
        return

    if msg.sender_chat:
        return

    if not update.effective_user:
        return

    miembro = await context.bot.get_chat_member(
        msg.chat_id, update.effective_user.id
    )

    propietario = miembro.status == "creator"
    admin = miembro.status in ("creator", "administrator")

    texto = msg.text or msg.caption or ""
    entidades = list(msg.entities or []) + list(msg.caption_entities or [])

    enlaces = texto + " " + " ".join(
        e.url or "" for e in entidades
    )

    if not propietario and LINKS.search(enlaces):
        await msg.delete()
        return

    if admin:
        return

    if msg.sticker or msg.animation:
        await msg.delete()
        return

    if emoji.emoji_count(texto) or any(
        e.type == "custom_emoji" for e in entidades
    ):
        await msg.delete()
        return

    if msg.reply_to_message:
        await msg.delete()
        return

    if SALUDOS.fullmatch(texto.strip()):
        await msg.delete()
        return

async def errores(update, context):
    logging.error("Error de moderacion: %s", type(context.error).__name__)

app = Application.builder().token(TOKEN).build()

app.add_handler(MessageHandler(
    filters.ChatType.GROUPS & ~filters.StatusUpdate.ALL,
    moderar
))

app.add_error_handler(errores)

print("BOT DE CONTROL INICIADO", flush=True)

app.run_polling()
