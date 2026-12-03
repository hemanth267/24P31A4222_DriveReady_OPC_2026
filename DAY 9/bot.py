import os
import asyncio
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)
from team import graph

load_dotenv()
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is missing. Add it to your .env file.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome = (
        "Welcome to Ecom AI Assistant! 🛒\n\n"
        "I can help you with:\n"
        "• Product details and prices\n"
        "• Product availability\n"
        "• Order placement guidance\n"
        "• Order status\n"
        "• Returns, refunds and FAQs\n\n"
        "Try: 'What is the price of the wireless mouse?'"
    )
    await update.message.reply_text(welcome)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send me a question about products, orders, delivery, returns or payments."
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Your Telegram chat ID is: {update.effective_chat.id}")

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    chat_id = update.effective_chat.id
    await update.message.chat.send_action("typing")

    try:
        # Run the synchronous LangGraph workflow without blocking Telegram's event loop.
        result = await asyncio.to_thread(
            graph.invoke,
            {"message": user_text, "chat_id": str(chat_id)},
        )
        answer = result.get("response", "Sorry, I couldn't prepare a response.")
        await update.message.reply_text(answer)
    except Exception:
        logger.exception("Error while processing customer message")
        await update.message.reply_text(
            "Sorry, something went wrong while processing your request. Please try again."
        )

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    logger.info("E-commerce Telegram bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
