from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import json

class InlineKeyboards:
    """
    InlineKeyboards class providing all inline keyboard layouts for the bot.
    """
    
    @staticmethod
    def get_main_menu():
        """
        Main menu keyboard with all main actions.
        
        Returns:
            InlineKeyboardMarkup: Main menu keyboard
        """
        keyboard = [
            [
                InlineKeyboardButton("⚙️ تنظیمات", callback_data="settings"),
                InlineKeyboardButton("📊 آمار", callback_data="stats")
            ],
            [
                InlineKeyboardButton("▶️ شروع انتشار", callback_data="start_posting"),
                InlineKeyboardButton("⏹ توقف انتشار", callback_data="stop_posting")
            ],
            [
                InlineKeyboardButton("📝 مدیریت دسته‌بندی", callback_data="manage_categories")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_settings_menu():
        """
        Settings menu keyboard.
        
        Returns:
            InlineKeyboardMarkup: Settings menu keyboard
        """
        keyboard = [
            [
                InlineKeyboardButton("📅 تعداد پست در روز", callback_data="set_posts"),
                InlineKeyboardButton("⏱ فاصله زمانی", callback_data="set_interval")
            ],
            [
                InlineKeyboardButton("📢 تغییر کانال", callback_data="change_channel"),
                InlineKeyboardButton("📝 تغییر نوع محتوا", callback_data="change_content_type")
            ],
            [
                InlineKeyboardButton("🔙 بازگشت به منو", callback_data="back_to_main")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_content_type_menu():
        """
        Content type selection keyboard.
        
        Returns:
            InlineKeyboardMarkup: Content type menu keyboard
        """
        keyboard = [
            [
                InlineKeyboardButton("📚 آموزشی", callback_data="type_آموزشی"),
                InlineKeyboardButton("📰 مقاله", callback_data="type_مقاله")
            ],
            [
                InlineKeyboardButton("📰 خبری", callback_data="type_خبری"),
                InlineKeyboardButton("📢 تبلیغاتی", callback_data="type_تبلیغاتی")
            ],
            [
                InlineKeyboardButton("🔙 بازگشت به تنظیمات", callback_data="back_to_settings")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_category_management_menu(categories):
        """
        Category management keyboard with list of categories.
        
        Args:
            categories (list): List of ContentCategory objects
        
        Returns:
            InlineKeyboardMarkup: Category management keyboard
        """
        keyboard = []
        
        # Add categories as buttons
        if categories:
            for category in categories:
                keyboard.append([
                    InlineKeyboardButton(
                        f"❌ {category.category_name}",
                        callback_data=f"delete_category_{category.id}"
                    )
                ])
        else:
            keyboard.append([
                InlineKeyboardButton("📭 هیچ دسته‌ای وجود ندارد", callback_data="noop")
            ])
        
        # Add action buttons
        keyboard.append([
            InlineKeyboardButton("➕ افزودن دسته جدید", callback_data="add_category")
        ])
        keyboard.append([
            InlineKeyboardButton("🔙 بازگشت به منو", callback_data="back_to_main")
        ])
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_confirmation_menu(action, data):
        """
        Confirmation menu for important actions.
        
        Args:
            action (str): Action name
            data (str): Action data
        
        Returns:
            InlineKeyboardMarkup: Confirmation keyboard
        """
        keyboard = [
            [
                InlineKeyboardButton("✅ بله، مطمئنم", callback_data=f"confirm_{action}_{data}"),
                InlineKeyboardButton("❌ خیر، انصراف", callback_data="cancel")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_back_menu(callback_data="back_to_main"):
        """
        Simple back menu keyboard.
        
        Args:
            callback_data (str): Callback data for back button
        
        Returns:
            InlineKeyboardMarkup: Back menu keyboard
        """
        keyboard = [
            [InlineKeyboardButton("🔙 بازگشت", callback_data=callback_data)]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_pagination_menu(current_page, total_pages, prefix):
        """
        Pagination menu for long lists.
        
        Args:
            current_page (int): Current page index (0-based)
            total_pages (int): Total number of pages
            prefix (str): Prefix for callback data
        
        Returns:
            InlineKeyboardMarkup: Pagination keyboard
        """
        keyboard = []
        row = []
        
        if current_page > 0:
            row.append(InlineKeyboardButton("⬅️", callback_data=f"{prefix}_prev_{current_page}"))
        
        row.append(InlineKeyboardButton(f"{current_page + 1}/{total_pages}", callback_data="noop"))
        
        if current_page < total_pages - 1:
            row.append(InlineKeyboardButton("➡️", callback_data=f"{prefix}_next_{current_page}"))
        
        if row:
            keyboard.append(row)
        
        return InlineKeyboardMarkup(keyboard)