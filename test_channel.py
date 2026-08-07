import os
import sys
import asyncio
from dotenv import load_dotenv

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
load_dotenv()

from core.channel_manager import ChannelManager
from config.settings import config

async def test_membership():
    chat_id = 6189816651  # چت آی دی خودت
    channel_id = "-1003810461207"  # آیدی کانال
    
    print(f"🔍 Testing membership for user {chat_id} in channel {channel_id}")
    
    manager = ChannelManager(config.BOT_TOKEN)
    
    # تست عضویت
    is_member = await manager.check_membership(chat_id, channel_id)
    
    if is_member:
        print("✅ User IS a member!")
    else:
        print("❌ User is NOT a member!")
        
        # تست اطلاعات کانال
        print("\n📡 Getting channel info...")
        info = await manager.get_channel_info(channel_id)
        if info:
            print(f"✅ Channel found: {info['title']} (ID: {info['id']})")
        else:
            print("❌ Channel not found!")

if __name__ == "__main__":
    asyncio.run(test_membership())