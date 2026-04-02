import os
import asyncio
import logging
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from google import genai
from google.genai import types

# Configuration
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
ALLOWED_USER_IDS = os.environ.get("ALLOWED_USER_IDS", "").split(",") # ex: "12345,67890"

# In-memory store (Zero-Retention)
user_context = {}
CONTEXT_EXPIRATION_MINUTES = 5

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialisation Gemini
if GEMINI_API_KEY:
    ai_client = genai.Client()
else:
    logger.error("GEMINI_API_KEY manquante.")

# Import RAG system
try:
    from rag import get_rag
    rag = get_rag()
    RAG_AVAILABLE = True
    logger.info("✅ RAG system loaded successfully")
except Exception as e:
    logger.warning(f"⚠️ RAG system not available: {e}")
    rag = None
    RAG_AVAILABLE = False

SYSTEM_PROMPT_BASE = """Tu es l'assistant technique de niveau 1 pour mes parents.
Règles strictes :
1. Sois extrêmement patient, rassurant et utilise des mots simples (pas de jargon technique).
2. Si tu vois une information bancaire (IBAN, solde, carte) ou un mot de passe sur l'image, signale-le immédiatement et refuse de traiter l'image pour des raisons de sécurité. N'écris JAMAIS ces informations dans ta réponse.
3. Si le problème semble critique (panique, piratage, système bloqué), dis que tu vas transférer le dossier à Jay.
4. Réponds toujours de manière concise, étape par étape.
"""

SYSTEM_PROMPT = SYSTEM_PROMPT_BASE

def is_allowed(user_id: str) -> bool:
    if not ALLOWED_USER_IDS or ALLOWED_USER_IDS == [""]:
        return True # Ouvert à tous si non défini (POC)
    return str(user_id) in ALLOWED_USER_IDS

async def cleanup_context_task():
    """Tâche de fond pour purger la RAM des photos orphelines (ex: envoi d'une photo sans message après)."""
    while True:
        try:
            now = datetime.now()
            to_delete = []
            for uid, data in user_context.items():
                if now - data["timestamp"] > timedelta(minutes=CONTEXT_EXPIRATION_MINUTES):
                    to_delete.append(uid)
            
            for uid in to_delete:
                del user_context[uid]
                logger.info(f"Purge automatique du contexte (RAM) pour l'utilisateur {uid}.")
                
            await asyncio.sleep(60) # Vérification toutes les minutes
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Erreur dans le cleanup : {e}")
            await asyncio.sleep(60)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.message.from_user.id):
        await update.message.reply_text("Désolé, l'accès à cet assistant est restreint.")
        return

    await update.message.reply_text(
        "Coucou ! Je suis l'assistant de Jay. Si tu as un souci avec la télé, l'ordinateur ou le téléphone, "
        "envoie-moi une note vocale pour m'expliquer, et une photo de l'écran si tu peux !"
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if not is_allowed(user_id): return

    photo_file = await update.message.photo[-1].get_file()
    photo_bytes = await photo_file.download_as_bytearray()
    
    # Stockage RAM uniquement (Zero-Retention)
    user_context[user_id] = {
        "photo_bytes": photo_bytes,
        "timestamp": datetime.now()
    }
    logger.info(f"Photo reçue en RAM pour {user_id}")
    
    await update.message.reply_text("J'ai bien reçu la photo. Dis-moi ce qui coince (par texte ou par note vocale) !")

async def handle_voice_or_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if not is_allowed(user_id): return
    
    status_msg = await update.message.reply_text("Je regarde ça, donne-moi une seconde...")
    
    # Start with base system prompt
    system_prompt = SYSTEM_PROMPT_BASE
    
    # Add RAG context if available
    if RAG_AVAILABLE and rag:
        try:
            user_text = update.message.text if update.message.text else ""
            rag_context = rag.get_context_for_prompt(user_text, max_chunks=2)
            if rag_context:
                system_prompt += f"\n\n{rag_context}"
                logger.info(f"✅ RAG context injected for user {user_id}")
        except Exception as e:
            logger.error(f"RAG error: {e}")
    
    contents = [types.Part.from_text(text=system_prompt)]
    
    # Contexte (Photo)
    context_data = user_context.get(user_id)
    if context_data:
        if datetime.now() - context_data["timestamp"] < timedelta(minutes=CONTEXT_EXPIRATION_MINUTES):
            contents.append(types.Part.from_bytes(
                data=bytes(context_data["photo_bytes"]),
                mime_type="image/jpeg"
            ))
        del user_context[user_id]
        logger.info(f"Photo consommée et purgée de la RAM pour {user_id}")

    # Input utilisateur (Audio ou Texte)
    if update.message.voice:
        voice_file = await update.message.voice.get_file()
        voice_bytes = await voice_file.download_as_bytearray()
        contents.append(types.Part.from_bytes(
            data=bytes(voice_bytes),
            mime_type="audio/ogg" # Natif Telegram
        ))
    elif update.message.text:
        contents.append(types.Part.from_text(text=update.message.text))

    try:
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=contents
        )
        answer = response.text
        
        # Escalade
        if any(word in answer.lower() for word in ["transférer à jay", "dossier à jay", "urgence"]):
            logger.info(f"Escalade détectée pour l'utilisateur {user_id}")
            #TODO: Implémenter l'alerte directe à Jay
            
        await status_msg.edit_text(answer)
        
    except Exception as e:
        logger.error(f"Erreur IA : {e}")
        await status_msg.edit_text("Oups, j'ai eu un petit bug en réfléchissant. Tu peux répéter ?")

async def post_init(application: Application) -> None:
    # Lancement de la tâche de fond pour la purge de la RAM
    asyncio.create_task(cleanup_context_task())

def main() -> None:
    if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
        logger.error("TELEGRAM_BOT_TOKEN et GEMINI_API_KEY sont requises.")
        return

    application = Application.builder().token(TELEGRAM_TOKEN).post_init(post_init).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.VOICE | filters.TEXT & ~filters.COMMAND, handle_voice_or_text))

    logger.info("🤖 Bot Hotline Darons démarré (Production Mode).")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
