# 📈 Share Market AI Analysis Platform

An intelligent share market analysis platform powered by **CrewAI multi-agent AI**, **Quarkus** (Java backend), **Python FastAPI** (agent microservice), and **Angular** (frontend). The AI agents browse the internet in real-time and provide deep BUY/SELL analysis for any stock.

---

## ⚡ Quick Start

```bash
cd share-market
docker compose up -d
| **Front-end Build** |
docker compose up --build -d frontend
| **Back-end Build** |
docker compose up --build -d backend
| **Agent-service Build** |
docker compose up --build -d agent-service
| **Misc** |
cd C:\my-project\share-market; docker compose build agent-service frontend; docker compose up -d agent-service frontend; Start-Sleep -Seconds 5; docker logs share-market-agent --tail 4; docker logs share-market-frontend --tail 3
```

| Service | URL |
|---|---|
| **Frontend** | http://localhost:5173 |
| **Backend API** | http://localhost:8081 |
| **Agent Service docs** | http://localhost:8001/docs |

> **First time?** See the full [Getting Started](#-getting-started) section below to set up your `.env` file with API keys before running.

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "🖥️ Frontend Layer"
        UI["Angular + TypeScript\n──────────────────\n• Ticker input (5+ stocks)\n• BUY / SELL toggle\n• Live polling dashboard\n• Per-agent report cards"]
    end

    subgraph "☕ Backend Layer (Quarkus)"
        API["Quarkus REST API\n──────────────────\n• POST /api/v1/analysis\n• GET  /api/v1/sessions/{id}/status\n• GET  /api/v1/sessions/{id}/reports\n• POST /internal/sessions/{id}/result\n• Flyway migrations\n• Panache ORM (JPA)"]
    end

    subgraph "🤖 Agent Layer (Python + CrewAI)"
        AS["FastAPI Agent Service\n──────────────────\nPORT :8000"]
        subgraph "CrewAI Multi-Agent Crew"
            A1["🔍 Market Research Agent\nLatest news & sentiment\nper ticker via Serper"]
            A2["📊 Technical Analysis Agent\nPrice trends, RSI,\nMACD, moving averages"]
            A3["📋 Fundamental Analysis Agent\nP/E ratio, EPS, revenue\ngrowth, balance sheet"]
            A4["🧠 Decision Maker Agent\nAggregates all findings\nFinal BUY/SELL/HOLD + score"]
        end
    end

    subgraph "🌐 External APIs"
        OAI["OpenAI GPT-4o\nLLM backbone for\nall agents"]
        SERP["Serper API\nReal-time Google\nSearch results"]
    end

    subgraph "🗄️ Data Layer"
        PG[("PostgreSQL 16\nshare_market_db")]
        FW["Flyway Migrations\nV1 → V2 → V3 → V4\nVersioned schema"]
    end

    UI -->|"POST {tickers, action}"| API
    UI -->|"GET status (polling every 3s)"| API
    API -->|"Async fire-and-forget"| AS
    API -->|"Panache / JPA"| PG
    FW -->|"Apply on startup"| PG
    AS --> A1
    AS --> A2
    AS --> A3
    A1 --> A4
    A2 --> A4
    A3 --> A4
    A1 -->|"Web search"| SERP
    A2 -->|"Web search"| SERP
    A3 -->|"Web search"| SERP
    A1 -->|"LLM inference"| OAI
    A2 -->|"LLM inference"| OAI
    A3 -->|"LLM inference"| OAI
    A4 -->|"LLM inference"| OAI
    AS -->|"POST callback result"| API
```

---

## 📋 Request Flow

```
User fills form (5+ tickers + BUY/SELL)
        │
        ▼
[React UI] ──POST /api/v1/analysis──► [Quarkus Backend]
                                              │
                                    Save session (PENDING)
                                    Return { session_id }
                                              │
                                    @Async ── POST /analyze ──► [FastAPI Agent Service]
                                                                         │
                                                              CrewAI Crew.kickoff()
                                                                         │
                                                            ┌────────────┼────────────┐
                                                            ▼            ▼            ▼
                                                       Research     Technical   Fundamental
                                                        Agent        Agent        Agent
                                                            │            │            │
                                                            └────────────┼────────────┘
                                                                         ▼
                                                                  Decision Maker
                                                                  (BUY/SELL/HOLD
                                                                  + confidence %)
                                                                         │
                                                        POST /internal/sessions/{id}/result
                                                                         │
                                                                         ▼
                                                              [Quarkus Backend]
                                                              Save reports + recommendations
                                                              Update session → COMPLETED
                                                                         │
[React UI] ◄── GET status (polling 3s) ────────────────────────────────┘
        │
  status=COMPLETED
        │
        ▼
  Render Results Dashboard
```

---

## 🛠️ Tech Stack

| Layer | Technology | Why? |
|---|---|---|
| **Frontend** | Angular 17 + TypeScript | Component-based architecture, RxJS polling, standalone components |
| **Backend** | Java 21 + Quarkus 3.x | Supersonic JVM startup, Panache ORM, native compilation ready |
| **Agent Service** | Python 3.11 + CrewAI + FastAPI | Best-in-class multi-agent framework, built-in tool ecosystem |
| **LLM** | OpenAI GPT-4o | Most capable model for financial reasoning |
| **Web Search** | Serper API | Real-time Google results for agents |
| **Database** | PostgreSQL 16 | Reliable, JSON support, open source |
| **Migrations** | Flyway (via Quarkus extension) | Versioned, repeatable DB schema management |
| **Styling** | Tailwind CSS | Utility-first, rapid UI development |
| **Containerisation** | Docker + Docker Compose | One-command local dev environment |

---

## 📁 Project Structure

```
share-market/
├── README.md
├── docker-compose.yml
├── .gitignore
│
├── frontend/                        # Angular + TypeScript
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   │   ├── ticker-form/         # Share input + BUY/SELL toggle
│   │   │   │   ├── results-dashboard/   # Analysis results layout
│   │   │   │   ├── recommendation-card/ # Per-ticker recommendation
│   │   │   │   └── agent-report-card/   # Per-agent output
│   │   │   ├── services/
│   │   │   │   ├── market-api.service.ts # HTTP API calls
│   │   │   │   └── polling.service.ts    # RxJS polling
│   │   │   ├── models/index.ts           # TypeScript interfaces
│   │   │   ├── app.component.ts
│   │   │   └── app.config.ts
│   │   └── main.ts
│   ├── angular.json
│   └── package.json
│
├── agent-service/                   # Python + CrewAI
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── config.py                # Settings (env vars)
│   │   ├── routers/analysis.py      # POST /analyze endpoint
│   │   ├── agents/                  # CrewAI agent definitions
│   │   ├── tasks/                   # CrewAI task definitions
│   │   ├── crew/analysis_crew.py    # Crew assembly
│   │   ├── tools/serper_tool.py     # Serper search tool
│   │   └── schemas/models.py        # Pydantic models
│   ├── requirements.txt
│   └── .env.example
│
└── backend/                         # Java 21 + Quarkus
    ├── pom.xml
    ├── src/main/java/com/sharemarket/
    │   ├── ShareMarketApplication.java
    │   ├── controller/              # REST endpoints
    │   ├── service/                 # Business logic
    │   ├── repository/              # Panache repositories
    │   ├── model/                   # JPA entities
    │   ├── dto/                     # Request/Response DTOs
    │   └── config/                  # Config classes
    └── src/main/resources/
        ├── application.properties
        └── db/migration/
            ├── V1__create_analysis_sessions.sql
            ├── V2__create_tickers.sql
            ├── V3__create_agent_reports.sql
            └── V4__create_ticker_recommendations.sql
```

---

## 🗄️ Database Schema

```
┌─────────────────────────────────┐
│        analysis_sessions         │
├─────────────────────────────────┤
│ id            UUID  PK           │
│ action        VARCHAR(4)  BUY/SELL│
│ status        VARCHAR(20)        │
│               PENDING            │
│               PROCESSING         │
│               COMPLETED / FAILED │
│ created_at    TIMESTAMPTZ        │
│ completed_at  TIMESTAMPTZ (null) │
│ error_message TEXT (null)        │
└────────────┬────────────────────┘
             │ 1:N
             ▼
┌─────────────────────────────────┐
│            tickers              │
├─────────────────────────────────┤
│ id          UUID  PK            │
│ session_id  UUID  FK            │
│ symbol      VARCHAR(20)         │
│             e.g. AAPL, TSLA     │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│          agent_reports          │
├─────────────────────────────────┤
│ id          UUID  PK            │
│ session_id  UUID  FK            │
│ agent_name  VARCHAR(100)        │
│ raw_output  TEXT                │
│ created_at  TIMESTAMPTZ         │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│      ticker_recommendations     │
├─────────────────────────────────┤
│ id               UUID  PK       │
│ session_id       UUID  FK       │
│ symbol           VARCHAR(20)    │
│ recommendation   VARCHAR(10)    │
│                  BUY/SELL/HOLD  │
│ confidence_score NUMERIC(5,2)   │
│ rationale        TEXT           │
│ current_price    VARCHAR(20)    │
│ target_price     VARCHAR(20)    │
│ risk_level       VARCHAR(10)    │
└─────────────────────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and **running**
- OpenAI API Key → https://platform.openai.com/api-keys
- Serper API Key → https://serper.dev (free tier available)

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/share-market.git
cd share-market
```

### 2. Create the `.env` file
Create a `.env` file in the **project root** (next to `docker-compose.yml`):

```env
OPENAI_API_KEY=sk-...your-openai-key...
SERPER_API_KEY=...your-serper-key...
```

### 3. Start the Application
```bash
docker compose up --build
```

> **First run takes 3–5 minutes** — Docker downloads base images and installs all dependencies (including Python AI packages).

### 4. Open the App
Once all containers are running, open your browser:

| URL | Service |
|---|---|
| **http://localhost:5173** | 🖥️ Angular Frontend (main app) |
| http://localhost:8081/q/health | ☕ Backend health check |
| http://localhost:8001/docs | 🤖 Agent Service API docs |

### 5. Verify All Containers Are Running
```bash
docker compose ps
```

You should see **4 containers** all with `Up` status:

```
share-market-postgres   Up (healthy)
share-market-backend    Up
share-market-agent      Up
share-market-frontend   Up
```

### 6. Stop the Application
```bash
docker compose down
```

To also delete the database (full reset):
```bash
docker compose down -v
```

---

## 🔄 Running Again After Setup

Once set up, starting the app is just:
```bash
cd share-market
docker compose up
```

No need to rebuild unless you change the source code. Use `--build` only when code changes have been made.

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| Port `8081` already in use | Stop the other app or change the port in `docker-compose.yml` |
| `agent-service` stuck in `Created` | Run `docker compose logs agent-service` to check for errors |
| Postgres auth error | Run `docker compose down -v` to wipe the stale volume, then restart |
| `.env` variables not picked up | Make sure `.env` is in the **root** folder next to `docker-compose.yml` |

---

## 🔌 API Reference

### Submit Analysis
```http
POST /api/v1/analysis
Content-Type: application/json

{
  "tickers": ["AAPL", "TSLA", "GOOGL", "MSFT", "NVDA"],
  "action": "BUY"
}

Response 202 Accepted:
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PENDING",
  "message": "Analysis started. Poll /api/v1/sessions/{sessionId}/status for results."
}
```

### Poll Session Status
```http
GET /api/v1/sessions/{sessionId}/status

Response (PENDING/PROCESSING):
{ "sessionId": "...", "status": "PROCESSING", "recommendations": [] }

Response (COMPLETED):
{
  "sessionId": "...",
  "status": "COMPLETED",
  "action": "BUY",
  "completedAt": "2026-05-04T10:30:00Z",
  "recommendations": [
    {
      "symbol": "AAPL",
      "recommendation": "BUY",
      "confidenceScore": 87.5,
      "rationale": "Strong fundamentals, positive momentum...",
      "currentPrice": "$189.50",
      "targetPrice": "$210.00",
      "riskLevel": "LOW"
    }
  ]
}
```

### Get Agent Reports
```http
GET /api/v1/sessions/{sessionId}/reports

Response:
[
  { "agentName": "MarketResearchAgent", "rawOutput": "..." },
  { "agentName": "TechnicalAnalysisAgent", "rawOutput": "..." },
  { "agentName": "FundamentalAnalysisAgent", "rawOutput": "..." },
  { "agentName": "DecisionMakerAgent", "rawOutput": "..." }
]
```

---

## 🤖 CrewAI Agents

| Agent | Role | Tools | Output |
|---|---|---|---|
| **Market Research Agent** | News & sentiment analyst | SerperDevTool | Latest news, market sentiment, macro trends per ticker |
| **Technical Analysis Agent** | Chart pattern analyst | SerperDevTool | RSI, MACD, moving averages, price action signals |
| **Fundamental Analysis Agent** | Financial data analyst | SerperDevTool | P/E ratio, EPS, revenue growth, balance sheet health |
| **Decision Maker Agent** | Senior portfolio strategist | None (synthesiser) | Final BUY/SELL/HOLD with confidence score and rationale |

---

## 🔐 Environment Variables

### Agent Service (`.env`)
```env
OPENAI_API_KEY=sk-...
SERPER_API_KEY=...
BACKEND_CALLBACK_URL=http://localhost:8080
OPENAI_MODEL=gpt-4o
```

### Backend (`application.properties`)
```properties
quarkus.datasource.jdbc.url=jdbc:postgresql://localhost:5432/share_market_db
quarkus.datasource.username=sharemarket
quarkus.datasource.password=sharemarket
agent.service.url=http://localhost:8000
```

---

## 🐳 Docker Compose Services

| Service | Port | Description |
|---|---|---|
| `postgres` | 5432 | PostgreSQL database |
| `backend` | **8081** (host) → 8080 (container) | Quarkus REST API |
| `agent-service` | **8001** (host) → 8000 (container) | Python FastAPI + CrewAI |
| `frontend` | 5173 | Angular app served via Nginx |

---

## 🗺️ Future Enhancements

- [ ] User authentication (JWT)
- [ ] Custom analysis parameters per user
- [ ] Historical analysis dashboard with charts
- [ ] Portfolio tracking
- [ ] Email/Slack notifications on completion
- [ ] Additional data sources (Yahoo Finance, Alpha Vantage)
- [ ] Quarkus native image compilation (GraalVM)
- [ ] WebSocket for real-time agent progress updates

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

