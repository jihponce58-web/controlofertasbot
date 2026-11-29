import os
import re
import emoji
from telegram import Update
from telegram.ext import (
    Application, MessageHandler,
    ContextTypes, filters
)

TOKEN = os.environ["BOT_TOKEN"]

LINKS = re.compile(
    r"(?:t\.me/|telegram\.me/|chat\.whatsapp\.com/)",
    re.IGNORECASE
)

async def moderar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if not msg or not update.effective_user:
        return

    miembro = await context.bot.get_chat_member(
        msg.chat_id, update.effective_user.id
    )

    propietario = miembro.status == "creator"
    admin = miembro.status in ("creator", "administrator")

    texto = msg.text or msg.caption or ""
    enlaces = texto + " " + " ".join(
        e.url or "" for e in
        list(msg.entities or []) +
        list(msg.caption_entities or [])
    )

    if not propietario and LINKS.search(enlaces):
        await msg.delete()
        return

    if admin:
        return

    if emoji.emoji_count(texto) or any(
        e.type == "custom_emoji" for e in
        list(msg.entities or []) +
        list(msg.caption_entities or [])
    ):
        await msg.delete()
        return
    if msg.sticker:
        await msg.delete()
        return
    if msg.reply_to_message:
        await msg.delete()

async def bienvenida(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bienvenido al grupo de ofertas de seguridad. "
        "Comparte ofertas reales y actualizadas. "
        "No se permiten comentarios, emoticonos, "
        "spam ni enlaces de otros grupos. "
        "Gracias por respetar las normas."
    )

app = Application.builder().token(TOKEN).build()

app.add_handler(MessageHandler(
    filters.StatusUpdate.NEW_CHAT_MEMBERS,
    bienvenida
))

app.add_handler(MessageHandler(
    filters.ChatType.GROUPS & ~filters.StatusUpdate.ALL,
    moderar
))

app.run_polling()

