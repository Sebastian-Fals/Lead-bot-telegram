from src.config import settings
from src.features.chat.bot import setup_application
import logging

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Leads Finder Bot...")
    logger.info(f"Using Model: {settings.MODEL_NAME}")
    
    application = setup_application()
    application.run_polling()

if __name__ == "__main__":
    main()
