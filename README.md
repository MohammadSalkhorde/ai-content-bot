echo "# Eazy Python AI - ربات تولید محتوای خودکار تلگرام

یک ربات تلگرام هوشمند با استفاده از هوش مصنوعی Google Gemini که به‌صورت خودکار محتوا تولید و در کانال‌ها منتشر می‌کند.

## ویژگی‌ها

- 🤖 تولید محتوای هوشمند با Google Gemini
- 📅 زمان‌بندی خودکار انتشار
- 📊 مدیریت چندین دسته‌بندی
- ⚙️ تنظیمات پیشرفته
- 🎯 پشتیبانی از ۴ سبک محتوایی (آموزشی، مقاله، خبری، تبلیغاتی)
- 🔒 عضویت اجباری در کانال (اختیاری)
- 📈 آمار و گزارش‌گیری

## نصب و راه‌اندازی

### پیش‌نیازها
- Python 3.9+
- MySQL
- توکن ربات تلگرام
- API Key گوگل جمینای

### مراحل نصب

1. کلون کردن مخزن:
\`\`\`bash
git clone https://github.com/yourusername/eazy-python-ai.git
cd eazy-python-ai
\`\`\`

2. ایجاد محیط مجازی:
\`\`\`bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\\Scripts\\activate     # Windows
\`\`\`

3. نصب وابستگی‌ها:
\`\`\`bash
pip install -r requirements.txt
\`\`\`

4. تنظیم فایل .env:
\`\`\`bash
cp .env.example .env
# سپس مقادیر را ویرایش کنید
\`\`\`

5. ایجاد دیتابیس:
\`\`\`sql
CREATE DATABASE telegram_bot_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
\`\`\`

6. اجرای ربات:
\`\`\`bash
python run.py
\`\`\`

## ساختار پروژه

\`\`\`
eazy-python-ai/
├── bot/
│   ├── handlers/
│   ├── keyboards/
│   └── main.py
├── core/
│   ├── ai_service.py
│   ├── channel_manager.py
│   └── scheduler.py
├── database/
│   ├── models.py
│   └── operations.py
├── utils/
│   ├── validators.py
│   └── helpers.py
├── config/
│   └── settings.py
├── .env
├── requirements.txt
└── run.py
\`\`\`

## مجوز

MIT License - آزاد برای استفاده شخصی و تجاری

## توسعه‌دهنده

ساخته شده با ❤️ برای جامعه برنامه‌نویسان فارسی‌زبان" > README.md