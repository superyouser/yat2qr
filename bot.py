import os
import qrcode
from PIL import Image
from flask import Flask, request
from telegram import Update, Bot
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL")

app = Flask(name)
bot = Bot(token=TOKEN)

telegram_app = ApplicationBuilder().token(TOKEN).build()

def generate_qr_with_logo(text):
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(text)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    logo = Image.open("logo.png")

    qr_width, qr_height = img.size
    logo_size = qr_width // 4
    logo = logo.resize((logo_size, logo_size))

    pos = ((qr_width - logo_size) // 2, (qr_height - logo_size) // 2)
    img.paste(logo, pos, mask=logo if logo.mode == "RGBA" else None)

    filename = "qr_logo.png"
    img.save(filename)
    return filename

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Kirim teks untuk dijadikan QR dengan logo.")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    filename = generate_qr_with_logo(update.message.text)
    await update.message.reply_photo(photo=open(filename, "rb"))

telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

@app.route(f"/{TOKEN}", methods=["POST"])
async def webhook():
    update = Update.de_json(request.get_json(force=True), bot)
    await telegram_app.process_update(update)
    return "ok"

@app.route("/")
def index():
    return "Bot is running"

if name == "main":
    telegram_app.bot.set_webhook(url=f"{RENDER_URL}/{TOKEN}")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))