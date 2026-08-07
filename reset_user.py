#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
from dotenv import load_dotenv

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
load_dotenv()

from database.operations import DatabaseOperations

def reset_user():
    """
    Reset user conversation state and settings.
    """
    # اینجا چت آی دی خودت رو بذار
    chat_id = 6189816651
    
    db = DatabaseOperations()
    
    # Clear conversation state
    db.clear_conversation_state(chat_id)
    print(f"✅ Cleared conversation state for {chat_id}")
    
    # Get user settings
    settings = db.get_user_settings(chat_id)
    if settings:
        print(f"\n📊 User settings found:")
        print(f"  Category: {settings.category}")
        print(f"  Content Type: {settings.content_type}")
        print(f"  Channel: {settings.channel_id}")
        print(f"  Posts/Day: {settings.posts_per_day}")
        print(f"  Interval: {settings.interval_minutes}")
        print(f"  Is Active: {settings.is_posting_active}")
        
        # Optionally reset posting status
        db.save_user_settings(chat_id, is_posting_active=False)
        print(f"\n✅ Reset posting status to inactive")
    else:
        print(f"\n❌ No settings found for user {chat_id}")
    
    print(f"\n✅ User reset completed!")
    print(f"💡 You can now restart the bot and send /start")

if __name__ == "__main__":
    reset_user()