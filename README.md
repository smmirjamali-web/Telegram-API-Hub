# 🌉 Bale & Telegram Channel Sync API

> A robust, asynchronous **Django REST API** service designed to fetch, aggregate, and sync real-time posts and media from **Telegram** and **Bale** channels into a unified feed.

---

## 🌟 Key Features

* **⚡ Real-Time Webhook Ingestion:** Instant post updates from Bale channels via Webhook support.
* **🔄 Automated Scheduled Sync:** Background polling backup powered by **Celery** & **Celery Beat** to ensure zero data loss.
* **🖼️ Full Media Extraction:** Automatically extracts direct download links for **Photos, Videos, Stickers, Voice Notes, Audio, and Documents**.
* **🛡️ Duplicate Prevention & Fail-Safe:** Atomic database operations with idempotency checks and automated task retries.
* **📡 Clean RESTful API:** Standardized JSON endpoints serving sorted, aggregated channel feeds.

---

## 🛠️ Tech Stack

* **Backend Framework:** Python 3.12+ / Django 5.x / Django REST Framework (DRF)
* **Async & Telegram Client:** Telethon (Telegram API), `httpx` (Async HTTP Client)
* **Task Queue & Scheduler:** Celery, Celery Beat, Redis
* **WSGI Application Server:** Gunicorn
* **Configuration:** `python-decouple` (`.env` support)

---

## 📁 Project Structure

```text
.
├── config/             # Django project settings & Celery configuration
├── posts/              # Core app handling media fetching, APIs, and models
│   ├── bale_service.py # Bale API Integration (Async & Media extraction)
│   ├── services.py     # Telegram Telethon client logic
│   ├── tasks.py        # Celery background tasks
│   ├── views.py        # API Endpoints & Webhook receiver
│   └── urls.py         # URL Routing
├── .env.example        # Environment variable template
├── manage.py
└── requirements.txt


🚀 Getting Started
1. Prerequisites
Python 3.10+

Redis Server (running locally or via Docker)

Telegram API credentials (Obtained from my.telegram.org)

Bale Bot Token (Obtained from @BotFather in Bale app)

2. Installation
Clone the repository:

Bash
git clone [https://github.com/YOUR_USERNAME/bale-telegram-bridge.git](https://github.com/YOUR_USERNAME/bale-telegram-bridge.git)
cd bale-telegram-bridge
Create and activate a virtual environment:

Bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
Install dependencies:

Bash
pip install -r requirements.txt
3. Environment Setup
Create a .env file in the root directory and populate it based on your credentials:

Code snippet
SECRET_KEY=your_django_secret_key
DEBUG=True
ALLOWED_HOSTS=*

# --- Bale Config ---
BALE_BOT_TOKEN=your_bale_bot_token

# --- Telegram Config ---
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=your_telegram_api_hash
TELEGRAM_CHANNEL_USERNAME=@your_telegram_channel

# --- Proxy Setup (Optional for Telethon) ---
USE_PROXY=False
PROXY_HOST=127.0.0.1
PROXY_PORT=10808

# --- Celery & Redis ---
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
4. Database Setup
Run Django migrations:

Bash
python manage.py migrate
💻 Running the Application
1. Start Django Local Server
Bash
python manage.py runserver
2. Start Celery Worker
Bash
celery -A config worker -l info
3. Start Celery Beat (Scheduler)
Bash
celery -A config beat -l info
🔌 Webhook Setup (Bale)
To receive instant real-time updates from your Bale channel:

Expose your server to the internet or deploy it to a platform like Render.

Register your Webhook URL with the Bale API:

Bash
curl -X POST "[https://tapi.bale.ai/bot](https://tapi.bale.ai/bot)<YOUR_BALE_BOT_TOKEN>/setWebhook" \
     -H "Content-Type: application/json" \
     -d '{"url": "[https://your-domain.com/api/bale/webhook/](https://your-domain.com/api/bale/webhook/)"}'
📖 API Endpoints
GET /api/posts/
Returns a paginated list of aggregated posts from both Telegram and Bale, sorted chronologically.

Response Example:

JSON
{
  "count": 12,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "message_id": 104,
      "text": "🚀 Exciting new feature released! Check it out.",
      "media_url": "[https://tapi.bale.ai/file/bot.../image.jpg](https://tapi.bale.ai/file/bot.../image.jpg)",
      "date_published": "2026-08-10T14:30:00Z"
    }
  ]
}
POST /api/bale/webhook/
Endpoint used by Bale servers to push real-time updates.

📄 License
This project is licensed under the MIT License - see the LICENSE file for details.