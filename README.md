# 🧠 AdaptIQ — AI-Driven Adaptive Diagnostic Engine

> A production-grade adaptive testing system that dynamically calibrates question difficulty to a student's real-time ability using **Item Response Theory (IRT)**.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat&logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?style=flat&logo=mongodb&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat)

---

## 📌 Overview

AdaptIQ is a **1-Dimension Adaptive Testing Prototype** built as part of an internship assignment. It determines a student's GRE proficiency level by dynamically selecting questions based on their previous answers using the **Rasch (1PL) IRT model**.

After 10 questions, an LLM generates a **personalised 3-step study plan** based on the student's performance.

---

## ✨ Features

- 🎯 **Adaptive Algorithm** — Questions get harder or easier based on your answers in real time
- 📊 **IRT Ability Scoring** — Mathematically sound theta (θ) estimation using Newton–Raphson MLE
- 🗄️ **MongoDB Backend** — 25 GRE-style questions across 5 topics with difficulty metadata
- 🤖 **AI Study Plan** — LLM-generated personalised study plan after test completion
- 🖥️ **Frontend UI** — Clean dark-themed interface, no framework needed
- ⚡ **FastAPI** — Fast async REST API with Swagger docs

---

## 🗂️ Project Structure

```
adaptive-diagnostic-engine/
├── app/
│   ├── main.py                    # FastAPI app + CORS
│   ├── core/
│   │   ├── config.py              # Environment settings
│   │   └── database.py            # MongoDB async connection
│   ├── models/
│   │   └── schemas.py             # Pydantic models
│   ├── routes/
│   │   └── api.py                 # All API endpoints
│   └── services/
│       ├── adaptive_algorithm.py  # IRT Rasch model logic
│       ├── ai_insights.py         # LLM study plan generation
│       ├── question_service.py    # Question DB operations
│       └── session_service.py     # Session DB operations
├── scripts/
│   └── seed_questions.py          # Seeds 25 GRE questions
├── frontend.html                  # Frontend UI
├── .env.example                   # Environment variable template
├── requirements.txt
└── README.md
```

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.11+
- MongoDB Atlas account (free) — [mongodb.com/atlas](https://www.mongodb.com/atlas)
- LLM API key (Groq recommended) — [console.groq.com](https://console.groq.com)

### 1. Clone the repository
```bash
git clone https://github.com/your-username/adaptive-diagnostic-engine.git
cd adaptive-diagnostic-engine
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```env
MONGODB_URI=mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net/
DATABASE_NAME=adaptive_diagnostic
GROQ_API_KEY=your_groq_api_key_here
```

> ⚠️ If your MongoDB password contains special characters like `@`, replace with URL-encoded equivalents (e.g. `@` → `%40`)

### 5. Seed the database
```bash
# Windows
$env:PYTHONPATH = "."
python scripts/seed_questions.py

# Mac/Linux
PYTHONPATH=. python scripts/seed_questions.py
```

Expected output:
```
✅  Seeded 25 questions into 'adaptive_diagnostic.questions'
✅  Created indexes on 'user_sessions'
```

---

## ▶️ Running the App

You need **two terminals** open simultaneously:

**Terminal 1 — FastAPI backend:**
```bash
# Windows
$env:PYTHONPATH = "."
uvicorn app.main:app --reload

# Mac/Linux
PYTHONPATH=. uvicorn app.main:app --reload
```

**Terminal 2 — Frontend server:**
```bash
python -m http.server 3000
```

Then open your browser at:
```
http://localhost:3000/frontend.html
```

Swagger API docs available at:
```
http://127.0.0.1:8000/docs
```

---

## 📡 API Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/session/start` | Create a new test session |
| `GET` | `/session/{id}/next` | Get next adaptive question |
| `POST` | `/session/{id}/submit` | Submit an answer |
| `GET` | `/session/{id}/result` | Get results + AI study plan |

### Example Flow

```bash
# 1. Start session
GET /session/start
→ { "session_id": "abc-123" }

# 2. Get question
GET /session/abc-123/next
→ { "question": { ... }, "ability_score": 0.0 }

# 3. Submit answer
POST /session/abc-123/submit
{ "session_id": "abc-123", "question_id": "alg_001", "answer": "B" }
→ { "is_correct": true, "ability_score": 0.876 }

# 4. Repeat steps 2-3 for 10 questions

# 5. Get results
GET /session/abc-123/result
→ { "ability_score": 1.23, "study_plan": "..." }
```

---

## 🧮 Adaptive Algorithm

The system uses the **1-Parameter Logistic (1PL) Rasch IRT model**.

### Probability of Correct Response
```
P(correct | θ, b) = 1 / (1 + exp(-(θ - b)))
```
- **θ (theta)** — student ability (logit scale, range [-3, 3])
- **b** — item difficulty (mapped from [0.1, 1.0] → [-2.5, 2.5])

### Ability Update (Newton–Raphson MLE)
After each response, theta updates via:
```
θ_new = θ_old + (r - P) / (P × (1 - P))
```
Where `r = 1` if correct, `r = 0` if incorrect.

### Why IRT over simple up/down?
Simple "correct → harder" ignores the magnitude of information gained. IRT's update naturally slows as theta converges — early responses shift ability significantly while later ones fine-tune it, producing a statistically valid estimate.

### Question Selection
```
target_difficulty = 0.1 + (θ + 3) / 6 × 0.9  ±0.15 window
```
A ±0.15 difficulty window around the target ensures variety while keeping questions informative.

---

## 🤖 AI Log — How AI Tools Were Used

### Development Speed
- **Claude / Cursor** — Generated FastAPI skeleton, Pydantic schemas, and Motor async patterns, saving ~2 hours of boilerplate
- **ChatGPT** — Generated first drafts of all 25 GRE-style questions across 5 topics, each manually reviewed for correctness

### IRT Algorithm
- Used Claude to validate the Newton–Raphson MLE update formula and the logit-scale mapping between difficulty scores and theta

### Study Plan Prompting
- Iterated on the LLM prompt 4–5 times to produce structured, actionable output. Key insight: providing per-topic accuracy % and max difficulty reached gave much better results than raw response data

### Challenges AI Could Not Solve
1. **Fallback logic** — When no questions exist in the target difficulty window, deciding the UX trade-off required human judgment
2. **MongoDB index design** — Choosing compound indexes for the adaptive query pattern required understanding specific access patterns
3. **Theta clamping range** — Choosing [-3, 3] required validating against psychometrics literature; AI initially suggested [-5, 5] which caused instability

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11 + FastAPI |
| Database | MongoDB Atlas (Motor async driver) |
| AI | Groq API (LLaMA 3.3 70B) |
| Validation | Pydantic v2 |
| Server | Uvicorn |
| Frontend | Vanilla HTML / CSS / JS |

---

## 📄 License

MIT License — feel free to use and modify.
