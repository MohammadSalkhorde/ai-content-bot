#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import asyncio
import logging

# Fix for Windows event loop issue
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ConversationHandler,
    ContextTypes
)

from config.settings import config
from database.models import init_db
from core.scheduler import ContentScheduler
from core.ai_service import AIService
from bot.handlers import start, settings, content

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, config.LOG_LEVEL)
)
logger = logging.getLogger(__name__)

# Conversation states
CATEGORY, CONTENT_TYPE, CHANNEL_ID = range(1, 4)
POSTS_PER_DAY, INTERVAL_MINUTES = range(10, 12)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Global error handler for the bot."""
    logger.error(f"Update {update} caused error {context.error}")
    
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ خطایی رخ داد. لطفاً دوباره تلاش کنید.\n"
                "در صورت تکرار مشکل، با پشتیبانی تماس بگیرید."
            )
    except Exception as e:
        logger.error(f"Error in error handler: {e}")

async def run_bot():
    """Async function to run the bot."""
    try:
        # Test Gemini API connection
        logger.info("Testing Gemini API connection...")
        ai_service = AIService()
        if ai_service.test_connection():
            logger.info("✅ Gemini API connection successful!")
        else:
            logger.warning("⚠️ Gemini API connection failed! Please check your API key.")
        
        # Initialize database
        logger.info("Initializing database...")
        init_db()
        logger.info("✅ Database initialized successfully")
        
        # Create application
        application = Application.builder().token(config.BOT_TOKEN).build()
        
        # Initialize scheduler
        scheduler = ContentScheduler(config.BOT_TOKEN)
        scheduler.start()
        
        # Store scheduler in application for access in handlers
        application.bot_data['scheduler'] = scheduler
        
        # ==================== CONVERSATION HANDLERS ====================
        
        # Start conversation handler
        start_conv = ConversationHandler(
            entry_points=[CommandHandler('start', start.start_command)],
            states={
                CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, start.category_handler)],
                CONTENT_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, start.content_type_handler)],
                CHANNEL_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, start.channel_id_handler)],
            },
            fallbacks=[CommandHandler('cancel', start.cancel_handler)],
            allow_reentry=True
        )
        application.add_handler(start_conv)
        
        # Settings conversation handler
        settings_conv = ConversationHandler(
            entry_points=[
                CallbackQueryHandler(settings.set_posts_handler, pattern='^set_posts$'),
                CallbackQueryHandler(settings.set_interval_handler, pattern='^set_interval$'),
            ],
            states={
                POSTS_PER_DAY: [MessageHandler(filters.TEXT & ~filters.COMMAND, settings.posts_input_handler)],
                INTERVAL_MINUTES: [MessageHandler(filters.TEXT & ~filters.COMMAND, settings.interval_input_handler)],
            },
            fallbacks=[CommandHandler('cancel', start.cancel_handler)],
            allow_reentry=True,
            per_message=False
        )
        application.add_handler(settings_conv)
        
        # Channel change conversation handler
        channel_conv = ConversationHandler(
            entry_points=[CallbackQueryHandler(settings.change_channel_handler, pattern='^change_channel$')],
            states={
                CHANNEL_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, settings.channel_change_handler)],
            },
            fallbacks=[CommandHandler('cancel', start.cancel_handler)],
            allow_reentry=True,
            per_message=False
        )
        application.add_handler(channel_conv)
        
        # Add category conversation handler
        category_conv = ConversationHandler(
            entry_points=[CallbackQueryHandler(content.add_category_handler, pattern='^add_category$')],
            states={
                CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, content.add_category_input_handler)],
            },
            fallbacks=[CommandHandler('cancel', start.cancel_handler)],
            allow_reentry=True,
            per_message=False
        )
        application.add_handler(category_conv)
        
        # ==================== CALLBACK QUERY HANDLERS ====================
        
        # Settings callbacks
        application.add_handler(CallbackQueryHandler(settings.settings_handler, pattern='^settings$'))
        application.add_handler(CallbackQueryHandler(settings.change_content_type_handler, pattern='^change_content_type$'))
        application.add_handler(CallbackQueryHandler(settings.content_type_change_selected, pattern='^type_'))
        application.add_handler(CallbackQueryHandler(settings.start_posting_handler, pattern='^start_posting$'))
        application.add_handler(CallbackQueryHandler(settings.stop_posting_handler, pattern='^stop_posting$'))
        application.add_handler(CallbackQueryHandler(settings.settings_back_handler, pattern='^back_to_settings$'))
        
        # Navigation callbacks
        application.add_handler(CallbackQueryHandler(start.show_main_menu, pattern='^back_to_main$'))
        application.add_handler(CallbackQueryHandler(start.show_main_menu, pattern='^noop$'))
        application.add_handler(CallbackQueryHandler(start.show_main_menu, pattern='^cancel$'))
        
        # Category management callbacks
        application.add_handler(CallbackQueryHandler(content.manage_categories_handler, pattern='^manage_categories$'))
        application.add_handler(CallbackQueryHandler(content.delete_category_handler, pattern='^delete_category_'))
        application.add_handler(CallbackQueryHandler(content.confirm_delete_category_handler, pattern='^confirm_delete_category_'))
        
        # Stats callback
        application.add_handler(CallbackQueryHandler(content.stats_handler, pattern='^stats$'))
        
        # ==================== ERROR HANDLER ====================
        
        application.add_error_handler(error_handler)
        
        # ==================== START BOT ====================
        
        logger.info("🚀 Starting bot...")
        
        # Get bot information
        try:
            bot_info = await application.bot.get_me()
            logger.info(f"🤖 Bot username: @{bot_info.username}")
        except Exception as e:
            logger.warning(f"Could not get bot info: {e}")
        
        logger.info("✅ Bot is ready!")
        
        # Start polling
        await application.initialize()
        await application.start()
        
        # Start polling with drop_pending_updates
        await application.updater.start_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )
        
        # Keep the bot running
        while True:
            await asyncio.sleep(3600)
        
    except asyncio.CancelledError:
        logger.info("Bot stopped")
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        import traceback
        traceback.print_exc()
        raise

def main():
    """Main function to start the bot."""
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()