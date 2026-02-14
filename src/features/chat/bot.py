from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from src.config import settings
from src.features.chat.handlers import start_command, help_command, handle_message

def setup_application():
    """Builds and configures the Telegram Bot Application."""
    application = ApplicationBuilder().token(settings.TELEGRAM_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    return application
