# B2B Deal Negotiator Agent — System Architecture

## High-Level Overview

The system follows a **three-tier architecture** with an additional AI intelligence layer
that operates as a sidecar to the backend.

```
┌─────────────────────────────────────────────────────────────────────┐
│                      CLIENT TIER (Browser)                         │
│                                                                     │
│   React.js + TypeScript SPA                                        │
│   ├── Role-based dashboards (Buyer / Seller / Admin)               │
│   ├── Conversational AI chat interface                             │
│   ├── Real-time notifications (WebSocket)                          │
│   └── Theme system (Amber Forge design tokens)                     │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                      API GATEWAY / BACKEND TIER                    │
│                                                                     │
│   FastAPI (Python 3.11+)                                           │
│   ├── REST API endpoints (JSON)                                    │
│   ├── JWT authentication middleware                                │
│   ├── Role-based access control (RBAC)                             │
│   ├── WebSocket server (notifications)                             │
│   ├── Background task queue (Celery + Redis)                       │
│   └── Request validation (Pydantic)                                │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                      AI INTELLIGENCE LAYER                         │
│                                                                     │
│   ├── LangChain orchestration                                      │
│   ├── Requirement Extraction Agent (GPT-4 prompt chain)            │
│   ├── Matching Engine (SBERT + vector search + scoring)            │
│   ├── Negotiation Advisor (clause analysis + risk scoring)         │
│   └── Contract Generator (template + PDF-Lib)                     │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                      DATA TIER                                     │
│                                                                     │
│   PostgreSQL (relational)          Pinecone/ChromaDB (vector)      │
│   ├── Users, Roles                 ├── Service embeddings          │
│   ├── Services, Categories         └── Requirement embeddings      │
│   ├── Proposals, Versions                                          │
│   ├── Contracts, Signatures        Redis (cache + queue)           │
│   ├── Notifications                ├── Session cache               │
│   └── Audit Logs                   ├── Rate limiting               │
│                                    └── Celery task broker           │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                      EXTERNAL SERVICES                             │
│                                                                     │
│   ├── OpenAI API (GPT-4 for NLP tasks)                             │
│   ├── SMTP / SendGrid (email notifications)                       │
│   └── DocuSign API (digital signature)                             │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Tier 1 — Frontend (React SPA)

### Technology Stack

| Concern               | Technology                      |
|------------------------|---------------------------------|
| Framework              | React 18 + TypeScript           |
| Routing                | React Router v6                 |
| State Management       | Zustand (global) + React Query (server) |
| Styling                | CSS Modules + CSS Variables     |
| HTTP Client            | Axios with interceptors         |
| Real-time              | native WebSocket                |
| Form Handling          | React Hook Form + Zod           |
| Rich Text              | TipTap or React Quill           |
| Charts                 | Recharts                        |
| PDF Viewing            | react-pdf                       |

### Frontend Architecture

```
/src
  /components
    /ui               ← Reusable design system (Button, Input, Card, etc.)
    /layout            ← AppShell, Sidebar, Navbar
    /features
      /auth            ← Login, Register, ProtectedRoute
      /buyer           ← RequirementChat, MatchResults, ProposalForm
      /seller          ← ServiceForm, ProposalInbox, CounterForm
      /admin           ← UserManagement, EscalationQueue, Analytics
      /deals           ← DealTimeline, ProposalDiff, AuditHistory
      /contracts       ← ContractViewer, SignaturePad, VersionHistory
      /notifications   ← NotificationBell, NotificationList
  /hooks               ← useAuth, useTheme, useWebSocket, useDebounce
  /services            ← api.ts (Axios instance), endpoints per module
  /stores              ← Zustand stores (auth, notifications, deal)
  /context             ← ThemeContext
  /types               ← TypeScript interfaces (User, Service, Proposal, etc.)
  /utils               ← formatCurrency, dateHelpers, scoreColor
  /pages               ← Route-level page components
  /styles              ← variables.css (design tokens)
```

### Key Frontend Patterns

- **Protected Routes**: HOC that checks JWT validity + role before rendering
- **Optimistic Updates**: React Query mutations with rollback for proposal actions
- **Token Refresh**: Axios interceptor catches 401, refreshes token, retries request
- **WebSocket Reconnect**: Auto-reconnect with exponential backoff for live notifications

---

## Tier 2 — Backend (FastAPI)

### Technology Stack

| Concern                | Technology                     |
|------------------------|--------------------------------|
| Framework              | FastAPI 0.100+                 |
| ORM                    | SQLAlchemy 2.0 (async)         |
| Migrations             | Alembic                        |
| Validation             | Pydantic v2                    |
| Auth                   | python-jose (JWT) + passlib    |
| Background Tasks       | Celery + Redis                 |
| WebSockets             | FastAPI native WebSocket       |
| Email                  | FastAPI-Mail or SendGrid SDK   |
| Testing                | pytest + httpx (async tests)   |
| API Docs               | Auto-generated Swagger/OpenAPI |

### Backend Project Structure

```
/backend
  /app
    main.py                  ← FastAPI app factory, middleware, CORS
    config.py                ← Settings from env vars (pydantic-settings)
    /api
      /v1
        /auth               ← register, login, refresh, verify-email
        /users              ← profile, role management
        /services           ← CRUD for seller service listings
        /requirements       ← buyer requirement submission
        /matching           ← trigger matching, get results
        /proposals          ← create, counter, accept, reject, escalate
        /contracts          ← generate, sign, download
        /admin              ← user management, escalation, analytics
        /notifications      ← list, mark-read, websocket
      dependencies.py       ← get_current_user, get_db, role_checker
    /models                  ← SQLAlchemy models
      user.py
      service.py
      requirement.py
      proposal.py
      proposal_version.py
      contract.py
      notification.py
      audit_log.py
    /schemas                 ← Pydantic request/response schemas
    /services                ← Business logic layer
      auth_service.py
      matching_service.py
      proposal_service.py
      contract_service.py
      notification_service.py
    /ai                      ← AI intelligence layer
      requirement_agent.py
      matching_engine.py
      negotiation_advisor.py
      contract_generator.py
      embeddings.py
    /core
      security.py            ← JWT creation, password hashing
      permissions.py         ← RBAC decorators
      exceptions.py          ← Custom HTTP exceptions
    /tasks                   ← Celery background tasks
      matching_task.py
      notification_task.py
      embedding_task.py
    /db
      session.py             ← async engine + session factory
      base.py                ← declarative base
  /migrations                ← Alembic migration scripts
  /tests
  requirements.txt
  Dockerfile
  docker-compose.yml
```

### Backend Layered Architecture

```
Request Flow:

  HTTP Request
      │
      ▼
  ┌─────────────┐
  │  Middleware  │  ← CORS, request logging, rate limiting
  └──────┬──────┘
         │
  ┌──────▼──────┐
  │   Router    │  ← Route matching, path params, query params
  └──────┬──────┘
         │
  ┌──────▼──────┐
  │Dependencies │  ← Auth (JWT decode), DB session, role check
  └──────┬──────┘
         │
  ┌──────▼──────┐
  │  Endpoint   │  ← Request validation (Pydantic), call service
  └──────┬──────┘
         │
  ┌──────▼──────┐
  │  Service    │  ← Business logic, orchestration, validation rules
  └──────┬──────┘
         │
  ┌──────▼──────┐
  │  Model/DB   │  ← SQLAlchemy queries, transactions
  └──────┬──────┘
         │
  ┌──────▼──────┐
  │  Response   │  ← Pydantic serialization → JSON
  └─────────────┘
```

---

## Tier 3 — Data Layer

### PostgreSQL Schema (Entity Relationships)

```
users
  │
  ├─1:N── services          (seller lists many services)
  ├─1:N── requirements      (buyer creates many requirements)
  ├─1:N── proposals         (buyer initiates, seller responds)
  ├─1:N── notifications
  └─1:N── audit_logs

services
  │
  ├─N:1── users (seller)
  ├─1:N── service_tiers     (basic/standard/premium pricing)
  ├─1:N── match_results     (matched to buyer requirements)
  └─1:1── service_embedding (vector DB reference ID)

requirements
  │
  ├─N:1── users (buyer)
  ├─1:N── match_results
  └─1:1── requirement_embedding

proposals
  │
  ├─N:1── requirements
  ├─N:1── services
  ├─N:1── users (buyer)
  ├─N:1── users (seller)
  ├─1:N── proposal_versions  (immutable version history)
  └─1:1── contracts           (when accepted + signed)

contracts
  │
  ├─1:1── proposals
  ├─1:N── contract_versions   (version history)
  └─1:N── signatures          (buyer sig + seller sig)
```

### Vector Database Schema

```
Pinecone / ChromaDB

Namespace: "services"
  ├── ID: service UUID
  ├── Vector: 384-dim (SBERT all-MiniLM-L6-v2)
  ├── Metadata:
  │   ├── category
  │   ├── subcategory
  │   ├── base_price
  │   ├── seller_id
  │   ├── rating
  │   └── regions[]
  └── Source text: service description

Namespace: "requirements"
  ├── ID: requirement UUID
  ├── Vector: 384-dim
  └── Metadata:
      ├── category
      ├── budget_range
      └── buyer_id
```

### Redis Usage

| Key Pattern                  | Purpose                    | TTL      |
|------------------------------|----------------------------|----------|
| `session:{user_id}`         | Active session data        | 15 min   |
| `refresh:{token_hash}`      | Refresh token validation   | 7 days   |
| `rate:{ip}:{endpoint}`      | Rate limit counter         | 1 min    |
| `match:{requirement_id}`    | Cached match results       | 1 hour   |
| `ws:{user_id}`              | WebSocket connection ID    | session  |

---

## AI Intelligence Layer — Detailed

### Component Interaction

```
┌─────────────────────────────────────────────────────┐
│                 AI Intelligence Layer                │
│                                                     │
│  ┌──────────────────┐    ┌──────────────────────┐  │
│  │   Requirement     │    │   Matching Engine     │  │
│  │   Extraction      │───▶│                      │  │
│  │   Agent           │    │   ├─ Rule filter     │  │
│  │                   │    │   ├─ SBERT embed     │  │
│  │   LangChain +     │    │   ├─ Vector search   │  │
│  │   GPT-4 prompts   │    │   └─ Composite score │  │
│  └──────────────────┘    └──────────┬───────────┘  │
│                                      │              │
│                                      ▼              │
│  ┌──────────────────┐    ┌──────────────────────┐  │
│  │   Contract        │◀───│   Negotiation        │  │
│  │   Generator       │    │   Advisor            │  │
│  │                   │    │                      │  │
│  │   PDF-Lib +       │    │   ├─ Clause analysis │  │
│  │   Templates       │    │   ├─ Risk scoring    │  │
│  │                   │    │   ├─ Margin calc     │  │
│  └──────────────────┘    │   └─ Recommendation  │  │
│                           └──────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

### LLM Call Strategy

| Task                     | Model      | Estimated Tokens | Caching |
|--------------------------|------------|------------------|---------|
| Requirement extraction   | GPT-4      | ~800 in + 400 out| Per session |
| Clarification questions  | GPT-4      | ~400 in + 200 out| None    |
| Clause risk analysis     | GPT-4      | ~1200 in + 600 out| Per proposal version |
| Negotiation recommendation| GPT-4     | ~800 in + 300 out| Per proposal version |
| Contract template fill   | GPT-3.5    | ~600 in + 400 out| Per template |

### Embedding Pipeline

```
Service created/updated
  │
  ├─ Concatenate: title + description + category + certifications
  ├─ Clean text (lowercase, remove special chars)
  ├─ Encode with SBERT (all-MiniLM-L6-v2)
  ├─ Upsert to vector DB with metadata
  └─ Store vector_db_id in PostgreSQL service record

Requirement submitted
  │
  ├─ Concatenate: raw_text + category + quality_expectations
  ├─ Encode with SBERT
  └─ Use for query (not stored permanently in vector DB)
```

---

## Infrastructure & Deployment

### Docker Compose (Development)

```yaml
services:
  frontend:        # React dev server, port 3000
  backend:         # FastAPI + Uvicorn, port 8000
  postgres:        # PostgreSQL 15, port 5432
  redis:           # Redis 7, port 6379
  celery-worker:   # Celery worker process
  celery-beat:     # Periodic task scheduler
```

### Production Deployment Options

| Component          | Option A (AWS)       | Option B (Budget)    |
|--------------------|----------------------|----------------------|
| Frontend           | S3 + CloudFront      | Vercel               |
| Backend API        | ECS Fargate          | Render / Railway     |
| PostgreSQL         | RDS                  | Railway Postgres     |
| Redis              | ElastiCache          | Upstash              |
| Vector DB          | Pinecone (managed)   | ChromaDB (self-host) |
| File Storage       | S3                   | Cloudinary / S3      |
| Email              | SES                  | SendGrid free tier   |

### Security Architecture

```
┌─ Transport ──────────────────────────────┐
│  HTTPS everywhere (TLS 1.3)              │
│  HSTS headers                            │
└──────────────────────────────────────────┘

┌─ Authentication ─────────────────────────┐
│  JWT (RS256 signed)                      │
│  Access token: 15 min TTL                │
│  Refresh token: 7 day TTL (httpOnly)     │
│  Email verification required             │
│  Password: bcrypt (12 rounds)            │
└──────────────────────────────────────────┘

┌─ Authorization ──────────────────────────┐
│  RBAC: buyer, seller, admin              │
│  Endpoint-level role checks              │
│  Resource-level ownership checks         │
│  (buyer can only see own proposals)      │
└──────────────────────────────────────────┘

┌─ API Security ───────────────────────────┐
│  Rate limiting (Redis-based)             │
│  CORS whitelist                          │
│  Input validation (Pydantic)             │
│  SQL injection: prevented by ORM         │
│  XSS: React auto-escaping               │
└──────────────────────────────────────────┘
```
