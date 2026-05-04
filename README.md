# 📈 Share Market AI Analysis Platform

An intelligent share market analysis platform powered by **CrewAI multi-agent AI**, **Quarkus** (Java backend), **Python FastAPI** (agent microservice), and **React** (frontend). The AI agents browse the internet in real-time and provide deep BUY/SELL analysis for any stock.

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "🖥️ Frontend Layer"
        UI["React + TypeScript (Vite)\n──────────────────\n• Ticker input (5+ stocks)\n• BUY / SELL toggle\n• Live polling dashboard\n• Per-agent report cards"]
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
| **Frontend** | React 18 + TypeScript + Vite | Fast dev server, type safety, modern React |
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
├── frontend/                        # React + TypeScript
│   ├── src/
│   │   ├── api/marketApi.ts         # Axios API calls
│   │   ├── components/
│   │   │   ├── TickerForm.tsx       # Share input + BUY/SELL toggle
│   │   │   ├── ResultsDashboard.tsx # Analysis results layout
│   │   │   ├── RecommendationCard.tsx # Per-ticker recommendation
│   │   │   └── AgentReportCard.tsx  # Per-agent output
│   │   ├── hooks/usePolling.ts      # Polling hook
│   │   ├── types/index.ts           # TypeScript types
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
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
- Java 21+
- Maven 3.9+
- Python 3.11+
- Node.js 20+
- Docker + Docker Compose
- OpenAI API Key
- Serper API Key

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/share-market.git
cd share-market
```

### 2. Start PostgreSQL
```bash
docker-compose up -d postgres
```

### 3. Start Agent Service (Python)
```bash
cd agent-service
cp .env.example .env
# Fill in OPENAI_API_KEY and SERPER_API_KEY in .env
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Start Backend (Quarkus)
```bash
cd backend
./mvnw quarkus:dev
# Flyway migrations run automatically on startup
# Backend available at http://localhost:8080
```

### 5. Start Frontend (React)
```bash
cd frontend
npm install
npm run dev
# Frontend available at http://localhost:5173
```

### 6. Or run everything with Docker Compose
```bash
docker-compose up --build
```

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
| `backend` | 8080 | Quarkus REST API |
| `agent-service` | 8000 | Python FastAPI + CrewAI |
| `frontend` | 5173 | React Vite dev server |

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

