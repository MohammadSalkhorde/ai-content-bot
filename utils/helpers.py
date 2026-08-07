from datetime import datetime, timedelta
import pytz
import json
from config.settings import config

class Helpers:
    """
    Helpers class providing utility functions for the application.
    """
    
    @staticmethod
    def get_current_time():
        """
        Get the current time in the configured timezone.
        
        Returns:
            datetime: Current datetime in the configured timezone
        """
        tz = pytz.timezone(config.TIMEZONE)
        return datetime.now(tz)
    
    @staticmethod
    def format_datetime(dt):
        """
        Format a datetime object for display.
        
        Args:
            dt (datetime): Datetime to format
        
        Returns:
            str: Formatted datetime string
        """
        if not dt:
            return ""
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    
    @staticmethod
    def format_datetime_persian(dt):
        """
        Format a datetime object with Persian calendar.
        
        Args:
            dt (datetime): Datetime to format
        
        Returns:
            str: Formatted datetime string in Persian
        """
        if not dt:
            return ""
        # Simple format - can be extended with Persian calendar
        return dt.strftime("%Y/%m/%d %H:%M:%S")
    
    @staticmethod
    def calculate_next_publish_time(last_publish, interval_minutes):
        """
        Calculate the next publish time based on last publish and interval.
        
        Args:
            last_publish (datetime): Last publication time
            interval_minutes (int): Interval in minutes
        
        Returns:
            datetime: Next publish time
        """
        if not last_publish:
            return Helpers.get_current_time()
        
        next_time = last_publish + timedelta(minutes=interval_minutes)
        return next_time
    
    @staticmethod
    def truncate_text(text, max_length=100):
        """
        Truncate text to a maximum length with ellipsis.
        
        Args:
            text (str): Text to truncate
            max_length (int): Maximum length
        
        Returns:
            str: Truncated text
        """
        if not text:
            return ""
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."
    
    @staticmethod
    def get_status_emoji(status):
        """
        Get emoji for a status.
        
        Args:
            status (str): Status string
        
        Returns:
            str: Emoji for the status
        """
        status_emoji = {
            'pending': '⏳',
            'success': '✅',
            'failed': '❌',
            'active': '🟢',
            'inactive': '🔴',
            'started': '▶️',
            'stopped': '⏹'
        }
        return status_emoji.get(status, '❓')
    
    @staticmethod
    def parse_callback_data(data):
        """
        Parse callback data from Telegram inline keyboard.
        
        Args:
            data (str): Callback data string
        
        Returns:
            dict or None: Parsed data
        """
        try:
            if isinstance(data, str):
                return json.loads(data)
            return data
        except (json.JSONDecodeError, TypeError):
            return None
    
    @staticmethod
    def format_telegram_message(text):
        """
        Format text for Telegram with HTML tags.
        
        Args:
            text (str): Text to format
        
        Returns:
            str: Formatted text with HTML tags
        """
        if not text:
            return ""
        
        # Convert markdown-like syntax to HTML for Telegram
        # Bold: **text** -> <b>text</b>
        import re
        text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
        
        # Italic: *text* -> <i>text</i>
        text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
        
        # Underline: __text__ -> <u>text</u>
        text = re.sub(r'__(.*?)__', r'<u>\1</u>', text)
        
        # Code: `text` -> <code>text</code>
        text = re.sub(r'`(.*?)`', r'<code>\1</code>', text)
        
        # Line breaks
        text = text.replace('\n', '\n')
        
        return text
    
    @staticmethod
    def get_days_ago(dt):
        """
        Get days difference from current time.
        
        Args:
            dt (datetime): Datetime to compare
        
        Returns:
            str: Human-readable difference
        """
        if not dt:
            return ""
        
        now = Helpers.get_current_time()
        diff = now - dt
        
        if diff.days < 0:
            return "در آینده"
        elif diff.days == 0:
            if diff.seconds < 60:
                return "چند ثانیه پیش"
            elif diff.seconds < 3600:
                return f"{diff.seconds // 60} دقیقه پیش"
            else:
                return f"{diff.seconds // 3600} ساعت پیش"
        elif diff.days == 1:
            return "دیروز"
        elif diff.days < 7:
            return f"{diff.days} روز پیش"
        elif diff.days < 30:
            return f"{diff.days // 7} هفته پیش"
        elif diff.days < 365:
            return f"{diff.days // 30} ماه پیش"
        else:
            return f"{diff.days // 365} سال پیش"