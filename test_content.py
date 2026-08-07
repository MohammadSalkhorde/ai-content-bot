import os
import sys
from dotenv import load_dotenv

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
load_dotenv()

from core.ai_service import AIService

def test_content():
    ai = AIService()
    
    # تست با حوزه‌های مختلف
    test_cases = [
        ("برنامه‌نویسی پایتون و جنگو", "آموزشی"),
        # ("خیاطی و طراحی لباس", "آموزشی"),
        # ("آشپزی و شیرینی‌پزی", "آموزشی"),
    ]
    
    for category, content_type in test_cases:
        print(f"\n{'='*60}")
        print(f"📝 Testing: {content_type} about {category}")
        print('='*60)
        
        content = ai.generate_with_fallback(category, content_type)
        
        if content and "❌" not in content:
            print("✅ Content generated successfully!")
            print(f"\n{content}")
            print(f"\n{'='*60}")
            print(f"📊 Length: {len(content)} characters")
            print(f"📊 Words: {len(content.split())}")
            print('='*60)
        else:
            print("❌ Failed to generate content")
            print(content)

if __name__ == "__main__":
    test_content()