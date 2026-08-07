# 🤖 Eazy Python AI - Smart Content Bot for Telegram

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-blue.svg)](https://core.telegram.org/bots)
[![Google Gemini](https://img.shields.io/badge/Google-Gemini-orange.svg)](https://ai.google.dev/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

An intelligent Telegram bot that leverages **Google Gemini AI** to automatically generate and publish high-quality, professional content to your Telegram channel. Perfect for content creators, businesses, and anyone looking to automate their content marketing.

---

## ✨ Features

- 🤖 **AI-Powered Content Generation** - Uses Google Gemini AI to create unique, engaging content
- 📅 **Automated Scheduling** - Set custom intervals for automatic content publishing
- 🎯 **Multi-Niche Support** - Works for ANY topic - programming, fashion, cooking, medicine, marketing, and more!
- 📚 **4 Content Styles**:
  - 📘 **Educational** - Step-by-step tutorials and guides
  - 📰 **Articles** - In-depth analysis and insights
  - 📢 **News** - Latest updates and reports
  - 💎 **Promotional** - Compelling marketing copy
- 🔧 **Full Customization** - Control post frequency, timing, and content categories
- 📊 **Analytics Dashboard** - Track your publishing history and performance
- 🔒 **Optional Channel Membership** - Require users to join your channel
- 🌍 **Multilingual Support** - Content generation in Persian/Farsi

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- MySQL Server
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- Google Gemini API Key (from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/eazy-python-ai-bot.git
cd eazy-python-ai-bot

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create database
mysql -u root -p -e "CREATE DATABASE telegram_bot_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 5. Configure environment
cp .env.example .env
# Edit .env with your credentials

# 6. Run the bot
python run.py
```

---

## 🔧 Configuration

Create a `.env` file in the root directory:

```env
# Telegram
BOT_TOKEN=your_bot_token_here
REQUIRED_CHANNEL=@your_channel  # Optional - leave empty to disable

# Database
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=telegram_bot_db

# AI Service
GEMINI_API_KEY=your_gemini_api_key
AI_SERVICE=gemini

# Application
TIMEZONE=Asia/Tehran
LOG_LEVEL=INFO
```

---

## 📱 How to Use

### 1. Start the Bot
Send `/start` to the bot on Telegram.

### 2. Set Up Your Content
- **Topic**: Enter your niche (e.g., "Python Programming", "Fashion Design", "Healthy Recipes")
- **Content Style**: Choose from:
  - 📘 Educational - Step-by-step tutorials
  - 📰 Article - In-depth analysis
  - 📢 News - Latest updates
  - 💎 Promotional - Marketing content

### 3. Configure Channel
- Enter your channel ID (e.g., `@my_channel` or `-1001234567890`)
- Make sure the bot is an admin in your channel

### 4. Start Publishing
- Set posts per day (1-50)
- Set interval between posts (5-1440 minutes)
- Click "Start Publishing" and watch your channel grow! 🚀

---

## 🏗️ Project Structure

```
eazy-python-ai-bot/
├── bot/
│   ├── handlers/
│   │   ├── start.py      # Registration & onboarding
│   │   ├── settings.py   # User settings management
│   │   └── content.py    # Content management
│   ├── keyboards/
│   │   └── inline.py     # Inline keyboards
│   └── main.py           # Bot entry point
├── core/
│   ├── ai_service.py     # Google Gemini integration
│   ├── channel_manager.py # Channel operations
│   └── scheduler.py      # Scheduling engine
├── database/
│   ├── models.py         # Database models
│   └── operations.py     # CRUD operations
├── utils/
│   ├── validators.py     # Input validation
│   └── helpers.py        # Helper functions
├── config/
│   └── settings.py       # Configuration management
├── .env                  # Environment variables
├── requirements.txt      # Dependencies
├── run.py               # Application entry point
└── README.md            # Documentation
```

---

## 📊 Database Schema

The bot uses MySQL with the following tables:

| Table | Description |
|-------|-------------|
| `users` | User information and activity tracking |
| `user_settings` | Content preferences and channel settings |
| `content_categories` | User-defined content categories |
| `publication_history` | Publishing history and analytics |
| `conversation_states` | Multi-step conversation management |

---

## 🎯 Use Cases

- **Content Creators** - Automate daily content creation
- **Businesses** - Maintain an active brand presence
- **Educators** - Share knowledge automatically
- **Marketers** - Run promotional campaigns
- **Bloggers** - Keep your audience engaged
- **Startups** - Build brand awareness

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.9+** | Core programming language |
| **aiogram** | Telegram Bot API wrapper |
| **Google Gemini AI** | Content generation engine |
| **MySQL** | Database management |
| **SQLAlchemy** | ORM and database operations |
| **APScheduler** | Task scheduling |
| **python-dotenv** | Environment variable management |
| **Requests** | HTTP client for API calls |

---

## 🔒 Security Features

- Environment variables for sensitive data
- Input validation and sanitization
- SQL injection prevention (SQLAlchemy ORM)
- Rate limiting for API calls
- Secure database connections

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. 🍴 Fork the repository
2. 🌿 Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. 💾 Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. 📤 Push to the branch (`git push origin feature/AmazingFeature`)
5. 🔄 Open a Pull Request

### Development Guidelines

- Write clear, documented code
- Follow PEP 8 style guidelines
- Add tests for new features
- Update documentation accordingly

---

## 📝 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 Eazy Python AI

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

## 💬 Support & Community

- 🐛 [Issues](https://github.com/yourusername/eazy-python-ai-bot/issues)
- 📚 [Documentation](https://github.com/yourusername/eazy-python-ai-bot/wiki)
- 💬 [Discussions](https://github.com/yourusername/eazy-python-ai-bot/discussions)

---

## ⭐ Show Your Support

If you find this project useful, please:

- ⭐ Star the repository
- 🍴 Fork the repository
- 📣 Share with your network
- 🤝 Contribute to the project

---

## 📧 Contact

- **Author**: Mohammad Salkhorde
- **Email**: m.salkhorde444@gmail.com
- **Telegram**: [@md80b](https://t.me/md80b)
- **GitHub**: [@MohammadSalkhorde](https://github.com/MohammadSalkhorde)

---

## 🙏 Acknowledgments

- [Google Gemini AI](https://ai.google.dev/) - For the amazing AI capabilities
- [Telegram Bot API](https://core.telegram.org/bots) - For the bot platform
- [python-telegram-bot](https://python-telegram-bot.org/) - For the excellent library
- All contributors and supporters

---

**Made with ❤️ for the content creator community**

---

### 📊 Project Status

![Status](https://img.shields.io/badge/Status-Active-brightgreen)
![Version](https://img.shields.io/badge/Version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Telegram](https://img.shields.io/badge/Telegram-Bot-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![PRs](https://img.shields.io/badge/PRs-Welcome-brightgreen)

---

### 🔮 Roadmap

- [ ] Support for multiple channels
- [ ] Image generation integration
- [ ] Advanced analytics dashboard
- [ ] Multi-language support (English, Arabic, etc.)
- [ ] WordPress and social media integration
- [ ] Web-based control panel

---

**⭐ Don't forget to star the repository if you like it!**