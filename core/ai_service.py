import requests
import logging
import time
from config.settings import config

logger = logging.getLogger(__name__)

class AIService:
    
    def __init__(self):
        self.gemini_api_key = config.GEMINI_API_KEY
        
        self.models = [
            "gemini-3.6-flash",
            "gemini-3.5-flash",
            "gemini-3.5-flash-lite",
            "gemini-3.1-flash-lite",
            "gemini-2.5-flash",
            "gemini-2.5-pro",
            "gemini-2.0-flash",
            "gemini-pro"
        ]
        
        self.current_model = self.models[0]
        
        if not self.gemini_api_key:
            logger.warning("⚠️ Gemini API Key not found!")
    
    def generate_content(self, category, content_type):
        prompt = self._build_prompt(category, content_type)
        return self._generate_with_gemini(prompt)
    
    def _build_prompt(self, category, content_type):
        """ساخت پرامپت پویا برای هر حوزه و سبک محتوایی"""
        
        style_descriptions = {
            'آموزشی': """
📚 **سبک آموزشی:** محتوای گام‌به‌گام، عملی و کاربردی
- مناسب برای آموزش مهارت‌ها و تکنیک‌ها
- شامل مثال‌های عینی و قابل اجرا
- ساختار: مقدمه → مراحل → نکات → جمع‌بندی
- زبان: ساده، روان و قابل فهم
""",
            
            'مقاله': """
📰 **سبک مقاله:** محتوای تحلیلی، تخصصی و عمیق
- مناسب برای بررسی موضوعات از زوایای مختلف
- شامل تحلیل، نقد و دیدگاه‌های متفاوت
- ساختار: مقدمه → بدنه با زیربخش‌ها → نتیجه‌گیری
- زبان: رسمی، حرفه‌ای و مستند
""",
            
            'خبری': """
📢 **سبک خبری:** محتوای سریع، دقیق و به‌روز
- مناسب برای اطلاع‌رسانی رویدادها و اخبار
- شامل اطلاعات کلیدی (چه، کی، کجا، چرا، چگونه)
- ساختار: تیتر → لید → جزئیات → نقل قول
- زبان: بی‌طرفانه، واقع‌گرا و مختصر
""",
            
            'تبلیغاتی': """
💎 **سبک تبلیغاتی:** محتوای جذاب، متقاعدکننده و تاثیرگذار
- مناسب برای معرفی محصول، خدمات یا برند
- شامل مزایا، ویژگی‌ها و فراخوان به اقدام
- ساختار: تیتر جذاب → مشکل → راه‌حل → CTA
- زبان: احساسی، انگیزشی و متقاعدکننده
"""
        }
        
        return f"""شما یک نویسنده حرفه‌ای و متخصص در حوزه **{category}** هستید که محتوای باکیفیت تولید می‌کنید.

**اطلاعات سفارش محتوا:**
- 📚 **حوزه تخصصی:** {category}
- 🎯 **سبک محتوایی:** {content_type}

**راهنمای سبک انتخابی:**
{style_descriptions.get(content_type, 'سبک محتوایی استاندارد و حرفه‌ای')}

**دستورالعمل تولید محتوا:**

1. **مخاطب:** افراد حرفه‌ای و علاقه‌مندان به حوزه {category} که به دنبال محتوای ارزشمند و کاربردی هستند.

2. **ویژگی‌های محتوا:**
   - 📌 با یک تیتر جذاب و حرفه‌ای شروع کن
   - 🔥 محتوا باید جذاب، خواندنی و مفید باشد
   - 💡 شامل نکات کلیدی و ارزشمند
   - 🎯 دقیق، مختصر و مفید
   - ✅ با مثال‌های عملی و واقعی (اگر مناسب حوزه است)
   - 📊 حدود ۴۰۰-۶۰۰ کلمه

3. **قالب‌بندی:**
   - استفاده از ایموجی‌های مرتبط با موضوع
   - استفاده از **متن پررنگ** برای کلمات کلیدی
   - پاراگراف‌بندی مناسب برای خوانایی بهتر
   - هشتگ‌های مرتبط در انتهای پست

4. **ساختار پیشنهادی:**
   - تیتر جذاب با ایموجی مناسب
   - مقدمه کوتاه و گیرا
   - بدنه اصلی با نکات کلیدی (حداقل ۳ بخش)
   - جمع‌بندی یا نتیجه‌گیری
   - هشتگ‌های مرتبط

5. **نکات مهم:**
   - محتوا باید کاملاً مرتبط با حوزه {category} باشد
   - از اصطلاحات تخصصی مناسب استفاده کن
   - محتوا باید ارزش افزوده برای مخاطب داشته باشد
   - محتوا باید حداقل ۴۰۰ کلمه داشته باشد

**لطفاً فقط متن نهایی را بنویس و هیچ توضیح اضافی نده. محتوا باید کامل، دقیق و آماده انتشار در کانال تلگرام باشد.**
"""
    
    def _generate_with_gemini(self, prompt):
        """Generate content using Gemini API with automatic model fallback."""
        last_error = None
        
        for model in self.models:
            try:
                # برای مدل‌هایی که Rate Limit می‌خورن، کمی صبر کن
                if model != self.models[0]:
                    time.sleep(1)
                
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.gemini_api_key}"
                
                payload = {
                    "contents": [
                        {
                            "parts": [
                                {
                                    "text": prompt
                                }
                            ]
                        }
                    ],
                    "generationConfig": {
                        "temperature": 0.9,
                        "topK": 40,
                        "topP": 0.95,
                        "maxOutputTokens": 2048,
                        "stopSequences": []
                    }
                }
                
                response = requests.post(
                    url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=120
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    candidates = data.get('candidates', [])
                    if not candidates:
                        continue
                    
                    content = candidates[0].get('content', {})
                    parts = content.get('parts', [])
                    
                    if not parts:
                        continue
                    
                    text = parts[0].get('text', '')
                    
                    # بررسی کیفیت محتوا
                    if len(text.strip()) < 100:
                        logger.warning(f"Content too short from {model}: {len(text)} chars")
                        continue
                    
                    self.current_model = model
                    logger.info(f"✅ Generated with {model} ({len(text)} chars, {len(text.split())} words)")
                    return text.strip()
                    
                elif response.status_code == 429:
                    logger.warning(f"Rate limit for {model}, waiting 2 seconds...")
                    time.sleep(2)
                    continue
                    
                else:
                    logger.warning(f"Model {model} failed with status {response.status_code}")
                    last_error = f"Status: {response.status_code}"
                    continue
                    
            except requests.exceptions.Timeout:
                last_error = "Timeout"
                logger.warning(f"Model {model} timeout")
                continue
            except requests.exceptions.ConnectionError:
                last_error = "Connection error"
                logger.warning(f"Model {model} connection error")
                continue
            except Exception as e:
                last_error = str(e)
                logger.warning(f"Model {model} error: {e}")
                continue
        
        logger.error(f"❌ All models failed. Last error: {last_error}")
        return None
    
    def generate_with_fallback(self, category, content_type):
        """Generate content with fallback error handling."""
        try:
            content = self.generate_content(category, content_type)
            
            if content:
                return content
            
            return self._get_error_message()
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return self._get_error_message()
    
    def _get_error_message(self):
        """Get a user-friendly error message."""
        return """❌ متاسفانه در تولید محتوا خطایی رخ داد.

لطفاً موارد زیر را بررسی کنید:
1️⃣ کلید API Gemini معتبر است
2️⃣ سرویس Gemini فعال است
3️⃣ اتصال اینترنت برقرار است
4️⃣ دوباره تلاش کنید

اگر مشکل ادامه داشت، با پشتیبانی تماس بگیرید."""
    
    def test_connection(self):
        """Test the Gemini API connection."""
        logger.info("🔍 Testing Gemini API connection...")
        
        for model in self.models[:3]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.gemini_api_key}"
                
                payload = {
                    "contents": [
                        {
                            "parts": [
                                {
                                    "text": "سلام، یک تست ساده بنویس."
                                }
                            ]
                        }
                    ],
                    "generationConfig": {
                        "maxOutputTokens": 50
                    }
                }
                
                response = requests.post(
                    url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                
                if response.status_code == 200:
                    logger.info(f"✅ Gemini API connection successful with model: {model}")
                    self.current_model = model
                    return True
                    
                elif response.status_code == 404:
                    logger.warning(f"⚠️ Model {model} not found (404)")
                    continue
                else:
                    logger.warning(f"⚠️ Model {model} returned {response.status_code}")
                    continue
                    
            except Exception as e:
                logger.warning(f"⚠️ Model {model} test error: {e}")
                continue
        
        logger.error("❌ No working Gemini model found!")
        return False