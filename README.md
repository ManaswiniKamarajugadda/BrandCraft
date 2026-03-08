# ⬡ BrandCraft — Generative AI Powered Branding Automation System

> Build your strategic brand identity in minutes using LLaMA 3.1 and HuggingFace Transformers.

![BrandCraft Banner](https://img.shields.io/badge/Powered%20by-LLaMA%203.1%20%2B%20RoBERTa-f0a500?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge)

---

## 🚀 What is BrandCraft?

BrandCraft is a full-stack AI platform that automates high-level branding strategy for startups and creators. In a single web dashboard you can:

- **Generate brand names** — 10 creative names with taglines and brand descriptions.
- **Strategic Brand Identity** — Define your mission/vision, personality traits (minimalist, bold, etc.), and tone guidelines.
- **Visual Identity Guide** — AI-suggested color palettes (with hex codes) and typography pairings (Headers & Body).
- **Automate marketing content** — Generate brand stories, slogans, Instagram captions, product descriptions, and ad copy.
- **Analyze customer sentiment** — Positive/Negative/Neutral scoring using RoBERTa NLP models.
- **Chat with an AI branding consultant** — Expert advice from Alex, your senior branding assistant.

---

## 🗂 Project Structure

```
brandcraft/
├── backend/
│   ├── main.py                    # FastAPI application entry point
│   ├── routes/
│   │   ├── brand_name.py          # POST /generate-brand-name
│   │   ├── brand_kit.py           # POST /generate-brand-kit (Strategic Identity)
│   │   ├── content_generator.py   # POST /generate-content
│   │   ├── sentiment_analysis.py  # POST /analyze-sentiment
│   │   └── branding_assistant.py  # POST /branding-assistant
│   ├── services/
│   │   ├── groq_service.py        # Groq LLM (LLaMA 3.1) wrapper
│   │   └── huggingface_service.py # HuggingFace sentiment pipeline
│   └── utils/
│       └── __init__.py            # Shared utility functions
├── frontend/
│   ├── index.html                 # Main dashboard UI
│   ├── style.css                  # Dark editorial design system
│   └── script.js                  # Fetch API calls + UI logic
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Prerequisites

- **Python 3.10+**
- **pip** (Python package manager)
- **Groq API Key** (free) — [console.groq.com](https://console.groq.com)

---

## 📦 Installation

### 1. Clone / download the project

```bash
git clone <your-repo-url>
cd brandcraft
```

### 2. Create a Python virtual environment

```bash
python -m venv venv

# Activate on Windows:
venv\Scripts\activate

# Activate on macOS / Linux:
source venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your Groq API key
```

---

## 🏃 Running the Application

### Start the FastAPI backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Open the frontend

Simply open `frontend/index.html` in your web browser, or serve it with Python:

```bash
cd frontend
python -m http.server 3000
# Then open: http://localhost:3000
```

---

## 🎮 Features

### 01 — Brand Identity
Generate 10 unique names and descriptions for your business idea.

### 02 — Strategic Brand Kit
Define your brand's soul. Get a tailored mission statement, personality traits, and specific "Do's and Don'ts" for your brand voice.

### 03 — Visual Guide
Get a professional color palette with specific hex codes and use-case suggestions, plus font pairings to guide your design choices.

### 04 — Content Automation
Get a full marketing content suite perfectly synced with your brand idea and tone.

### 05 — Sentiment Analysis
Instant NLP analysis of customer feedback to understand public perception.

### 06 — AI Branding Assistant
Chat with Alex, your 24/7 senior brand strategist, for deep dives into your marketing challenges.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET  | `/` | Health check |
| POST | `/generate-brand-name` | Generate brand names, taglines, description |
| POST | `/generate-brand-kit` | Generate strategic & visual identity kit |
| POST | `/generate-content` | Generate marketing content suite |
| POST | `/analyze-sentiment` | Analyze text sentiment |
| POST | `/branding-assistant` | Chat with AI branding consultant |

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Backend | Python 3.10+, FastAPI, Uvicorn |
| LLM | Groq API (LLaMA 3.1 8B Instant) |
| NLP | HuggingFace Transformers (RoBERTa sentiment) |
| Schema | Pydantic v2 |

---

## 📝 License

This project is for educational and demo purposes. Built with ❤️ using open-source AI.