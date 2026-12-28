import os
import logging

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from agents.llm_service import generate_linkedin_post

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello! I am your AI Content Creation Agent.\n\n"
        "Send me a topic and I will create a LinkedIn post."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    topic = update.message.text

    await update.message.reply_text(
        "Creating your LinkedIn post"
    )

    try:
        post = generate_linkedin_post(topic)

        await update.message.reply_text(post)
    except:
        logging.exception("Post generation failed")

        await update.message.reply_text(
            "Something went wrong while generating content."
        )

def main():
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("Telegram token missing")

    app = (
        ApplicationBuilder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    app.add_handler(CommandHandler("start",start))
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~ filters.COMMAND,
            handle_message
        )
    )

    print("Telegram bot is running...")

    app.run_polling()

if __name__ == "__main__":
    main()