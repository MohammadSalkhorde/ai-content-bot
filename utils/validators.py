import re

class Validators:
    """
    Validators class providing validation methods for user inputs.
    """
    
    @staticmethod
    def validate_channel_id(channel_id):
        """
        Validate Telegram channel ID format.
        
        Args:
            channel_id (str): Channel ID to validate
        
        Returns:
            bool: True if valid, False otherwise
        """
        if not channel_id:
            return False
        
        # Check if it's a valid channel ID format
        # Can be @username or negative number (-1001234567890)
        if channel_id.startswith('@'):
            # Username format: only alphanumeric and underscore, min 5 chars
            pattern = r'^@[a-zA-Z0-9_]{5,}$'
            return bool(re.match(pattern, channel_id))
        elif channel_id.startswith('-100'):
            # Numeric channel ID format: -100 followed by at least 8 digits
            pattern = r'^-100[0-9]{8,}$'
            return bool(re.match(pattern, channel_id))
        else:
            return False
    
    @staticmethod
    def validate_category(category):
        """
        Validate category name.
        
        Args:
            category (str): Category name to validate
        
        Returns:
            bool: True if valid, False otherwise
        """
        if not category:
            return False
        
        # Category should be between 3 and 100 characters
        if len(category) < 3 or len(category) > 100:
            return False
        
        # Should contain at least one alphanumeric character or Persian letter
        import re
        if not re.search(r'[a-zA-Z\u0600-\u06FF0-9]', category):
            return False
        
        return True
    
    @staticmethod
    def validate_content_type(content_type):
        """
        Validate content type.
        
        Args:
            content_type (str): Content type to validate
        
        Returns:
            bool: True if valid, False otherwise
        """
        valid_types = ['آموزشی', 'مقاله', 'خبری', 'تبلیغاتی']
        return content_type in valid_types
    
    @staticmethod
    def validate_posts_per_day(posts_per_day):
        """
        Validate posts per day value.
        
        Args:
            posts_per_day (str): Posts per day value to validate
        
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            num = int(posts_per_day)
            return 1 <= num <= 50
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_interval_minutes(interval):
        """
        Validate interval in minutes.
        
        Args:
            interval (str): Interval value to validate
        
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            num = int(interval)
            return 5 <= num <= 1440  # Between 5 minutes and 24 hours
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def sanitize_text(text):
        """
        Sanitize text input by removing excessive whitespace and harmful characters.
        
        Args:
            text (str): Text to sanitize
        
        Returns:
            str: Sanitized text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove potentially harmful characters (HTML tags, etc.)
        import re
        text = re.sub(r'<[^>]+>', '', text)
        
        return text