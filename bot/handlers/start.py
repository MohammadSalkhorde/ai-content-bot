from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from database.operations import DatabaseOperations
from core.channel_manager import ChannelManager
from utils.validators import Validators
from config.settings import config
import logging

logger = logging.getLogger(__name__)

# Conversation states
CATEGORY, CONTENT_TYPE, CHANNEL_ID = range(1, 4)

# Initialize database operations and channel manager
db_ops = DatabaseOperations()
channel_manager = ChannelManager(config.BOT_TOKEN)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /start command.
    This is the entry point for the bot.
    """
    chat_id = update.effective_user.id
    logger.info(f"User {chat_id} started the bot")
    
    try:
        # Create or update user in database
        user = db_ops.create_or_update_user(chat_id)
        db_ops.update_user_activity(chat_id)
        
        # Check required channel membership if configured
        if config.REQUIRED_CHANNEL:
            try:
                is_member = await channel_manager.check_membership(chat_id, config.REQUIRED_CHANNEL)
                if not is_member:
                    keyboard = [[
                        InlineKeyboardButton(
                            "📢 عضویت در کانال",
                            url=f"https://t.me/{config.REQUIRED_CHANNEL[1:]}"
                        )
                    ]]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    
                    await update.message.reply_text(
                        f"👋 خوش آمدید!\n\n"
                        f"برای استفاده از ربات، لطفاً ابتدا در کانال {config.REQUIRED_CHANNEL} عضو شوید.\n"
                        f"پس از عضویت، دوباره /start را بزنید.",
                        reply_markup=reply_markup
                    )
                    return
            except Exception as e:
                logger.error(f"Error checking membership: {e}")
        
        # Check if user has existing settings
        settings = db_ops.get_user_settings(chat_id)
        
        if settings and settings.category and settings.content_type and settings.channel_id:
            # User already has settings, show main menu
            await show_main_menu(update, context)
            return ConversationHandler.END
        else:
            # Start setup process
            await update.message.reply_text(
                "🎯 به ربات تولید محتوای خودکار خوش آمدید!\n\n"
                "برای شروع، لطفاً به سوالات زیر پاسخ دهید:\n\n"
                "1️⃣ در چه زمینه‌ای می‌خواهید محتوا تولید شود؟\n"
                "مثال: برنامه‌نویسی پایتون، بازاریابی دیجیتال، آشپزی، ورزش، پزشکی، و ...\n\n"
                "📝 لطفاً پاسخ خود را به صورت دقیق و کامل وارد کنید."
            )
            return CATEGORY
            
    except Exception as e:
        logger.error(f"Error in start_command: {e}")
        await update.message.reply_text(
            "❌ خطایی رخ داد. لطفاً دوباره تلاش کنید.\n"
            "اگر مشکل ادامه داشت، با پشتیبانی تماس بگیرید."
        )
        return ConversationHandler.END

async def category_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the category input from the user.
    """
    chat_id = update.effective_user.id
    category = update.message.text.strip()
    
    # Validate category
    if not Validators.validate_category(category):
        await update.message.reply_text(
            "❌ لطفاً یک دسته‌بندی معتبر وارد کنید.\n\n"
            "دسته‌بندی باید:\n"
            "• بین ۳ تا ۱۰۰ کاراکتر باشد\n"
            "• حداقل یک حرف یا عدد داشته باشد\n\n"
            "مثال: برنامه‌نویسی پایتون"
        )
        return CATEGORY
    
    # Save category temporarily in context
    context.user_data['category'] = category
    
    await update.message.reply_text(
        f"✅ دسته‌بندی '{category}' ثبت شد!\n\n"
        "2️⃣ حالا بفرمایید می‌خواهید محتوا به چه صورتی تولید شود؟\n\n"
        "راهنما:\n"
        "• **آموزشی**: محتوای گام‌به‌گام و عملی با مثال‌های کاربردی\n"
        "• **مقاله**: تحلیل تخصصی و عمیق با دیدگاه‌های مختلف\n"
        "• **خبری**: گزارش رویدادها و اخبار به‌روز\n"
        "• **تبلیغاتی**: متن جذاب و متقاعدکننده برای معرفی\n\n"
        "لطفاً یکی از موارد بالا را دقیقاً وارد کنید:"
    )
    return CONTENT_TYPE

async def content_type_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the content type input from the user.
    """
    chat_id = update.effective_user.id
    content_type = update.message.text.strip()
    
    # Validate content type
    if not Validators.validate_content_type(content_type):
        await update.message.reply_text(
            "❌ لطفاً یکی از موارد زیر را دقیقاً وارد کنید:\n\n"
            "• آموزشی\n"
            "• مقاله\n"
            "• خبری\n"
            "• تبلیغاتی"
        )
        return CONTENT_TYPE
    
    # Save content type temporarily
    context.user_data['content_type'] = content_type
    
    await update.message.reply_text(
        f"✅ نوع محتوا '{content_type}' ثبت شد!\n\n"
        "3️⃣ حالا لطفاً آیدی کانالی که می‌خواهید محتوا در آن منتشر شود را وارد کنید.\n\n"
        "مثال: @my_channel یا -1001234567890\n\n"
        "⚠️ **توجه مهم**:\n"
        "• ربات باید در کانال شما به عنوان ادمین اضافه شده باشد\n"
        "• برای کانال‌های خصوصی از آیدی عددی استفاده کنید\n"
        "• آیدی عددی را از @userinfobot دریافت کنید"
    )
    return CHANNEL_ID

async def channel_id_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the channel ID input from the user.
    """
    chat_id = update.effective_user.id
    channel_id = update.message.text.strip()
    
    # Validate channel ID
    if not Validators.validate_channel_id(channel_id):
        await update.message.reply_text(
            "❌ لطفاً یک آیدی کانال معتبر وارد کنید.\n\n"
            "آیدی باید با @ شروع شود یا عددی منفی باشد.\n"
            "مثال: @my_channel یا -1001234567890\n\n"
            "💡 برای دریافت آیدی عددی:\n"
            "1. یک پیام در کانال بفرستید\n"
            "2. به @userinfobot بروید\n"
            "3. پیام را فوروارد کنید"
        )
        return CHANNEL_ID
    
    try:
        # Check if bot is admin in channel
        is_admin = await channel_manager.check_is_admin(channel_id)
        
        if not is_admin:
            await update.message.reply_text(
                f"❌ ربات در کانال '{channel_id}' ادمین نیست!\n\n"
                "لطفاً مراحل زیر را انجام دهید:\n\n"
                "1️⃣ به کانال خود بروید\n"
                "2️⃣ روی نام کانال → مدیریت (Manage) کلیک کنید\n"
                "3️⃣ روی 'افزودن ادمین' (Add Admin) کلیک کنید\n"
                "4️⃣ ربات @ContentForgeAI_Bot را انتخاب کنید\n"
                "5️⃣ به ربات اجازه 'ارسال پیام' بدهید\n"
                "6️⃣ دوباره آیدی کانال را وارد کنید"
            )
            return CHANNEL_ID
        
        # Get channel info for confirmation
        channel_info = await channel_manager.get_channel_info(channel_id)
        
        # Save all settings
        category = context.user_data.get('category')
        content_type = context.user_data.get('content_type')
        
        # Save to database
        db_ops.save_user_settings(
            chat_id,
            category=category,
            content_type=content_type,
            channel_id=channel_id,
            is_posting_active=False
        )
        
        # Add category to categories table
        db_ops.add_category(chat_id, category)
        
        # Clear conversation data
        context.user_data.clear()
        db_ops.clear_conversation_state(chat_id)
        
        channel_name = channel_info.get('title', channel_id) if channel_info else channel_id
        
        await update.message.reply_text(
            f"✅ تنظیمات شما با موفقیت ذخیره شد!\n\n"
            f"📢 کانال: {channel_name}\n"
            f"📚 دسته‌بندی: {category}\n"
            f"📝 نوع محتوا: {content_type}\n\n"
            "🎉 ربات آماده است!\n\n"
            "برای شروع انتشار محتوا، از منوی اصلی گزینه 'شروع انتشار' را انتخاب کنید.\n"
            "همچنین می‌توانید تنظیمات را از طریق منوی تنظیمات تغییر دهید."
        )
        
        # Show main menu
        await show_main_menu(update, context)
        return ConversationHandler.END
        
    except Exception as e:
        logger.error(f"Error in channel_id_handler: {e}")
        await update.message.reply_text(
            "❌ خطا در بررسی کانال. لطفاً دوباره تلاش کنید.\n\n"
            "اطمینان حاصل کنید:\n"
            "1️⃣ آیدی کانال را درست وارد کرده‌اید\n"
            "2️⃣ ربات در کانال ادمین است\n"
            "3️⃣ از آیدی عددی برای کانال‌های خصوصی استفاده کنید"
        )
        return CHANNEL_ID

async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Cancel the current conversation.
    """
    chat_id = update.effective_user.id
    db_ops.clear_conversation_state(chat_id)
    context.user_data.clear()
    
    await update.message.reply_text(
        "❌ عملیات لغو شد.\n\n"
        "برای شروع مجدد، /start را بزنید."
    )
    return ConversationHandler.END

async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Show the main menu to the user.
    """
    from bot.keyboards.inline import InlineKeyboards
    
    chat_id = update.effective_user.id
    settings = db_ops.get_user_settings(chat_id)
    
    if not settings:
        await update.message.reply_text(
            "❌ تنظیماتی یافت نشد.\n"
            "لطفاً /start را بزنید."
        )
        return
    
    status_text = "فعال ✅" if settings.is_posting_active else "غیرفعال ❌"
    
    text = (
        "🏠 **منوی اصلی**\n\n"
        f"📊 وضعیت انتشار: {status_text}\n"
        f"📢 کانال: {settings.channel_id}\n"
        f"📚 دسته‌بندی: {settings.category}\n"
        f"📝 نوع محتوا: {settings.content_type}\n"
        f"📅 پست در روز: {settings.posts_per_day}\n"
        f"⏱ فاصله: {settings.interval_minutes} دقیقه\n\n"
        "یک گزینه را انتخاب کنید:"
    )
    
    if update.message:
        await update.message.reply_text(
            text,
            reply_markup=InlineKeyboards.get_main_menu(),
            parse_mode='Markdown'
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            text,
            reply_markup=InlineKeyboards.get_main_menu(),
            parse_mode='Markdown'
        )