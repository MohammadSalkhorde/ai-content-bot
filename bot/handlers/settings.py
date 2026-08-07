from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from database.operations import DatabaseOperations
from bot.keyboards.inline import InlineKeyboards
from utils.validators import Validators
import logging

logger = logging.getLogger(__name__)

db_ops = DatabaseOperations()

# Conversation states
POSTS_PER_DAY, INTERVAL_MINUTES = range(10, 12)

async def settings_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the settings menu.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    settings = db_ops.get_user_settings(chat_id)
    
    if not settings:
        await query.edit_message_text(
            "❌ ابتدا باید تنظیمات اولیه را انجام دهید.\n"
            "برای این کار /start را بزنید."
        )
        return
    
    text = (
        "⚙️ **تنظیمات**\n\n"
        f"📢 کانال: {settings.channel_id}\n"
        f"📚 دسته‌بندی: {settings.category}\n"
        f"📝 نوع محتوا: {settings.content_type}\n"
        f"📅 پست در روز: {settings.posts_per_day}\n"
        f"⏱ فاصله: {settings.interval_minutes} دقیقه\n"
        f"▶️ وضعیت انتشار: {'فعال ✅' if settings.is_posting_active else 'غیرفعال ❌'}\n\n"
        "یک گزینه را انتخاب کنید:"
    )
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboards.get_settings_menu(),
        parse_mode='Markdown'
    )

async def set_posts_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle setting posts per day.
    """
    query = update.callback_query
    await query.answer()
    
    # Clear any previous state
    chat_id = update.effective_user.id
    db_ops.clear_conversation_state(chat_id)
    context.user_data.clear()
    
    await query.edit_message_text(
        "📅 **تعداد پست در روز**\n\n"
        "لطفاً تعداد پست‌هایی که می‌خواهید در هر روز منتشر شوند را وارد کنید.\n"
        "حداقل: 1، حداکثر: 50\n\n"
        "عدد موردنظر را وارد کنید یا برای لغو /cancel را بزنید:"
    )
    return POSTS_PER_DAY

async def posts_input_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle posts per day input.
    """
    chat_id = update.effective_user.id
    text = update.message.text.strip()
    
    # Check if user wants to cancel
    if text.lower() == '/cancel':
        await update.message.reply_text("❌ عملیات لغو شد.")
        from bot.handlers.start import show_main_menu
        await show_main_menu(update, context)
        return ConversationHandler.END
    
    # Validate input
    if not Validators.validate_posts_per_day(text):
        await update.message.reply_text(
            "❌ لطفاً یک عدد معتبر بین ۱ تا ۵۰ وارد کنید."
        )
        return POSTS_PER_DAY
    
    posts_per_day = int(text)
    
    # Calculate interval based on posts per day (24 hours = 1440 minutes)
    interval_minutes = 1440 // posts_per_day
    
    # Save settings
    db_ops.save_user_settings(chat_id, posts_per_day=posts_per_day, interval_minutes=interval_minutes)
    
    await update.message.reply_text(
        f"✅ تعداد پست در روز به **{posts_per_day}** تغییر یافت.\n"
        f"⏱ فاصله بین پست‌ها به **{interval_minutes}** دقیقه تنظیم شد."
    )
    
    # Show settings again
    from bot.handlers.start import show_main_menu
    await show_main_menu(update, context)
    return ConversationHandler.END

async def set_interval_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle setting interval between posts.
    """
    query = update.callback_query
    await query.answer()
    
    # Clear any previous state
    chat_id = update.effective_user.id
    db_ops.clear_conversation_state(chat_id)
    context.user_data.clear()
    
    await query.edit_message_text(
        "⏱ **فاصله زمانی بین پست‌ها**\n\n"
        "لطفاً فاصله زمانی بین هر دو پست را به دقیقه وارد کنید.\n"
        "حداقل: 5 دقیقه، حداکثر: 1440 دقیقه (24 ساعت)\n\n"
        "عدد موردنظر را وارد کنید یا برای لغو /cancel را بزنید:"
    )
    return INTERVAL_MINUTES

async def interval_input_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle interval input.
    """
    chat_id = update.effective_user.id
    text = update.message.text.strip()
    
    # Check if user wants to cancel
    if text.lower() == '/cancel':
        await update.message.reply_text("❌ عملیات لغو شد.")
        from bot.handlers.start import show_main_menu
        await show_main_menu(update, context)
        return ConversationHandler.END
    
    # Validate input
    if not Validators.validate_interval_minutes(text):
        await update.message.reply_text(
            "❌ لطفاً یک عدد معتبر بین ۵ تا ۱۴۴۰ وارد کنید."
        )
        return INTERVAL_MINUTES
    
    interval_minutes = int(text)
    
    # Calculate posts per day based on interval
    posts_per_day = 1440 // interval_minutes
    
    # Save settings
    db_ops.save_user_settings(chat_id, interval_minutes=interval_minutes, posts_per_day=posts_per_day)
    
    await update.message.reply_text(
        f"✅ فاصله زمانی به **{interval_minutes}** دقیقه تغییر یافت.\n"
        f"📅 تعداد پست در روز به **{posts_per_day}** تنظیم شد."
    )
    
    # Show settings again
    from bot.handlers.start import show_main_menu
    await show_main_menu(update, context)
    return ConversationHandler.END

async def change_channel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle changing the channel.
    """
    query = update.callback_query
    await query.answer()
    
    # Clear any previous state
    chat_id = update.effective_user.id
    db_ops.clear_conversation_state(chat_id)
    context.user_data.clear()
    
    await query.edit_message_text(
        "📢 **تغییر کانال**\n\n"
        "لطفاً آیدی کانال جدید را وارد کنید.\n"
        "مثال: @my_channel یا -1001234567890\n\n"
        "⚠️ **توجه**:\n"
        "• ربات باید در کانال جدید به عنوان ادمین اضافه شده باشد\n"
        "• برای کانال‌های خصوصی از آیدی عددی استفاده کنید\n\n"
        "برای لغو /cancel را بزنید:"
    )
    context.user_data['changing_channel'] = True
    return CHANNEL_ID

async def change_content_type_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle changing content type.
    """
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "📝 **تغییر نوع محتوا**\n\n"
        "نوع محتوای جدید را انتخاب کنید:",
        reply_markup=InlineKeyboards.get_content_type_menu()
    )

async def content_type_change_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle content type selection from inline keyboard.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    content_type = query.data.replace('type_', '')
    
    # Save new content type
    db_ops.save_user_settings(chat_id, content_type=content_type)
    
    await query.edit_message_text(f"✅ نوع محتوا به '{content_type}' تغییر یافت.")
    
    # Show settings again
    await settings_handler(update, context)

async def start_posting_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle starting automatic posting.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    settings = db_ops.get_user_settings(chat_id)
    
    if not settings or not settings.channel_id:
        await query.edit_message_text(
            "❌ ابتدا تنظیمات را کامل کنید.\n"
            "لطفاً /start را بزنید."
        )
        return
    
    # Check if channel is still valid
    from core.channel_manager import ChannelManager
    from config.settings import config
    
    channel_manager = ChannelManager(config.BOT_TOKEN)
    is_admin = await channel_manager.check_is_admin(settings.channel_id)
    
    if not is_admin:
        await query.edit_message_text(
            "❌ ربات در کانال ادمین نیست!\n\n"
            "لطفاً:\n"
            "1️⃣ ربات را دوباره به عنوان ادمین اضافه کنید\n"
            "2️⃣ از آیدی عددی استفاده کنید\n"
            "3️⃣ دوباره تلاش کنید"
        )
        return
    
    # Activate posting
    db_ops.save_user_settings(chat_id, is_posting_active=True)
    
    # Schedule posts
    from core.scheduler import ContentScheduler
    scheduler = context.bot_data.get('scheduler')
    if scheduler:
        scheduler.schedule_user_posts(chat_id)
    
    await query.edit_message_text(
        "✅ انتشار محتوا شروع شد!\n\n"
        "ربات مطابق تنظیمات شما، به طور خودکار محتوا تولید و در کانال شما منتشر می‌کند.\n"
        "برای توقف انتشار، از منوی اصلی گزینه 'توقف انتشار' را انتخاب کنید."
    )
    
    # Show main menu
    from bot.handlers.start import show_main_menu
    await show_main_menu(update, context)

async def stop_posting_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle stopping automatic posting.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    
    # Deactivate posting
    db_ops.save_user_settings(chat_id, is_posting_active=False)
    
    # Remove scheduled job
    from core.scheduler import ContentScheduler
    scheduler = context.bot_data.get('scheduler')
    if scheduler:
        job_id = f"user_{chat_id}"
        if scheduler.scheduler.get_job(job_id):
            scheduler.scheduler.remove_job(job_id)
            logger.info(f"Removed scheduled job for user {chat_id}")
    
    await query.edit_message_text(
        "⏹ انتشار محتوا متوقف شد.\n\n"
        "برای شروع مجدد، از منوی اصلی گزینه 'شروع انتشار' را انتخاب کنید."
    )
    
    # Show main menu
    from bot.handlers.start import show_main_menu
    await show_main_menu(update, context)

async def settings_back_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle back to settings menu.
    """
    query = update.callback_query
    await query.answer()
    await settings_handler(update, context)

# Import for channel change
from bot.handlers.start import CHANNEL_ID

async def channel_change_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle channel change input.
    """
    chat_id = update.effective_user.id
    channel_id = update.message.text.strip()
    
    # Check if user wants to cancel
    if channel_id.lower() == '/cancel':
        await update.message.reply_text("❌ عملیات لغو شد.")
        context.user_data.pop('changing_channel', None)
        from bot.handlers.start import show_main_menu
        await show_main_menu(update, context)
        return ConversationHandler.END
    
    # Validate channel ID
    if not Validators.validate_channel_id(channel_id):
        await update.message.reply_text(
            "❌ لطفاً یک آیدی کانال معتبر وارد کنید.\n"
            "مثال: @my_channel یا -1001234567890"
        )
        return CHANNEL_ID
    
    # Check if bot is admin
    from core.channel_manager import ChannelManager
    from config.settings import config
    
    channel_manager = ChannelManager(config.BOT_TOKEN)
    is_admin = await channel_manager.check_is_admin(channel_id)
    
    if not is_admin:
        await update.message.reply_text(
            "❌ ربات در کانال موردنظر ادمین نیست!\n\n"
            "لطفاً:\n"
            "1️⃣ ربات را به عنوان ادمین اضافه کنید\n"
            "2️⃣ به ربات اجازه 'ارسال پیام' بدهید\n"
            "3️⃣ دوباره آیدی را وارد کنید"
        )
        return CHANNEL_ID
    
    # Save new channel
    db_ops.save_user_settings(chat_id, channel_id=channel_id)
    context.user_data.pop('changing_channel', None)
    
    await update.message.reply_text(f"✅ کانال به {channel_id} تغییر یافت.")
    
    # Show settings
    await settings_back_handler(update, context)
    return ConversationHandler.END