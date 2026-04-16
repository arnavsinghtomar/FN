# B2B Deal Negotiator Agent — Design Patterns

## Overview

This document catalogs every design pattern used across the system — frontend, backend,
AI layer, and data layer — with rationale for why each was chosen.

---

## Backend Patterns

### 1. Repository Pattern

**Where**: Data access layer (all database operations)

```
Endpoint → Service → Repository → Database
```

Each database entity has a dedicated repository class that encapsulates all SQL/ORM
queries. The service layer never writes raw queries.

```python
class ProposalRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, id: UUID) -> Proposal | None:
        ...
    async def get_by_buyer(self, buyer_id: UUID, filters) -> list[Proposal]:
        ...
    async def create(self, data: dict) -> Proposal:
        ...
    async def update_status(self, id: UUID, status: str) -> Proposal:
        ...
```

**Why**: Decouples business logic from data access. If we swap PostgreSQL for another
store, only repositories change — services remain untouched.

---

### 2. Service Layer Pattern

**Where**: All business logic

```python
class ProposalService:
    def __init__(self, repo: ProposalRepository, notifier: NotificationService, ai: NegotiationAdvisor):
        ...

    async def counter_proposal(self, proposal_id, user_id, data):
        # Orchestrates: validation → state transition → version creation
        # → AI analysis → notification → audit log
```

**Why**: Endpoints stay thin (validate input, call service, return response). All
orchestration lives in one place. Services can be tested independently of HTTP.

---

### 3. State Machine Pattern

**Where**: Deal lifecycle (proposal status transitions)

The proposal lifecycle is modeled as a finite state machine with explicit
transition rules.

```python
TRANSITIONS = {
    "DRAFT":         ["PROPOSAL_SENT"],
    "PROPOSAL_SENT": ["COUNTERED", "ACCEPTED", "REJECTED", "ESCALATED"],
    "COUNTERED":     ["COUNTERED", "ACCEPTED", "REJECTED", "ESCALATED"],
    "ACCEPTED":      ["SIGNED"],
    "ESCALATED":     ["ACCEPTED", "REJECTED"],
    "SIGNED":        ["CLOSED"],
}

def validate_transition(current: str, target: str):
    if target not in TRANSITIONS.get(current, []):
        raise InvalidStateTransition(...)
```

**Why**: Prevents illegal state changes (e.g., DRAFT → SIGNED). Every transition is
auditable. Business rules are explicit and centralized, not scattered across endpoints.

---

### 4. Strategy Pattern

**Where**: Matching engine (scoring algorithms)

Each scoring dimension (price fit, semantic similarity, vendor rating, risk index)
is an independent strategy that can be swapped or weighted differently.

```python
class ScoringStrategy(Protocol):
    def score(self, requirement: Requirement, service: Service) -> float: ...

class PriceFitScorer:
    def score(self, req, svc) -> float:
        # Price proximity to buyer's midpoint
        ...

class SemanticScorer:
    def score(self, req, svc) -> float:
        # Cosine similarity from SBERT embeddings
        ...

class CompositeScorer:
    def __init__(self, strategies: list[tuple[ScoringStrategy, float]]):
        self.strategies = strategies  # [(scorer, weight), ...]

    def score(self, req, svc) -> float:
        return sum(w * s.score(req, svc) for s, w in self.strategies)
```

**Why**: New scoring dimensions (e.g., response time, portfolio quality) can be added
without modifying existing code. Weights are configurable per deployment.

---

### 5. Chain of Responsibility Pattern

**Where**: Matching pipeline (rule filter → semantic search → composite scoring)

Each matching layer processes the candidate set and passes results to the next.

```
RuleFilter.filter(all_services)
    → SemanticRanker.rank(filtered_services)
        → CompositeScorer.score(ranked_services)
            → Top 10 results
```

**Why**: Each layer has a single responsibility. Layers can be reordered, added, or
removed independently. Easy to add a new filter (e.g., "exclude previously rejected
vendors").

---

### 6. Observer Pattern (Event-Driven)

**Where**: Notifications, audit logging, side-effects

State changes emit domain events. Observers subscribe to these events and react.

```python
# Domain events
class ProposalSent(DomainEvent):
    proposal_id: UUID
    buyer_id: UUID
    seller_id: UUID

class ProposalAccepted(DomainEvent):
    proposal_id: UUID

# Event handlers (observers)
@event_handler(ProposalSent)
async def notify_seller(event: ProposalSent):
    await notification_service.create(
        user_id=event.seller_id,
        type="proposal_received",
        ...
    )

@event_handler(ProposalSent)
async def log_audit(event: ProposalSent):
    await audit_service.log(
        action="proposal.sent",
        entity_id=event.proposal_id,
        ...
    )
```

**Why**: The proposal service doesn't need to know about notifications, emails, or
audit logs. New side-effects are added by registering a new handler, not modifying
existing code (Open/Closed principle).

---

### 7. Template Method Pattern

**Where**: Contract generation

A base contract template defines the structure. Specific contract types (service
agreement, NDA, SLA) override specific sections.

```python
class ContractTemplate:
    def generate(self, terms: ProposalTerms) -> Document:
        doc = self.header()
        doc += self.parties_section(terms)
        doc += self.scope_section(terms)        # overridable
        doc += self.pricing_section(terms)      # overridable
        doc += self.liability_section(terms)    # overridable
        doc += self.termination_section(terms)  # overridable
        doc += self.signatures_section()
        return doc

class ServiceAgreementTemplate(ContractTemplate):
    def scope_section(self, terms):
        # Service-specific scope language
        ...
```

**Why**: Common contract structure is defined once. New contract types only implement
what's different.

---

### 8. Dependency Injection

**Where**: FastAPI's dependency system, used everywhere

```python
# Dependencies
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    # Decode JWT, fetch user
    ...

def require_role(*roles: str):
    async def checker(user: User = Depends(get_current_user)):
        if user.role not in roles:
            raise ForbiddenError()
        return user
    return checker

# Endpoint usage
@router.post("/proposals")
async def create_proposal(
    data: CreateProposalSchema,
    user: User = Depends(require_role("buyer")),
    db: AsyncSession = Depends(get_db),
):
    service = ProposalService(ProposalRepository(db), ...)
    return await service.create(user.id, data)
```

**Why**: FastAPI's DI system makes dependencies explicit, testable (swap with mocks),
and automatically handles lifecycle (DB sessions, auth).

---

## Frontend Patterns

### 9. Compound Component Pattern

**Where**: Card, Modal, Table components

```tsx
// Usage — slots compose freely
<Card>
  <Card.Header>Title</Card.Header>
  <Card.Content>Body text</Card.Content>
  <Card.Footer>
    <Button>Action</Button>
  </Card.Footer>
</Card>
```

**Why**: Maximum flexibility for consumers. Header, content, and footer are optional
and composable. No prop-drilling for complex layouts.

---

### 10. Container / Presentational Pattern

**Where**: All feature screens

```
ProposalPage (container)
  ├── fetches data via React Query
  ├── manages local state (modal open, form values)
  ├── handles actions (accept, reject, counter)
  └── renders:
      ProposalDetailCard (presentational)
      NegotiationTimeline (presentational)
      AIAdvisorPanel (presentational)
      ActionButtons (presentational)
```

**Why**: Presentational components are pure UI — easy to test, storybook, reuse.
Container components own the data and side-effects.

---

### 11. Custom Hook Pattern

**Where**: Shared logic across components

```tsx
function useProposal(proposalId: string) {
  const query = useQuery(['proposal', proposalId], () => api.getProposal(proposalId));
  const acceptMutation = useMutation(api.acceptProposal, { ... });
  const counterMutation = useMutation(api.counterProposal, { ... });

  return {
    proposal: query.data,
    isLoading: query.isLoading,
    accept: acceptMutation.mutate,
    counter: counterMutation.mutate,
  };
}

// Any component can use:
const { proposal, accept } = useProposal(id);
```

**Why**: Encapsulates data-fetching, caching, and mutation logic. Components stay
focused on rendering.

---

### 12. Provider Pattern (Context)

**Where**: Theme, Auth, Notifications

```tsx
<AuthProvider>
  <ThemeProvider>
    <NotificationProvider>
      <App />
    </NotificationProvider>
  </ThemeProvider>
</AuthProvider>
```

Each provider wraps the app and exposes state + actions via `useAuth()`,
`useTheme()`, `useNotifications()` hooks.

**Why**: Global concerns (auth state, theme, live notifications) are available
anywhere without prop drilling.

---

### 13. Optimistic Update Pattern

**Where**: Proposal accept/reject, notification mark-read

```tsx
const acceptMutation = useMutation(api.acceptProposal, {
  onMutate: async (proposalId) => {
    // Cancel outgoing refetches
    await queryClient.cancelQueries(['proposal', proposalId]);
    // Snapshot previous value
    const previous = queryClient.getQueryData(['proposal', proposalId]);
    // Optimistically update to accepted
    queryClient.setQueryData(['proposal', proposalId], old => ({
      ...old, status: 'ACCEPTED'
    }));
    return { previous };
  },
  onError: (err, id, context) => {
    // Rollback on failure
    queryClient.setQueryData(['proposal', id], context.previous);
  },
  onSettled: (data, err, id) => {
    // Refetch to get server truth
    queryClient.invalidateQueries(['proposal', id]);
  },
});
```

**Why**: UI feels instant. User sees immediate feedback. Errors are gracefully rolled
back.

---

## AI Layer Patterns

### 14. Prompt Chain Pattern

**Where**: Requirement extraction, clause analysis

Multiple LLM calls in sequence, where each call's output feeds the next.

```
Prompt 1 (extract entities) → structured JSON
    ↓
Prompt 2 (check ambiguities using extracted JSON) → clarifying questions
    ↓
Prompt 3 (finalize with user answers) → final structured output
```

**Why**: Breaking complex reasoning into focused steps improves accuracy. Each prompt
has a narrow, well-defined task. Intermediate results can be validated.

---

### 15. Retrieval-Augmented Generation (RAG) Pattern

**Where**: Matching engine (semantic search layer)

```
Buyer requirement → SBERT embedding → Vector DB query → Top-K services
    ↓
Services + requirement → LLM (optional re-ranking) → Final ranked list
```

**Why**: Pure keyword matching misses semantic intent. RAG combines the precision of
vector similarity with the contextual understanding of LLMs.

---

### 16. Structured Output Pattern

**Where**: All LLM calls

Every LLM prompt explicitly requests JSON output with a defined schema. Responses
are validated with Pydantic before use.

```python
prompt = """
...
Return ONLY valid JSON matching this schema:
{
    "category": "string",
    "budget_min": "number | null",
    ...
}
"""

response = llm.invoke(prompt)
parsed = ExtractionSchema.model_validate_json(response.content)
```

**Why**: LLM outputs are unpredictable. Forcing JSON + Pydantic validation catches
malformed responses before they corrupt downstream logic. Retries on parse failure.

---

## Data Patterns

### 17. Immutable Audit Trail (Event Sourcing Lite)

**Where**: Proposal versions, audit logs

Every proposal change creates a new `ProposalVersion` record. Previous versions are
never modified. The current state can be reconstructed from the version history.

```
ProposalVersion v1 (buyer initial)
ProposalVersion v2 (seller counter)
ProposalVersion v3 (buyer counter)
ProposalVersion v4 (seller accepts) ← current
```

**Why**: Full traceability for legal/compliance. Either party can review exactly what
changed and when. No "he said, she said" disputes.

---

### 18. Soft Delete Pattern

**Where**: Services, Users

Records are never physically deleted. A `is_active` / `deleted_at` flag marks them
as inactive.

```python
class Service(Base):
    is_active = Column(Boolean, default=True)
    deleted_at = Column(DateTime, nullable=True)

# All queries filter:
.where(Service.is_active == True)
```

**Why**: Deactivated services may still be referenced by existing proposals. Physical
deletion would break foreign key relationships and lose historical data.

---

### 19. Dual-Database Pattern

**Where**: PostgreSQL + Pinecone/ChromaDB

Relational data (users, proposals, contracts) lives in PostgreSQL.
High-dimensional vector data (embeddings for semantic search) lives in a specialized
vector database.

```
Write path:
  Service created → PostgreSQL (structured data)
                  → Vector DB (embedding + metadata)

Read path:
  Semantic search → Vector DB (top-K by cosine similarity)
                  → PostgreSQL (full service details via IDs)
```

**Why**: PostgreSQL is excellent for transactional, relational data but terrible at
high-dimensional similarity search. Vector DBs are purpose-built for embedding
queries. Using both gives best-of-both-worlds performance.

---

## Cross-Cutting Patterns

### 20. Middleware Chain

**Where**: FastAPI middleware stack

```
Request → CORS → Logging → Rate Limiting → Auth → Route Handler
Response ← CORS ← Logging ← Rate Limiting ← Auth ← Route Handler
```

Each middleware processes the request/response and passes to the next. Order matters.

---

### 21. Circuit Breaker Pattern

**Where**: External API calls (OpenAI, DocuSign, SendGrid)

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_timeout=60):
        self.failures = 0
        self.state = "CLOSED"  # CLOSED → OPEN → HALF_OPEN
        ...

    async def call(self, func, *args):
        if self.state == "OPEN":
            if time_since_opened > self.recovery_timeout:
                self.state = "HALF_OPEN"
            else:
                raise ServiceUnavailable("Circuit breaker is open")

        try:
            result = await func(*args)
            self.failures = 0
            self.state = "CLOSED"
            return result
        except Exception:
            self.failures += 1
            if self.failures >= self.failure_threshold:
                self.state = "OPEN"
            raise
```

**Why**: If OpenAI is down, we don't want every request to wait for a timeout. The
circuit breaker fails fast after N consecutive failures, then periodically retries.

---

### 22. CQRS-Lite (Command Query Separation)

**Where**: Proposal module

Write operations (create, counter, accept, reject) go through the full service +
state machine pipeline.

Read operations (list proposals, get detail, get history) have separate optimized
query paths that may join multiple tables or use cached data.

```python
# Command (write path)
@router.post("/proposals/{id}/counter")
async def counter_proposal(...):
    return await proposal_service.counter(...)  # Full validation + side-effects

# Query (read path)
@router.get("/proposals/{id}")
async def get_proposal_detail(...):
    return await proposal_query.get_detail(...)  # Optimized read query, no side-effects
```

**Why**: Read and write patterns have different performance characteristics. Reads
can be cached, denormalized, and optimized independently of write correctness.
