from sqlalchemy.orm import Session
from database.models import User, UserSettings, ContentCategory, PublicationHistory, ConversationState, get_session
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

class DatabaseOperations:
    """
    Database Operations class providing CRUD operations for all database models.
    Each method handles its own session management.
    """
    
    @staticmethod
    def get_session():
        """
        Get a new database session.
        Returns a SQLAlchemy session object.
        """
        return get_session()
    
    # ===================== USER OPERATIONS =====================
    
    @staticmethod
    def create_or_update_user(chat_id):
        """
        Create a new user or update an existing user's information.
        Returns the User object.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                user = User(chat_id=chat_id)
                session.add(user)
                session.commit()
                logger.info(f"New user created: {chat_id}")
            return user
        except Exception as e:
            session.rollback()
            logger.error(f"Error creating user {chat_id}: {e}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def get_user(chat_id):
        """
        Retrieve a user by their chat_id.
        Returns the User object or None if not found.
        """
        session = get_session()
        try:
            return session.query(User).filter_by(chat_id=chat_id).first()
        except Exception as e:
            logger.error(f"Error getting user {chat_id}: {e}")
            return None
        finally:
            session.close()
    
    @staticmethod
    def update_user_activity(chat_id):
        """
        Update the last_activity timestamp for a user.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if user:
                user.last_activity = datetime.now()
                session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating user activity {chat_id}: {e}")
        finally:
            session.close()
    
    @staticmethod
    def get_all_active_users():
        """
        Get all active users.
        Returns a list of User objects.
        """
        session = get_session()
        try:
            return session.query(User).filter_by(is_active=True).all()
        except Exception as e:
            logger.error(f"Error getting active users: {e}")
            return []
        finally:
            session.close()
    
    # ===================== USER SETTINGS OPERATIONS =====================
    
    @staticmethod
    def save_user_settings(chat_id, **kwargs):
        """
        Save or update user settings.
        Accepts keyword arguments for any UserSettings field.
        Returns the UserSettings object.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                logger.error(f"User {chat_id} not found for settings")
                return None
            
            settings = session.query(UserSettings).filter_by(user_id=user.id).first()
            if not settings:
                settings = UserSettings(user_id=user.id)
                session.add(settings)
            
            # Update all provided fields
            for key, value in kwargs.items():
                if hasattr(settings, key):
                    setattr(settings, key, value)
                    logger.debug(f"Updated {key} = {value} for user {chat_id}")
            
            session.commit()
            return settings
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving settings for {chat_id}: {e}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def get_user_settings(chat_id):
        """
        Get settings for a user by their chat_id.
        Returns the UserSettings object or None if not found.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                return None
            return session.query(UserSettings).filter_by(user_id=user.id).first()
        except Exception as e:
            logger.error(f"Error getting settings for {chat_id}: {e}")
            return None
        finally:
            session.close()
    
    @staticmethod
    def update_posting_status(chat_id, is_active):
        """
        Update the posting status for a user.
        """
        return DatabaseOperations.save_user_settings(chat_id, is_posting_active=is_active)
    
    # ===================== CONTENT CATEGORY OPERATIONS =====================
    
    @staticmethod
    def add_category(chat_id, category_name):
        """
        Add a new content category for a user.
        Returns the ContentCategory object or existing one if already exists.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                logger.error(f"User {chat_id} not found for category")
                return None
            
            # Check if category already exists
            existing = session.query(ContentCategory).filter_by(
                user_id=user.id,
                category_name=category_name,
                is_active=True
            ).first()
            
            if existing:
                logger.info(f"Category {category_name} already exists for {chat_id}")
                return existing
            
            category = ContentCategory(user_id=user.id, category_name=category_name)
            session.add(category)
            session.commit()
            logger.info(f"Added category {category_name} for {chat_id}")
            return category
        except Exception as e:
            session.rollback()
            logger.error(f"Error adding category for {chat_id}: {e}")
            return None
        finally:
            session.close()
    
    @staticmethod
    def get_active_categories(chat_id):
        """
        Get all active categories for a user.
        Returns a list of ContentCategory objects.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                return []
            return session.query(ContentCategory).filter_by(
                user_id=user.id,
                is_active=True
            ).all()
        except Exception as e:
            logger.error(f"Error getting categories for {chat_id}: {e}")
            return []
        finally:
            session.close()
    
    @staticmethod
    def delete_category(chat_id, category_id):
        """
        Soft delete a content category by setting is_active to False.
        Returns True if successful, False otherwise.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                return False
            
            category = session.query(ContentCategory).filter_by(
                id=category_id,
                user_id=user.id,
                is_active=True
            ).first()
            
            if category:
                category.is_active = False
                session.commit()
                logger.info(f"Deleted category {category_id} for {chat_id}")
                return True
            return False
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting category {category_id}: {e}")
            return False
        finally:
            session.close()
    
    @staticmethod
    def get_category_by_name(chat_id, category_name):
        """
        Get a category by name for a user.
        Returns the ContentCategory object or None.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                return None
            return session.query(ContentCategory).filter_by(
                user_id=user.id,
                category_name=category_name,
                is_active=True
            ).first()
        except Exception as e:
            logger.error(f"Error getting category by name: {e}")
            return None
        finally:
            session.close()
    
    # ===================== PUBLICATION HISTORY OPERATIONS =====================
    
    @staticmethod
    def add_publication(chat_id, content_text, content_type, channel_id, status='pending'):
        """
        Add a new publication to the history.
        Returns the PublicationHistory object.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                logger.error(f"User {chat_id} not found for publication")
                return None
            
            publication = PublicationHistory(
                user_id=user.id,
                content_text=content_text,
                content_type=content_type,
                channel_id=channel_id,
                status=status
            )
            session.add(publication)
            session.commit()
            logger.info(f"Added publication for {chat_id} with status {status}")
            return publication
        except Exception as e:
            session.rollback()
            logger.error(f"Error adding publication for {chat_id}: {e}")
            return None
        finally:
            session.close()
    
    @staticmethod
    def update_publication_status(publication_id, status):
        """
        Update the status of a publication.
        Returns True if successful, False otherwise.
        """
        session = get_session()
        try:
            publication = session.query(PublicationHistory).filter_by(id=publication_id).first()
            if publication:
                publication.status = status
                session.commit()
                logger.info(f"Updated publication {publication_id} status to {status}")
                return True
            return False
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating publication {publication_id}: {e}")
            return False
        finally:
            session.close()
    
    @staticmethod
    def get_user_publications(chat_id, limit=10):
        """
        Get recent publications for a user.
        Returns a list of PublicationHistory objects.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                return []
            return session.query(PublicationHistory).filter_by(
                user_id=user.id
            ).order_by(PublicationHistory.published_at.desc()).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting publications for {chat_id}: {e}")
            return []
        finally:
            session.close()
    
    @staticmethod
    def get_publication_stats(chat_id):
        """
        Get publication statistics for a user.
        Returns a dictionary with total, success, failed, and pending counts.
        """
        session = get_session()
        try:
            user = session.query(User).filter_by(chat_id=chat_id).first()
            if not user:
                return {'total': 0, 'success': 0, 'failed': 0, 'pending': 0}
            
            total = session.query(PublicationHistory).filter_by(user_id=user.id).count()
            success = session.query(PublicationHistory).filter_by(user_id=user.id, status='success').count()
            failed = session.query(PublicationHistory).filter_by(user_id=user.id, status='failed').count()
            pending = session.query(PublicationHistory).filter_by(user_id=user.id, status='pending').count()
            
            return {'total': total, 'success': success, 'failed': failed, 'pending': pending}
        except Exception as e:
            logger.error(f"Error getting stats for {chat_id}: {e}")
            return {'total': 0, 'success': 0, 'failed': 0, 'pending': 0}
        finally:
            session.close()
    
    # ===================== CONVERSATION STATE OPERATIONS =====================
    
    @staticmethod
    def get_conversation_state(chat_id):
        """
        Get the current conversation state for a user.
        Returns a tuple of (state, data_dict).
        """
        session = get_session()
        try:
            state = session.query(ConversationState).filter_by(chat_id=chat_id).first()
            if state:
                try:
                    data = json.loads(state.data) if state.data else {}
                except:
                    data = {}
                return state.state, data
            return None, {}
        except Exception as e:
            logger.error(f"Error getting conversation state for {chat_id}: {e}")
            return None, {}
        finally:
            session.close()
    
    @staticmethod
    def set_conversation_state(chat_id, state, data=None):
        """
        Set the conversation state for a user.
        """
        session = get_session()
        try:
            conv_state = session.query(ConversationState).filter_by(chat_id=chat_id).first()
            if not conv_state:
                conv_state = ConversationState(chat_id=chat_id)
                session.add(conv_state)
            
            conv_state.state = state
            conv_state.data = json.dumps(data) if data else '{}'
            session.commit()
            logger.debug(f"Set conversation state for {chat_id} to {state}")
        except Exception as e:
            session.rollback()
            logger.error(f"Error setting conversation state for {chat_id}: {e}")
        finally:
            session.close()
    
    @staticmethod
    def clear_conversation_state(chat_id):
        """
        Clear the conversation state for a user.
        """
        session = get_session()
        try:
            conv_state = session.query(ConversationState).filter_by(chat_id=chat_id).first()
            if conv_state:
                session.delete(conv_state)
                session.commit()
                logger.debug(f"Cleared conversation state for {chat_id}")
        except Exception as e:
            session.rollback()
            logger.error(f"Error clearing conversation state for {chat_id}: {e}")
        finally:
            session.close()