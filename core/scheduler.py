from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timedelta
import logging
import asyncio
import pytz
from database.operations import DatabaseOperations
from core.ai_service import AIService
from core.channel_manager import ChannelManager
from config.settings import config

logger = logging.getLogger(__name__)

class ContentScheduler:
    """
    Content Scheduler class for managing automated content publishing.
    Handles scheduling, content generation, and publishing to channels.
    """
    
    def __init__(self, bot_token):
        """
        Initialize the Content Scheduler.
        
        Args:
            bot_token (str): Telegram bot token
        """
        # Initialize scheduler with timezone
        self.scheduler = BackgroundScheduler(timezone=config.TIMEZONE)
        
        # Initialize services
        self.ai_service = AIService()
        self.channel_manager = ChannelManager(bot_token)
        self.db_ops = DatabaseOperations()
        
        # Set timezone
        self.tz = pytz.timezone(config.TIMEZONE)
        
        # Create event loop for async operations
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        
        # Initialize channel manager
        try:
            self.loop.run_until_complete(self.channel_manager._ensure_initialized())
        except Exception as e:
            logger.error(f"Failed to initialize channel manager in scheduler: {e}")
    
    def start(self):
        """
        Start the scheduler and add the main job.
        """
        try:
            self.scheduler.start()
            logger.info("Scheduler started")
            
            # Add the main checking job that runs every minute
            self.scheduler.add_job(
                self.check_and_publish,
                IntervalTrigger(minutes=1),
                id='publish_job',
                replace_existing=True,
                max_instances=1
            )
            logger.info("✅ Added main check job to scheduler")
            
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
            raise
    
    def stop(self):
        """
        Stop the scheduler.
        """
        try:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")
    
    def check_and_publish(self):
        """
        Check all users and publish content if scheduled.
        This is the main method called by the scheduler.
        """
        try:
            logger.debug("🔍 Running scheduled check...")
            
            # Get all active users with settings
            session = self.db_ops.get_session()
            from database.models import User, UserSettings
            
            users = session.query(User).join(UserSettings).filter(
                User.is_active == True,
                UserSettings.is_posting_active == True,
                UserSettings.channel_id.isnot(None)
            ).all()
            
            if users:
                logger.info(f"📊 Found {len(users)} active users")
            
            current_time = datetime.now(self.tz)
            
            for user in users:
                settings = user.settings
                if not settings:
                    continue
                
                # Check if it's time to publish
                if self._should_publish(user.chat_id, settings, current_time):
                    logger.info(f"⏰ Time to publish for user {user.chat_id}")
                    try:
                        self.loop.run_until_complete(
                            self._publish_content(user.chat_id, settings)
                        )
                    except Exception as e:
                        logger.error(f"Error publishing content for {user.chat_id}: {e}")
            
            session.close()
            
        except Exception as e:
            logger.error(f"Error in check_and_publish: {e}")
    
    def _should_publish(self, chat_id, settings, current_time):
        """
        Check if it's time to publish based on last publication.
        
        Args:
            chat_id (int): User's chat ID
            settings (UserSettings): User's settings
            current_time (datetime): Current time
        
        Returns:
            bool: True if it's time to publish, False otherwise
        """
        try:
            # Get last publication time
            session = self.db_ops.get_session()
            from database.models import PublicationHistory
            
            last_pub = session.query(PublicationHistory).filter_by(
                user_id=settings.user_id,
                status='success'
            ).order_by(PublicationHistory.published_at.desc()).first()
            
            session.close()
            
            # If no previous publication, publish now
            if not last_pub:
                logger.info(f"📝 No previous publication for user {chat_id}, publishing now")
                return True
            
            # Calculate next publish time
            last_time = last_pub.published_at.replace(tzinfo=self.tz)
            next_time = last_time + timedelta(minutes=settings.interval_minutes)
            
            # Check if current time has passed next_time
            should_publish = current_time >= next_time
            
            if should_publish:
                logger.info(f"⏰ Next publish time reached for {chat_id}: {next_time.strftime('%H:%M')}")
            else:
                remaining = (next_time - current_time).total_seconds() / 60
                if remaining < 1:
                    logger.debug(f"⏰ Next publish in {remaining:.1f} minutes for {chat_id}")
            
            return should_publish
            
        except Exception as e:
            logger.error(f"Error checking publish time for {chat_id}: {e}")
            return False
    
    async def _publish_content(self, chat_id, settings):
        """
        Generate and publish content for a user.
        
        Args:
            chat_id (int): User's chat ID
            settings (UserSettings): User's settings
        """
        try:
            logger.info(f"📝 Generating content for user {chat_id}")
            logger.info(f"📚 Category: {settings.category}, Type: {settings.content_type}")
            
            # Generate content using AI
            content = self.ai_service.generate_with_fallback(
                settings.category,
                settings.content_type
            )
            
            # Check if content was generated successfully
            if not content or "❌" in content:
                logger.error(f"❌ Failed to generate content for user {chat_id}")
                # Record failed publication
                self.db_ops.add_publication(
                    chat_id,
                    content or "خطا در تولید محتوا",
                    settings.content_type,
                    settings.channel_id,
                    'failed'
                )
                return
            
            logger.info(f"✅ Content generated successfully ({len(content)} characters)")
            
            # Publish to channel
            success, message_id = await self.channel_manager.send_message_to_channel(
                settings.channel_id,
                content
            )
            
            # Record publication in history
            status = 'success' if success else 'failed'
            publication = self.db_ops.add_publication(
                chat_id,
                content,
                settings.content_type,
                settings.channel_id,
                status
            )
            
            if success:
                logger.info(f"✅ Content published successfully for user {chat_id}")
                logger.info(f"📨 Message ID: {message_id}")
            else:
                logger.error(f"❌ Failed to publish content for user {chat_id}")
                
        except Exception as e:
            logger.error(f"Error publishing content for {chat_id}: {e}")
            # Record failed publication
            try:
                self.db_ops.add_publication(
                    chat_id,
                    f"Error: {str(e)}",
                    settings.content_type,
                    settings.channel_id,
                    'failed'
                )
            except:
                pass
    
    def schedule_user_posts(self, chat_id):
        """
        Schedule or reschedule posts for a specific user.
        
        Args:
            chat_id (int): User's chat ID
        """
        try:
            # Get user settings
            settings = self.db_ops.get_user_settings(chat_id)
            if not settings:
                logger.warning(f"No settings found for user {chat_id}")
                return
            
            # Remove existing job for this user
            job_id = f"user_{chat_id}"
            if self.scheduler.get_job(job_id):
                self.scheduler.remove_job(job_id)
                logger.info(f"Removed existing job for user {chat_id}")
            
            # Add new job if posting is active
            if settings.is_posting_active:
                self.scheduler.add_job(
                    self._publish_user_content,
                    IntervalTrigger(minutes=settings.interval_minutes),
                    args=[chat_id],
                    id=job_id,
                    replace_existing=True,
                    max_instances=1
                )
                logger.info(f"✅ Schedule created for user {chat_id}")
                logger.info(f"📊 Interval: {settings.interval_minutes} minutes")
            else:
                logger.info(f"Posting is inactive for user {chat_id}")
                
        except Exception as e:
            logger.error(f"Error scheduling user posts for {chat_id}: {e}")
    
    def _publish_user_content(self, chat_id):
        """
        Publish content for a specific user (called by individual jobs).
        
        Args:
            chat_id (int): User's chat ID
        """
        try:
            # Get user settings
            settings = self.db_ops.get_user_settings(chat_id)
            
            # Check if settings exist and posting is active
            if not settings or not settings.is_posting_active:
                logger.debug(f"Posting inactive for user {chat_id}, skipping")
                return
            
            # Publish content
            self.loop.run_until_complete(
                self._publish_content(chat_id, settings)
            )
            
        except Exception as e:
            logger.error(f"Error in _publish_user_content for {chat_id}: {e}")
    
    def get_scheduled_jobs(self):
        """
        Get all scheduled jobs.
        
        Returns:
            list: List of scheduled job objects
        """
        return self.scheduler.get_jobs()