from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from database.operations import DatabaseOperations
from bot.keyboards.inline import InlineKeyboards
from utils.validators import Validators
import logging

logger = logging.getLogger(__name__)

db_ops = DatabaseOperations()

# Conversation states
CATEGORY = 20

async def manage_categories_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle category management menu.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    
    # Get active categories
    categories = db_ops.get_active_categories(chat_id)
    
    if not categories:
        await query.edit_message_text(
            "📝 **مدیریت دسته‌بندی‌ها**\n\n"
            "هیچ دسته‌بندی فعالی وجود ندارد.\n"
            "برای افزودن دسته جدید، گزینه زیر را انتخاب کنید:",
            reply_markup=InlineKeyboards.get_category_management_menu([])
        )
        return
    
    text = "📝 **مدیریت دسته‌بندی‌ها**\n\n"
    text += "دسته‌بندی‌های فعال شما:\n\n"
    
    for i, category in enumerate(categories, 1):
        text += f"{i}. {category.category_name}\n"
    
    text += "\nبرای حذف یک دسته، روی آن کلیک کنید.\n"
    text += "⚠️ با حذف دسته، تنظیمات انتشار شما نیز تغییر خواهد کرد."
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboards.get_category_management_menu(categories)
    )

async def delete_category_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle deleting a category.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    category_id = int(query.data.replace('delete_category_', ''))
    
    # Get category details
    categories = db_ops.get_active_categories(chat_id)
    category = next((c for c in categories if c.id == category_id), None)
    
    if not category:
        await query.edit_message_text("❌ دسته‌بندی موردنظر یافت نشد.")
        return
    
    # Check if this is the current category
    settings = db_ops.get_user_settings(chat_id)
    
    if settings and settings.category == category.category_name:
        await query.edit_message_text(
            f"⚠️ **هشدار!**\n\n"
            f"دسته‌بندی '{category.category_name}' در حال استفاده است.\n"
            f"با حذف این دسته، تنظیمات انتشار شما نیز پاک خواهد شد.\n\n"
            "آیا مطمئن هستید؟",
            reply_markup=InlineKeyboards.get_confirmation_menu('delete_category', category_id)
        )
    else:
        # Delete directly
        success = db_ops.delete_category(chat_id, category_id)
        if success:
            await query.edit_message_text(
                f"✅ دسته‌بندی '{category.category_name}' با موفقیت حذف شد."
            )
            await manage_categories_handler(update, context)
        else:
            await query.edit_message_text("❌ خطا در حذف دسته‌بندی.")

async def confirm_delete_category_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle confirming category deletion.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    category_id = int(query.data.replace('confirm_delete_category_', ''))
    
    # Get category details
    categories = db_ops.get_active_categories(chat_id)
    category = next((c for c in categories if c.id == category_id), None)
    
    if not category:
        await query.edit_message_text("❌ دسته‌بندی موردنظر یافت نشد.")
        return
    
    # Delete category
    success = db_ops.delete_category(chat_id, category_id)
    
    if success:
        # Update settings if this was the current category
        settings = db_ops.get_user_settings(chat_id)
        if settings and settings.category == category.category_name:
            db_ops.save_user_settings(chat_id, category=None, is_posting_active=False)
            logger.info(f"Removed category {category.category_name} from settings for user {chat_id}")
        
        await query.edit_message_text(
            f"✅ دسته‌بندی '{category.category_name}' با موفقیت حذف شد.\n"
            "تنظیمات انتشار در صورت نیاز به‌روزرسانی شد."
        )
        await manage_categories_handler(update, context)
    else:
        await query.edit_message_text("❌ خطا در حذف دسته‌بندی.")

async def add_category_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle adding a new category.
    """
    query = update.callback_query
    await query.answer()
    
    # Clear any previous state
    chat_id = update.effective_user.id
    db_ops.clear_conversation_state(chat_id)
    context.user_data.clear()
    
    await query.edit_message_text(
        "➕ **افزودن دسته‌بندی جدید**\n\n"
        "لطفاً نام دسته‌بندی جدید را وارد کنید:\n"
        "مثال: برنامه‌نویسی پایتون\n\n"
        "برای لغو /cancel را بزنید."
    )
    context.user_data['adding_category'] = True
    return CATEGORY

async def add_category_input_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle category input for adding a new category.
    """
    chat_id = update.effective_user.id
    category_name = update.message.text.strip()
    
    # Check if user wants to cancel
    if category_name.lower() == '/cancel':
        await update.message.reply_text("❌ عملیات لغو شد.")
        context.user_data.pop('adding_category', None)
        from bot.handlers.start import show_main_menu
        await show_main_menu(update, context)
        return ConversationHandler.END
    
    # Validate category
    if not Validators.validate_category(category_name):
        await update.message.reply_text(
            "❌ لطفاً یک نام معتبر وارد کنید.\n"
            "دسته‌بندی باید بین ۳ تا ۱۰۰ کاراکتر باشد."
        )
        return CATEGORY
    
    # Check if category already exists
    categories = db_ops.get_active_categories(chat_id)
    if any(c.category_name == category_name for c in categories):
        await update.message.reply_text(
            f"❌ دسته‌بندی '{category_name}' قبلاً وجود دارد."
        )
        return CATEGORY
    
    # Add category
    category = db_ops.add_category(chat_id, category_name)
    
    if not category:
        await update.message.reply_text(
            "❌ خطا در افزودن دسته‌بندی. لطفاً دوباره تلاش کنید."
        )
        return CATEGORY
    
    # Update settings if no category is set
    settings = db_ops.get_user_settings(chat_id)
    if not settings or not settings.category:
        db_ops.save_user_settings(chat_id, category=category_name)
    
    context.user_data.pop('adding_category', None)
    
    await update.message.reply_text(
        f"✅ دسته‌بندی '{category_name}' با موفقیت اضافه شد."
    )
    
    # Show categories management
    from bot.handlers.start import show_main_menu
    await show_main_menu(update, context)
    return ConversationHandler.END

async def stats_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle showing statistics.
    """
    query = update.callback_query
    await query.answer()
    
    chat_id = update.effective_user.id
    user = db_ops.get_user(chat_id)
    
    if not user:
        await query.edit_message_text("❌ کاربر یافت نشد.")
        return
    
    # Get statistics
    stats = db_ops.get_publication_stats(chat_id)
    settings = db_ops.get_user_settings(chat_id)
    
    from utils.helpers import Helpers
    
    text = (
        "📊 **آمار و اطلاعات**\n\n"
        f"👤 کاربر: {chat_id}\n"
        f"📅 تاریخ ثبت: {Helpers.format_datetime(user.registration_date)}\n"
        f"🔄 آخرین فعالیت: {Helpers.format_datetime(user.last_activity)}\n\n"
        "📈 **آمار انتشار:**\n"
        f"📊 کل پست‌ها: {stats['total']}\n"
        f"✅ موفق: {stats['success']}\n"
        f"❌ ناموفق: {stats['failed']}\n"
        f"⏳ در انتظار: {stats['pending']}\n"
        f"📊 نرخ موفقیت: { (stats['success'] / stats['total'] * 100) if stats['total'] > 0 else 0:.1f}%\n\n"
        "⚙️ **تنظیمات فعلی:**\n"
        f"📢 کانال: {settings.channel_id if settings else 'تنظیم نشده'}\n"
        f"📚 دسته‌بندی: {settings.category if settings else 'تنظیم نشده'}\n"
        f"📝 نوع محتوا: {settings.content_type if settings else 'تنظیم نشده'}\n"
        f"📅 پست در روز: {settings.posts_per_day if settings else 'تنظیم نشده'}\n"
        f"⏱ فاصله: {settings.interval_minutes if settings else 'تنظیم نشده'} دقیقه\n"
        f"▶️ وضعیت: {'فعال ✅' if settings and settings.is_posting_active else 'غیرفعال ❌'}"
    )
    
    await query.edit_message_text(text, parse_mode='Markdown')