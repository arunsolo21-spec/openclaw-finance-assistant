```markdown
<div align="center">

# 🐾 OpenClaw Finance Assistant
**A fully local, AI-powered market intelligence terminal.**

*Because your watchlist data shouldn't be someone else's training data.*

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![Ollama](https://img.shields.io/badge/AI-Ollama_Local-0a9f6e.svg)](https://ollama.ai)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Features](#-features) • [Prerequisites](#-prerequisites) • [Installation](#-installation) • [Usage](#-usage) • [Setup Guides](#-setup-guides)

</div>

---

> *"I built this to actually learn how markets and AI intersect, without my data leaving my laptop or me pretending to be a Wall Street wolf. It's a sandbox, an observer, and a really cool terminal project."*

## ✨ Features

- **📡 Live Market Data:** Pulls real-time prices, volume, and moving averages from multiple financial APIs.
- **🧠 100% Local LLM:** Uses Ollama to analyze sentiment and technical indicators. Zero data leaks. Zero cloud API costs.
- **💬 Smart Notifications:** Get Telegram and WhatsApp pings *only* when a signal crosses your confidence threshold (no spam).
- **💻 Dual Interface:** A fast CLI for terminal nerds + a clean Web Dashboard to visualize trends over time.
- **🔒 Privacy First:** Everything runs on SQLite and local models. Your watchlist is yours alone.

---

## 📦 Prerequisites

Before you clone this, make sure you have these things ready on your machine:

1. **Python 3.10 or higher** (I used some newer type hinting and match statements)
2. **Ollama** (The engine that runs our local brain)
   - [Download Ollama here](https://ollama.ai)
   - *Note: You'll need at least 8GB of RAM to run the models smoothly. 16GB is preferred.*
3. **API Keys (Free tiers work perfectly):**
   - [Alpha Vantage](https://www.alphavantage.co/support/#api-key) (For historical data & technicals)
   - [Finnhub](https://finnhub.io/register) (For real-time quotes and news sentiment)
4. **Telegram Account** (To create a bot for notifications - completely free)
5. **WhatsApp** (Optional - requires a Meta Business Account, but Telegram is usually enough)

---

## 🛠️ Installation

Let's get this running. Open your terminal and follow along:

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/openclaw-finance-assistant.git
cd openclaw-finance-assistant
```

### 2. Set Up a Virtual Environment
*Trust me, don't skip this step unless you enjoy fixing dependency conflicts later.*
```bash
python -m venv venv

# Activate it (Mac/Linux)
source venv/bin/activate

# Activate it (Windows)
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Pull the Local LLM
We need a model that's smart enough to understand finance, but small enough to not melt your laptop. I found `llama3.2` or `mistral` to be the sweet spot.

```bash
# Make sure Ollama is running in your background/apps first!
ollama pull llama3.2
```

### 5. Configure Your Environment
Copy the example env file and fill in your keys:
```bash
cp .env.example .env
```

Open that `.env` file in your favorite text editor. It should look something like this:
```env
# --- DATA APIS (Get these from the free tiers) ---
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
FINNHUB_API_KEY=your_finnhub_key_here

# --- LOCAL LLM ---
OLLAMA_MODEL=llama3.2
# Ollama usually runs on localhost:11434 by default
OLLAMA_HOST=http://localhost:11434

# --- NOTIFICATIONS ---
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
# WHATSAPP_TOKEN=your_whatsapp_token (Optional)
# WHATSAPP_PHONE_ID=your_phone_id (Optional)
```

### 6. Initialize the Local Database
We use SQLite to cache API calls so you don't get rate-limited.
```bash
python -m openclaw init-db
```

---

## 🚀 Usage

### The CLI (Terminal Mode)
This is where the magic happens fast. You can scan your watchlist and get instant analysis.

```bash
# Scan a few specific stocks
python -m openclaw scan --watchlist AAPL,TSLA,NVDA

# Scan a whole text file of tickers (one per line)
python -m openclaw scan --file my_watchlist.txt

# Run a deep analysis on one specific ticker (includes news sentiment)
python -m openclaw analyze --ticker MSFT
```

### The Web Dashboard
When you want to sit back, look at charts, and see the history of signals the AI has generated.

```bash
python -m openclaw dashboard
```
Then open your browser and go to `http://localhost:8080`. 
*(If you want it on a different port: `python -m openclaw dashboard --port 3000`)*

---

## 📚 Setup Guides (The Tricky Parts)

Setting up code is easy. Setting up bots and API keys can be annoying. Here’s exactly how to do it.

<details>
<summary><b>🔧 How to get a Telegram Bot Token & Chat ID</b></summary>

1. Open Telegram and search for **@BotFather** (it has a blue checkmark).
2. Send the message: `/newbot`
3. Give it a name (e.g., "OpenClaw Finance Bot").
4. Give it a username (e.g., `my_claw_bot`, must end in `bot`).
5. BotFather will give you a token that looks like `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`. Copy this into your `.env` as `TELEGRAM_BOT_TOKEN`.
6. To get your Chat ID:
   - Search for **@userinfobot** on Telegram.
   - Send it any message.
   - It will reply with your `Id` (a number, e.g., `987654321`). Copy this into your `.env` as `TELEGRAM_CHAT_ID`.
7. Go back to your new bot and send it a `/start` message so it knows you exist.

</details>

<details>
<summary><b>⚙️ How to change the AI's behavior (Prompts)</b></summary>

The AI's brain is controlled by prompt templates located in `openclaw/prompts/`. 

If you open `analysis_prompt.txt`, you'll see how I ask the model to think. You can edit this! 
- Want it to be more conservative? Change the threshold wording.
- Want it to focus only on volume spikes? Edit the instructions.
- Want it to explain things like you're 5 years old? Add that to the system prompt.

*Note: Because the model runs locally, you can experiment wildly without worrying about API costs burning a hole in your wallet.*

</details>

<details>
<summary><b>📉 How I set up the "No Spam" Notification Rules</b></summary>

Inside the `.env` file, there are hidden parameters you can tweak to stop your phone from buzzing every 5 seconds:

```env
# Only notify me if the AI confidence is above 75%
NOTIFICATION_CONFIDENCE_THRESHOLD=75

# Don't notify me about the same ticker again within 4 hours (cooldown)
NOTIFICATION_COOLDOWN_HOURS=4

# Ignore penny stocks with prices below this
MIN_PRICE_FILTER=5.00
```
Feel free to adjust these based on how much noise you can tolerate.

</details>

---

## 📂 Project Structure

So you know where everything is if you want to break things (or fix them):

```text
openclaw-finance-assistant/
│
├── .env.example              # Your config template
├── requirements.txt          # Python packages
├── README.md                 # You are here
│
├── openclaw/                 # Main python package
│   ├── __init__.py
│   ├── main.py               # Entry point for the CLI
│   ├── db.py                 # SQLite database logic & caching
│   ├── fetcher.py            # Grabs data from Alpha Vantage & Finnhub
│   ├── llm_engine.py         # Talks to Ollama and formats prompts
│   ├── notifier.py           # Handles Telegram & WhatsApp API calls
│   ├── dashboard.py          # The Flask web server
│   └── prompts/
│       └── analysis_prompt.txt # The brain instructions
│
├── static/                   # CSS/JS for the web dashboard
├── templates/                # HTML files for the dashboard
└── data/                     # Where your local SQLite DB lives (auto-created)
```

---

## 🤔 Why Build This?

I wanted to learn two things at once: how to build serious data pipelines, and how financial markets actually work. 

Most AI finance tools out there require you to upload your portfolio to some random server, or they charge you $50/month for a basic screener. I built this so I could watch stocks move, see how an AI interprets news and volume, and have it ping me on Telegram—all while keeping my data 100% offline.

**I am not a trader.** I don't use this with real money (yet). I use it to observe, learn, and build something genuinely useful with local AI. If you are in the same boat—curious about fintech and AI but want to keep your hands clean from cloud subscriptions—this is for you.

---

## ⚖️ Disclaimer

**This is an educational and observation tool.** It is not financial advice. The local LLM can (and will) hallucinate sometimes. Do not use this bot to make actual financial decisions unless you are prepared to lose that money. I am a developer learning a domain, not a hedge fund manager.

---

## 📄 License

This project is licensed under the MIT License - feel free to fork it, break it, fix it, and build your own version.

```