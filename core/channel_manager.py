from telegram import Bot
from telegram.error import TelegramError, BadRequest
import logging

logger = logging.getLogger(__name__)

class ChannelManager:
    """
    Channel Manager class for handling Telegram channel operations.
    Manages bot initialization, membership checks, and message sending.
    """
    
    def __init__(self, bot_token):
        """
        Initialize the Channel Manager with a bot token.
        
        Args:
            bot_token (str): Telegram bot token
        """
        self.bot = Bot(token=bot_token)
        self._initialized = False
    
    async def _ensure_initialized(self):
        """
        Ensure the bot is initialized before making API calls.
        This handles the asynchronous initialization required by newer versions.
        """
        if not self._initialized:
            try:
                await self.bot.initialize()
                self._initialized = True
                logger.info("✅ Bot initialized successfully")
            except Exception as e:
                logger.error(f"❌ Failed to initialize bot: {e}")
                raise
    
    async def check_membership(self, chat_id, channel_id):
        """
        Check if a user is a member of a specific channel.
        
        Args:
            chat_id (int): The user's chat ID
            channel_id (str): The channel ID (with or without @)
        
        Returns:
            bool: True if user is a member, False otherwise
        """
        try:
            # If channel_id is empty, skip check
            if not channel_id:
                return True
            
            # Ensure bot is initialized
            await self._ensure_initialized()
            
            # Clean the channel ID (remove @ if present)
            clean_channel_id = channel_id
            if clean_channel_id.startswith('@'):
                clean_channel_id = clean_channel_id[1:]
            
            logger.info(f"🔍 Checking membership for user {chat_id} in channel {clean_channel_id}")
            
            try:
                # Get the member information
                member = await self.bot.get_chat_member(chat_id=clean_channel_id, user_id=chat_id)
                
                # Check if user is a member, admin, or creator
                if member.status in ['member', 'administrator', 'creator']:
                    logger.info(f"✅ User {chat_id} is a member of {clean_channel_id}")
                    return True
                else:
                    logger.info(f"User {chat_id} status: {member.status}")
                    return False
                    
            except BadRequest as e:
                # If channel not found, allow access (skip check)
                if "Chat not found" in str(e) or "USER_NOT_PARTICIPANT" in str(e):
                    logger.warning(f"Channel {clean_channel_id} not found or user not in channel")
                    return False
                else:
                    logger.error(f"BadRequest in membership check: {e}")
                    return False
                    
        except TelegramError as e:
            logger.error(f"Telegram error in membership check: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error in membership check: {e}")
            return False
    
    async def check_is_admin(self, channel_id):
        """
        Check if the bot is an admin in a specific channel.
        
        Args:
            channel_id (str): The channel ID (with or without @)
        
        Returns:
            bool: True if bot is admin, False otherwise
        """
        try:
            # If channel_id is empty, return False
            if not channel_id:
                return False
            
            # Ensure bot is initialized
            await self._ensure_initialized()
            
            # Clean the channel ID
            clean_channel_id = channel_id
            if clean_channel_id.startswith('@'):
                clean_channel_id = clean_channel_id[1:]
            
            logger.info(f"🔍 Checking admin status in channel: {clean_channel_id}")
            
            try:
                # Get bot's member information
                bot_member = await self.bot.get_chat_member(chat_id=clean_channel_id, user_id=self.bot.id)
                
                # Check if bot is admin or creator
                if bot_member.status in ['administrator', 'creator']:
                    logger.info(f"✅ Bot is admin in channel: {clean_channel_id}")
                    return True
                else:
                    logger.info(f"Bot status: {bot_member.status}")
                    return False
                    
            except BadRequest as e:
                if "Chat not found" in str(e):
                    logger.warning(f"Channel {clean_channel_id} not found")
                    return False
                else:
                    logger.error(f"BadRequest in admin check: {e}")
                    return False
                    
        except TelegramError as e:
            logger.error(f"Telegram error in admin check: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error in admin check: {e}")
            return False
    
    async def send_message_to_channel(self, channel_id, message):
        """
        Send a message to a channel.
        
        Args:
            channel_id (str): The channel ID (with or without @)
            message (str): The message text to send
        
        Returns:
            tuple: (success, message_id) where success is bool and message_id is int or None
        """
        try:
            # If channel_id is empty, return False
            if not channel_id:
                logger.error("Channel ID is empty")
                return False, None
            
            # Ensure bot is initialized
            await self._ensure_initialized()
            
            # Clean the channel ID
            clean_channel_id = channel_id
            if clean_channel_id.startswith('@'):
                clean_channel_id = clean_channel_id[1:]
            
            logger.info(f"📤 Sending message to channel: {clean_channel_id}")
            
            # Send the message
            result = await self.bot.send_message(
                chat_id=clean_channel_id,
                text=message,
                parse_mode='HTML'
            )
            
            logger.info(f"✅ Message sent successfully to {clean_channel_id}, ID: {result.message_id}")
            return True, result.message_id
            
        except TelegramError as e:
            logger.error(f"Telegram error sending message: {e}")
            return False, None
        except Exception as e:
            logger.error(f"Unexpected error sending message: {e}")
            return False, None
    
    async def get_channel_info(self, channel_id):
        """
        Get information about a channel.
        
        Args:
            channel_id (str): The channel ID (with or without @)
        
        Returns:
            dict: Channel information including id, title, username, type
        """
        try:
            # If channel_id is empty, return None
            if not channel_id:
                return None
            
            # Ensure bot is initialized
            await self._ensure_initialized()
            
            # Clean the channel ID
            clean_channel_id = channel_id
            if clean_channel_id.startswith('@'):
                clean_channel_id = clean_channel_id[1:]
            
            # Get channel information
            chat = await self.bot.get_chat(chat_id=clean_channel_id)
            
            return {
                'id': chat.id,
                'title': chat.title,
                'username': chat.username,
                'type': chat.type
            }
            
        except TelegramError as e:
            logger.error(f"Telegram error getting channel info: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting channel info: {e}")
            return None
    
    async def get_bot_info(self):
        """
        Get information about the bot itself.
        
        Returns:
            dict: Bot information including id, username, first_name
        """
        try:
            # Ensure bot is initialized
            await self._ensure_initialized()
            
            # Get bot information
            me = await self.bot.get_me()
            
            return {
                'id': me.id,
                'username': me.username,
                'first_name': me.first_name,
                'is_bot': me.is_bot
            }
            
        except Exception as e:
            logger.error(f"Error getting bot info: {e}")
            return None