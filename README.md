<div align="center">

<img src="./banner.svg" alt="AI Content Bot" width="100%">

![Python](https://img.shields.io/badge/Python-1e293b?style=for-the-badge) ![python-telegram-bot](https://img.shields.io/badge/python--telegram--bot-1e293b?style=for-the-badge) ![Gemini API](https://img.shields.io/badge/Gemini%20API-1e293b?style=for-the-badge) ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-1e293b?style=for-the-badge) ![MySQL](https://img.shields.io/badge/MySQL-1e293b?style=for-the-badge) ![APScheduler](https://img.shields.io/badge/APScheduler-1e293b?style=for-the-badge)

</div>

## Overview

Generates channel content with Google Gemini and publishes it on the schedule each user chooses.

## Features

- Four content styles: educational, article, news and promotional
- Works for any niche, with custom categories
- Configurable posting frequency and times
- Publication history
- Optional required channel membership

## Quick start

```bash
git clone https://github.com/MohammadSalkhorde/ai-content-bot.git
cd ai-content-bot
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

## Configuration

Create a `.env` file:

| Variable | Purpose |
| --- | --- |
| `BOT_TOKEN` | Telegram bot token |
| `GEMINI_API_KEY` | Google Gemini API key |
| `DB_HOST` | MySQL host |
| `DB_USER` | MySQL user |
| `DB_PASSWORD` | MySQL password |
| `DB_NAME` | Database name |
| `REQUIRED_CHANNEL` | Optional channel users must join |
| `TIMEZONE` | Defaults to Asia/Tehran |

## License

Released under the [MIT License](./LICENSE).

---

<div align="center">

Built by [**Mohammad Salkhorde**](https://github.com/MohammadSalkhorde), Python Backend Developer

[LinkedIn](https://www.linkedin.com/in/mohammad-salkhorde/) | [Email](mailto:m.salkhorde444@gmail.com)

</div>
