#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
فایل تست برای بررسی اتصال به Gemini API
قبل از اجرای ربات، این فایل رو اجرا کن تا مطمئن بشی همه چیز درسته
"""

import os
import sys
from dotenv import load_dotenv

# تنظیم مسیر پروژه
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# بارگذاری متغیرهای محیطی
load_dotenv(os.path.join(project_root, '.env'))

from core.ai_service import AIService

def test_gemini():
    """تست اتصال به Gemini"""
    print("=" * 50)
    print("🤖 Gemini API Test")
    print("=" * 50)
    
    ai_service = AIService()
    
    # تست اتصال
    print("\n📡 Testing connection...")
    if not ai_service.test_connection():
        print("\n❌ Gemini API connection failed!")
        print("Please check your API key in .env file")
        return False
    
    print("\n" + "=" * 50)
    
    # تست تولید محتوا با چندین نوع مختلف
    test_cases = [
        ("برنامه‌نویسی پایتون", "آموزشی"),
        ("هوش مصنوعی", "مقاله"),
        ("تکنولوژی", "خبری")
    ]
    
    for category, content_type in test_cases:
        print(f"\n📝 Testing: {content_type} about {category}")
        print("-" * 30)
        
        content = ai_service.generate_with_fallback(category, content_type)
        
        if content and "❌" not in content:
            print("✅ Content generated successfully!")
            print(f"📄 Length: {len(content)} characters")
            print(f"📄 Words: {len(content.split())}")
            print("\n--- Sample (first 200 chars) ---")
            print(content[:200] + "...")
            print("--- End of Sample ---")
        else:
            print("❌ Content generation failed!")
            print(f"Error: {content}")
            return False
    
    print("\n" + "=" * 50)
    print("✅ All tests passed successfully!")
    print("=" * 50)
    return True

if __name__ == "__main__":
    test_gemini()