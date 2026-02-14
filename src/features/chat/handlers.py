from telegram import Update
from telegram.ext import ContextTypes
from src.features.ai.gemini_service import gemini_service
from src.features.context.supabase_service import supabase_service
from src.features.leads.serpapi_service import serpapi_service
from src.features.leads.sheets_service import report_service
from src.config import settings
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

# Executor for blocking calls
executor = ThreadPoolExecutor(max_workers=5)

async def run_blocking(func, *args):
    """Runs a blocking function in a separate thread."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(executor, func, *args)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /start command.
    """
    user_id = update.effective_user.id
    welcome_text = (
        "¡Hola! Soy tu asistente de Leads. \n"
        "Dime qué estás buscando (ej: 'Dentistas en Madrid' o 'Pizzerías en Buenos Aires') "
        "y te enviaré un reporte detallado con los resultados."
    )
    
    # Save context (fire and forget or await?)
    await run_blocking(supabase_service.save_message, user_id, "assistant", welcome_text)
    
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = "Simplemente escribe lo que buscas. Ej: 'Gimnasios en Medellín'."
    await update.message.reply_text(help_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Main message handler.
    Orchestrates the flow:
    1. Save User Message
    2. Extract Intent/Params
    3. Action (Search or Chat)
    4. Save Assistant Response
    """
    user_id = update.effective_user.id
    text = update.message.text
    
    if not text:
        return

    # 1. Save User Message (Blocking DB call)
    await run_blocking(supabase_service.save_message, user_id, "user", text)
    
    # 2. Extract Params (Blocking LLM call)
    params = await run_blocking(gemini_service.extract_search_parameters, text)
    
    query = params.get("query")
    location = params.get("location")
    
    # Logic: If both query and location look present and meaningful, trigger search.
    # Otherwise, treat as conversation.
    if query and location and query != text: 
        # "query != text" is a heuristic; sometimes extract_parameters returns the whole text as query if it fails logic
        # But let's trust the logic: if we have distinct query and location.
        
        await update.message.reply_text(f"🔍 Buscando '{query}' en '{location}'... Dame un momento.")
        
        # 3a. Search Leads (Blocking API) -> SerpApi
        # Increased limit to 200 as requested
        target_limit = 200
        
        await update.message.reply_text(f"⏳ Procesando hasta {target_limit} resultados únicos y extrayendo emails... Esto puede tomar cerca de un minuto.")
        
        leads = await run_blocking(serpapi_service.search_businesses, query, location, target_limit)
        
        if leads:
            await update.message.reply_text(f"✅ Encontré {len(leads)} resultados. Generando reporte...")
            
            # 3b. Generate CSV Report (Blocking internal IO)
            report_title = f"{query} - {location}"
            report_path = await run_blocking(report_service.generate_report, report_title, leads)
            
            if "Error" in report_path:
                response_text = "❌ Hubo un error generando el reporte. Por favor intenta de nuevo."
            else:
                 # Send CSV file
                 try:
                     await update.message.reply_document(
                         document=open(report_path, 'rb'), 
                         filename=f"leads.csv",
                         caption=f"🚀 Aquí tienes tus leads para '{query}' en '{location}'."
                     )
                     response_text = "Reporte enviado." # Internal log, not sent as text again usually
                 except Exception as e:
                     logger.error(f"Error sending CSV: {e}")
                     response_text = "⚠️ Se generó el archivo pero hubo un error al enviarlo por Telegram."
        else:
            response_text = f"⚠️ No encontré resultados para '{query}' en '{location}'."
    else:
        # 3c. General Chat
        # Get history (Blocking DB)
        chat_history = await run_blocking(supabase_service.get_context, user_id)
        # Generate Text Response (Blocking LLM)
        response_text = await run_blocking(gemini_service.generate_response, text, chat_history)

    # 4. Save Assistant Response (Blocking DB)
    await run_blocking(supabase_service.save_message, user_id, "assistant", response_text)
    
    # Send response
    await update.message.reply_text(response_text)
