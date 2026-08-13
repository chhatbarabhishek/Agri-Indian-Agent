# AI-Powered Cotton & Groundnut Market Linkage Platform

> **"AI predicts. AI analyzes. AI connects. AI assists. Humans decide."**

An intelligent AgriTech platform that connects Gujarat farmers directly with buyers,
provides AI-powered market intelligence, and uses **IBM Granite LLM** + **Agentic AI** to help farmers
make smarter selling decisions.

[![Demo Mode](https://img.shields.io/badge/mode-DEMO-amber)](./docs/deployment.md)
[![IBM Granite](https://img.shields.io/badge/LLM-IBM%20Granite-blue)](https://www.ibm.com/products/watsonx-ai)
[![FastAPI](https://img.shields.io/badge/backend-FastAPI-green)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/frontend-React%2018-blue)](https://react.dev)

---

## 🌾 Problem Statement

Gujarat farmers producing cotton and groundnut face:
- Price exploitation by middlemen
- No real-time mandi price visibility
- Limited bargaining power
- No direct buyer access
- Difficulty deciding when to sell vs. store
- No reliable crop quality assessment
- No personalized income analytics

---

## 🎯 Core Objective

```
Farmers → Market Intelligence → Price Analysis → Buyer Connection →
Crop Quality → AI Recommendation → Sell / Store → Track Income
```

---

## ✨ Key Features

| Feature | Technology |
|---------|-----------|
| Real-time Mandi Prices | Demo/Live MarketDataProvider |
| AI Price Forecasting | Moving Average + Exp. Smoothing |
| Direct Buyer Matching | Weighted scoring AI agent |
| Storage Timing Advisor | Rule-based + IBM Granite |
| Crop Quality Grading | Image upload + stub CV pipeline |
| Income Analytics | Transaction tracking + AI insights |
| AI Chatbot | IBM Granite LLM (EN + Gujarati) |
| Admin Dashboard | Platform-wide KPIs |

---

## 🏗️ Architecture

```
FARMER / BUYER
      │
      ▼
React Web App (Vite + Tailwind)
      │
      ▼
FastAPI Backend (Python 3.11)
      │
      ▼
AI ORCHESTRATOR AGENT
      │
┌─────┼──────┬───────────┬──────────┐
▼     ▼      ▼           ▼          ▼
Mandi  Buyer Storage  Quality  Income
Agent  Agent  Agent    Agent   Agent
      │
      ▼
IBM Granite LLM (watsonx.ai)
      │
      ▼
Explainable Recommendation → Farmer Decision
```

---

## 🤖 Agentic AI Architecture

### Agent 1 — Mandi Price Intelligence
- Tools: `get_current_price()`, `get_historical_prices()`, `compare_mandis()`, `forecast_price()`
- Uses Moving Average + Exponential Smoothing for forecasting

### Agent 2 — Buyer Matching
- Tools: `search_buyers()`, `calculate_match_score()`, `rank_buyers()`
- Weighted scoring: crop (30%), price (25%), quantity (20%), distance (10%), rating (10%), verified (5%)

### Agent 3 — Storage & Selling Advisor
- Tools: `get_market_trend()`, `calculate_storage_cost()`, `estimate_future_price()`
- Recommends: **SELL / WAIT / STORE** with confidence and explanation

### Agent 4 — Crop Quality Grading
- Tools: `validate_image()`, `classify_quality()`, `generate_observations()`
- Stub CV pipeline ready for trained cotton/groundnut model replacement

### Agent 5 — Income Analytics
- Tools: `get_transactions()`, `calculate_revenue()`, `generate_income_summary()`
- AI-generated income insights via IBM Granite

### Orchestrator (Supervisor)
- Classifies user intent (Granite LLM or rule-based fallback)
- Routes to appropriate agent(s)
- Merges results into explainable responses

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS, Recharts |
| Backend | Python 3.11, FastAPI, SQLAlchemy 2 |
| Database | PostgreSQL 15 |
| Cache / Queue | Redis + Celery |
| LLM | IBM Granite (watsonx.ai) |
| Auth | JWT + bcrypt |
| Storage | IBM Cloud Object Storage / Local |
| Deployment | Docker + IBM Cloud Code Engine |
| i18n | English + Gujarati |

---

## 📁 Project Structure

```
ai-cotton-groundnut-platform/
├── frontend/          # React + Vite SPA
├── backend/           # FastAPI + SQLAlchemy
│   └── app/
│       ├── agents/    # 5 AI agents + orchestrator
│       ├── api/v1/    # REST API routers
│       ├── models/    # SQLAlchemy ORM models
│       ├── schemas/   # Pydantic schemas
│       ├── services/  # Business services
│       │   ├── llm/            # IBM Granite client
│       │   ├── market_data/    # Price providers
│       │   └── forecasting/    # Baseline models
│       └── config/    # Settings from env vars
├── scripts/           # seed_database.py
├── docker/            # Nginx config
├── docs/              # Architecture, API docs
├── .env.example       # All env variable keys
└── docker-compose.yml
```

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- OR: Python 3.11+, Node.js 20+, PostgreSQL 15, Redis

### 1. Clone and configure

```bash
git clone <repo-url>
cd ai-cotton-groundnut-platform
cp .env.example .env
# Edit .env — at minimum set SECRET_KEY
```

### 2. Start with Docker Compose

```bash
docker-compose up --build
```

### 3. Seed demo data

```bash
docker-compose exec backend python ../../scripts/seed_database.py
```

### 4. Access

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/api/docs |

---

## 🔐 Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Farmer | demo.farmer@agriplatform.in | Demo@1234 |
| Buyer | demo.buyer@agriplatform.in | Demo@1234 |
| Admin | admin@agriplatform.in | Admin@1234 |

---

## 🔧 Environment Variables

See [`.env.example`](./.env.example) for all variables.

Key variables:

```env
SECRET_KEY=your-32-char-secret
DATABASE_URL=postgresql+asyncpg://...
IBM_WATSONX_APIKEY=your-ibm-key
IBM_WATSONX_PROJECT_ID=your-project-id
MARKET_DATA_PROVIDER=demo   # demo | live | csv
DEMO_MODE=true
```

---

## 🌐 IBM Granite Integration

The platform uses IBM Granite via watsonx.ai for:
- Natural language intent classification
- Sell/Wait/Store reasoning
- Income insights generation
- Gujarati + English chatbot

**If Granite credentials are not set**, the system gracefully falls back to
rule-based responses so the application works fully in Demo Mode.

See [`backend/app/services/llm/granite_client.py`](./backend/app/services/llm/granite_client.py).

---

## ☁️ IBM Cloud Deployment

See [`docs/deployment.md`](./docs/deployment.md) for full instructions.

Architecture:
```
IBM Cloud Code Engine
  ├── backend-service (FastAPI)
  ├── frontend-service (React/Nginx)
IBM Databases for PostgreSQL
IBM Cloud Object Storage
watsonx.ai (Granite LLM)
IBM Secrets Manager
```

---

## ⚠️ AI Safety & Limitations

- **Predictions are not guarantees.** All forecasts include confidence %, reasoning, and risks.
- **Demo data is clearly labelled.** No simulated price is presented as live government data.
- **Quality grading is not certified.** UI permanently shows disclaimer.
- **LLM outputs are validated.** Pydantic schemas validate all Granite responses.
- **No hallucinated buyers or prices.** LLM cannot create database records.
- **Human final decision.** Every recommendation ends with: *"Final decision remains with the farmer."*

---

## 📊 Demo Scenario

1. Login as demo farmer
2. Dashboard shows today's Cotton & Groundnut prices
3. Ask AI: *"Should I sell my 50 quintals of cotton today?"*
4. Orchestrator → MandiAgent + StorageAdvisorAgent → combined recommendation
5. Open Find Buyers → AI matches 3 top buyers
6. Upload crop photo → Quality Grade A (82% confidence)
7. Accept buyer offer → Transaction recorded
8. Income Analytics updates automatically

---

## 📄 Documentation

- [`docs/architecture.md`](./docs/architecture.md) — System architecture
- [`docs/agent-design.md`](./docs/agent-design.md) — Agent detailed design
- [`docs/database-design.md`](./docs/database-design.md) — ER schema
- [`docs/api-documentation.md`](./docs/api-documentation.md) — API endpoints
- [`docs/ai-models.md`](./docs/ai-models.md) — Forecasting models
- [`docs/deployment.md`](./docs/deployment.md) — IBM Cloud deployment
- [`docs/security.md`](./docs/security.md) — Security implementation

---

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# API health check
curl http://localhost:8000/health
```

---

## 🔮 Future Scope

- Trained CV model for cotton/groundnut quality grading
- Prophet/XGBoost price forecasting models
- Live agmarknet.gov.in API integration
- SMS/WhatsApp notifications
- Hindi language support
- Weather-integrated price forecasting
- Cooperative/FPO group features
- Government scheme eligibility checker

---

## 📜 License

MIT License — see [LICENSE](./LICENSE)

---

*Built with IBM Bob · IBM Granite · FastAPI · React · PostgreSQL*
*Designed for Gujarat cotton and groundnut farmers*
