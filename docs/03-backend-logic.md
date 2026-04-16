# B2B Deal Negotiator Agent — Backend Logic

## Module Overview

The backend is organized into 8 core modules. Each module has its own router, service
layer, models, and schemas.

```
Module Map:
  auth            ← Registration, login, JWT lifecycle
  users           ← Profile management, role handling
  services        ← Seller service CRUD + embedding
  requirements    ← Buyer requirement intake + AI extraction
  matching        ← 3-layer matching pipeline
  proposals       ← Deal lifecycle state machine
  contracts       ← Contract generation + signing
  admin           ← Platform administration
```

---

## Module 1 — Auth

### Business Rules

- Passwords must be >= 8 chars, 1 uppercase, 1 number, 1 special char
- Email verification is mandatory before any platform action
- Refresh tokens are stored as SHA-256 hashes in DB (not plaintext)
- A user can have at most 5 active refresh tokens (multi-device)
- Failed login attempts: lock account after 5 consecutive failures for 15 minutes

### Service Layer: `auth_service.py`

```python
class AuthService:

    async def register(data: RegisterSchema) -> User:
        # 1. Validate email uniqueness
        # 2. Hash password with bcrypt (12 rounds)
        # 3. Create User record (is_verified=False)
        # 4. Generate email verification token (JWT, 24h expiry)
        # 5. Queue verification email (Celery task)
        # 6. Return user (without password hash)

    async def login(data: LoginSchema) -> TokenPair:
        # 1. Fetch user by email
        # 2. Check account lock status
        # 3. Verify password against hash
        # 4. If fail: increment failed_attempts, check lock threshold
        # 5. If success: reset failed_attempts
        # 6. Check is_verified flag
        # 7. Generate access token (15 min, contains user_id + role)
        # 8. Generate refresh token (7 days, opaque UUID)
        # 9. Store refresh token hash in DB
        # 10. Return {access_token, refresh_token, expires_in}

    async def refresh(refresh_token: str) -> TokenPair:
        # 1. Hash incoming token
        # 2. Lookup hash in DB
        # 3. Check expiry
        # 4. Revoke old refresh token
        # 5. Issue new access + refresh token pair (token rotation)

    async def verify_email(token: str) -> None:
        # 1. Decode JWT
        # 2. Mark user as verified
        # 3. Invalidate token (one-time use)

    async def logout(refresh_token: str) -> None:
        # 1. Revoke refresh token from DB
        # 2. Optionally: add access token to blacklist (Redis, TTL = remaining life)
```

### JWT Payload Structure

```json
{
  "sub": "user-uuid",
  "role": "buyer",
  "email": "user@example.com",
  "iat": 1713225600,
  "exp": 1713226500,
  "jti": "unique-token-id"
}
```

---

## Module 2 — Users

### Service Layer: `user_service.py`

```python
class UserService:

    async def get_profile(user_id: UUID) -> UserProfile:
        # Return user profile with company info and stats
        # Buyer stats: total requirements, active deals, completed deals
        # Seller stats: active listings, proposals received, avg rating

    async def update_profile(user_id: UUID, data: UpdateProfileSchema) -> UserProfile:
        # Updatable fields: name, company_name, industry, avatar_url, bio
        # Email change triggers re-verification flow

    async def get_dashboard_stats(user_id: UUID, role: str) -> DashboardStats:
        # Role-specific aggregated stats for dashboard cards
```

---

## Module 3 — Services (Seller Listings)

### Business Rules

- Only verified sellers can create listings
- A service must have at least one pricing tier
- Description min 100 chars (to generate meaningful embeddings)
- On create/update: async task generates SBERT embedding and upserts to vector DB
- Deactivated services are excluded from matching but preserved for existing proposals

### Service Layer: `service_listing_service.py`

```python
class ServiceListingService:

    async def create_service(seller_id: UUID, data: CreateServiceSchema) -> Service:
        # 1. Validate seller is verified
        # 2. Create Service record
        # 3. Create ServiceTier records (basic/standard/premium)
        # 4. Set default contract template terms
        # 5. Queue embedding generation task (Celery)
        # 6. Return service with tiers

    async def update_service(service_id: UUID, seller_id: UUID, data) -> Service:
        # 1. Verify ownership (seller_id matches)
        # 2. Update fields
        # 3. If description changed: re-queue embedding generation
        # 4. Return updated service

    async def list_seller_services(seller_id: UUID, filters) -> PaginatedList:
        # Paginated list with status filter (active/inactive/all)

    async def deactivate_service(service_id: UUID, seller_id: UUID) -> None:
        # Soft-delete: set is_active=False
        # Existing proposals remain valid

    async def get_service_public(service_id: UUID) -> ServicePublic:
        # Public view: excludes internal fields, includes seller rating
```

### Embedding Generation Task (Celery)

```python
@celery_app.task
def generate_service_embedding(service_id: str):
    # 1. Fetch service from DB
    # 2. Concatenate: f"{title}. {description}. Category: {category}.
    #    Certifications: {', '.join(certifications)}"
    # 3. Encode with SentenceTransformer('all-MiniLM-L6-v2')
    # 4. Upsert to Pinecone/ChromaDB:
    #    - id = service_id
    #    - vector = embedding (384-dim)
    #    - metadata = {category, subcategory, base_price, seller_id, rating, regions}
    # 5. Update service.vector_db_id in PostgreSQL
```

---

## Module 4 — Requirements (Buyer AI Extraction)

### Service Layer: `requirement_service.py`

```python
class RequirementService:

    async def extract_from_text(buyer_id: UUID, raw_text: str) -> ExtractionResult:
        # 1. Call RequirementExtractionAgent
        # 2. Return extracted fields + confidence scores
        # 3. If any field confidence < 0.7, include clarifying questions
        # Does NOT save to DB yet (buyer must confirm)

    async def submit_requirement(buyer_id: UUID, data: RequirementSchema) -> Requirement:
        # 1. Save RequirementProfile to PostgreSQL
        # 2. Set status = 'submitted'
        # 3. Queue matching pipeline (Celery)
        # 4. Return requirement with ID

    async def get_buyer_requirements(buyer_id: UUID) -> PaginatedList:
        # List all requirements for this buyer with status

    async def get_requirement_detail(req_id: UUID, buyer_id: UUID) -> RequirementDetail:
        # Full detail including match results if available
```

### AI Agent: `requirement_agent.py`

```python
class RequirementExtractionAgent:
    """Uses LangChain to orchestrate a multi-step extraction pipeline."""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4", temperature=0)
        self.extraction_chain = self._build_extraction_chain()
        self.clarification_chain = self._build_clarification_chain()

    def extract(self, raw_text: str) -> ExtractionResult:
        # Step 1: Entity extraction
        extraction_prompt = """
        Extract the following fields from this service requirement:
        - category (e.g., Cloud Services, IT Consulting, Marketing)
        - subcategory (e.g., Cloud Migration, Security Audit)
        - budget_min (number, null if not mentioned)
        - budget_max (number, null if not mentioned)
        - currency (default USD)
        - timeline_days (integer, null if not mentioned)
        - geographic_constraint (region/country, null if none)
        - quality_expectations (certifications, SLAs, etc.)
        - compliance_requirements (array of standards)
        - scale_description (size/scope of work)
        - priority (high/medium/low, infer from urgency cues)

        For each field, provide a confidence score (0.0 to 1.0).

        Return JSON only.

        Input: {raw_text}
        """

        # Step 2: Clarification check
        clarification_prompt = """
        Given these extracted fields: {extracted}
        From original text: {raw_text}

        Are there any ambiguities that could affect vendor matching?
        If yes, generate 1-3 clarifying questions.
        If no, return empty array.

        Return JSON: {"questions": [...]}
        """

        # Step 3: Combine results
        # Return ExtractionResult with fields, scores, questions
```

---

## Module 5 — Matching Engine

### Service Layer: `matching_service.py`

```python
class MatchingService:

    async def run_matching(requirement_id: UUID) -> list[MatchResult]:
        # Orchestrates the 3-layer pipeline

        # LAYER A: Rule-based filtering
        candidates = await self._rule_filter(requirement)

        # LAYER B: Semantic search
        scored = await self._semantic_search(requirement, candidates)

        # LAYER C: Composite scoring
        ranked = self._composite_score(requirement, scored)

        # Save results to DB
        # Update requirement status to 'matched'
        # Send notification to buyer
        return ranked[:10]  # top 10

    async def _rule_filter(self, req: Requirement) -> list[Service]:
        query = select(Service).where(
            Service.is_active == True,
            Service.category == req.category,
        )

        # Budget filter (soft: allow 10% overshoot)
        if req.budget_max:
            max_price = req.budget_max * 1.1
            query = query.where(Service.base_price <= max_price)

        # Geographic filter
        if req.geographic_constraint:
            query = query.where(
                Service.regions.contains([req.geographic_constraint])
            )

        # Compliance filter
        if req.compliance_requirements:
            for cert in req.compliance_requirements:
                query = query.where(Service.certifications.contains([cert]))

        return await db.execute(query)

    async def _semantic_search(self, req, candidates) -> list[ScoredService]:
        # 1. Embed requirement text with SBERT
        req_embedding = self.encoder.encode(req.raw_text)

        # 2. Query vector DB with candidate ID filter
        candidate_ids = [str(s.id) for s in candidates]
        results = self.vector_db.query(
            vector=req_embedding,
            filter={"id": {"$in": candidate_ids}},
            top_k=20,
            include_metadata=True
        )

        # 3. Return services with cosine similarity scores
        return [
            ScoredService(service=s, semantic_score=r.score)
            for s, r in matched_pairs
        ]

    def _composite_score(self, req, scored_services) -> list[MatchResult]:
        WEIGHTS = {"price": 0.25, "semantic": 0.35, "rating": 0.25, "risk": 0.15}

        results = []
        for ss in scored_services:
            # Price fit: how close is price to buyer's midpoint
            if req.budget_max and req.budget_min:
                midpoint = (req.budget_max + req.budget_min) / 2
                budget_range = req.budget_max - req.budget_min
                price_fit = max(0, 1 - abs(ss.service.base_price - midpoint) / budget_range)
            else:
                price_fit = 0.5  # neutral if no budget specified

            # Vendor rating (normalize to 0-1)
            vendor_rating = (ss.service.seller.average_rating or 3.0) / 5.0

            # Risk index (from historical data)
            risk_index = self._compute_vendor_risk(ss.service.seller_id)

            composite = (
                WEIGHTS["price"] * price_fit
                + WEIGHTS["semantic"] * ss.semantic_score
                + WEIGHTS["rating"] * vendor_rating
                - WEIGHTS["risk"] * risk_index
            )

            results.append(MatchResult(
                service=ss.service,
                composite_score=composite,
                price_fit=price_fit,
                semantic_score=ss.semantic_score,
                vendor_rating=vendor_rating,
                risk_index=risk_index,
            ))

        results.sort(key=lambda r: r.composite_score, reverse=True)
        return results
```

---

## Module 6 — Proposals (Deal Lifecycle)

### Business Rules

- Only buyers can create proposals
- Only sellers can counter or accept/reject (on proposals sent to them)
- Either party can escalate
- Max 5 counter-proposal rounds (configurable)
- Each state transition creates an audit log entry
- Each counter creates a new immutable ProposalVersion

### State Machine: `proposal_service.py`

```python
class ProposalService:

    # Valid state transitions
    TRANSITIONS = {
        "DRAFT":         ["PROPOSAL_SENT"],
        "PROPOSAL_SENT": ["COUNTERED", "ACCEPTED", "REJECTED", "ESCALATED"],
        "COUNTERED":     ["COUNTERED", "ACCEPTED", "REJECTED", "ESCALATED"],
        "ACCEPTED":      ["SIGNED"],
        "ESCALATED":     ["ACCEPTED", "REJECTED"],
        "SIGNED":        ["CLOSED"],
    }

    async def create_proposal(buyer_id: UUID, data: CreateProposalSchema) -> Proposal:
        # 1. Validate buyer owns the requirement
        # 2. Validate service exists and is active
        # 3. Create Proposal record (status=DRAFT)
        # 4. Create ProposalVersion v1 (proposed_by=buyer)
        # 5. Return proposal

    async def send_proposal(proposal_id: UUID, buyer_id: UUID) -> Proposal:
        # 1. Validate ownership + current status == DRAFT
        # 2. Transition to PROPOSAL_SENT
        # 3. Run AI Negotiation Advisor on v1 (for seller's benefit)
        # 4. Notify seller
        # 5. Start SLA timer (e.g., 72 hours to respond)
        # 6. Log audit entry

    async def counter_proposal(
        proposal_id: UUID, user_id: UUID, data: CounterProposalSchema
    ) -> Proposal:
        # 1. Validate user is buyer or seller on this proposal
        # 2. Validate current status in [PROPOSAL_SENT, COUNTERED]
        # 3. Check counter round limit (max 5)
        # 4. Create new ProposalVersion (version_number = prev + 1)
        # 5. Compute diff from previous version (JSON diff)
        # 6. Transition to COUNTERED
        # 7. Run AI Negotiation Advisor on new version
        # 8. Notify other party
        # 9. Log audit entry

    async def accept_proposal(proposal_id: UUID, user_id: UUID) -> Proposal:
        # 1. Validate user is the responding party
        # 2. Validate status in [PROPOSAL_SENT, COUNTERED]
        # 3. Transition to ACCEPTED
        # 4. Trigger contract generation (Celery)
        # 5. Notify both parties
        # 6. Log audit entry

    async def reject_proposal(
        proposal_id: UUID, user_id: UUID, reason: str
    ) -> Proposal:
        # 1. Validate
        # 2. Transition to REJECTED
        # 3. Store rejection reason
        # 4. Notify other party
        # 5. Log audit entry

    async def escalate_proposal(
        proposal_id: UUID, user_id: UUID, reason: str
    ) -> Proposal:
        # 1. Validate status in [PROPOSAL_SENT, COUNTERED]
        # 2. Transition to ESCALATED
        # 3. Create escalation record with reason
        # 4. Notify admin + both parties
        # 5. Log audit entry

    def _validate_transition(self, current: str, target: str):
        if target not in self.TRANSITIONS.get(current, []):
            raise InvalidStateTransition(f"Cannot go from {current} to {target}")
```

### Version Diff Computation

```python
def compute_version_diff(prev: ProposalVersion, curr: ProposalVersion) -> dict:
    """Compare two versions and return human-readable diff."""
    diff = {}
    fields = ["price", "timeline_days", "payment_terms",
              "liability_clause", "termination_clause", "special_terms"]

    for field in fields:
        old_val = getattr(prev, field)
        new_val = getattr(curr, field)
        if old_val != new_val:
            diff[field] = {"old": old_val, "new": new_val}

    return diff
```

---

## Module 7 — AI Negotiation Advisor

### Service: `negotiation_advisor.py`

```python
class NegotiationAdvisor:

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4", temperature=0)

    async def analyze_proposal(self, version: ProposalVersion) -> NegotiationAnalysis:
        # 1. Risk Score
        risk = await self._compute_risk_score(version)

        # 2. Margin Score (seller perspective)
        margin = self._compute_margin_score(version)

        # 3. Recommendation
        recommendation = self._generate_recommendation(risk, margin)

        return NegotiationAnalysis(
            risk_score=risk.score,
            risk_details=risk.details,
            red_flags=risk.red_flags,
            margin_score=margin.percentage,
            margin_assessment=margin.assessment,
            recommendation=recommendation.action,
            suggested_actions=recommendation.suggestions,
            justification=recommendation.justification,
        )

    async def _compute_risk_score(self, version) -> RiskResult:
        prompt = f"""
        Analyze these contract terms for risk to the buyer:

        Price: {version.price}
        Payment Terms: {version.payment_terms}
        Liability Clause: {version.liability_clause}
        Termination Clause: {version.termination_clause}
        Special Terms: {version.special_terms}

        For each clause, rate the risk 1-10 and explain.
        Identify specific red flags with the exact problematic language.

        Return JSON:
        {{
            "clause_scores": {{
                "liability": {{"score": N, "explanation": "..."}},
                "payment": {{"score": N, "explanation": "..."}},
                "termination": {{"score": N, "explanation": "..."}},
                "special": {{"score": N, "explanation": "..."}}
            }},
            "red_flags": [
                {{"clause": "...", "issue": "...", "suggestion": "..."}}
            ],
            "overall_score": N  // 0-100
        }}
        """

        response = await self.llm.ainvoke(prompt)
        return self._parse_risk_response(response)

    def _compute_margin_score(self, version) -> MarginResult:
        service = version.proposal.service
        estimated_cost = service.estimated_cost or (service.base_price * 0.6)
        margin_pct = ((version.price - estimated_cost) / version.price) * 100

        if margin_pct > 30:
            assessment = "highly_profitable"
        elif margin_pct > 15:
            assessment = "acceptable"
        elif margin_pct > 5:
            assessment = "thin_margin"
        else:
            assessment = "below_threshold"

        return MarginResult(percentage=margin_pct, assessment=assessment)

    def _generate_recommendation(self, risk, margin) -> Recommendation:
        if risk.score < 30 and margin.percentage > 15:
            action = "ACCEPT"
            suggestions = []
            justification = ("Low risk profile with acceptable margins. "
                           "Terms are favorable for both parties.")

        elif risk.score > 60 or margin.percentage < 5:
            action = "ESCALATE"
            suggestions = [f.suggestion for f in risk.red_flags]
            justification = ("High risk score or margin below threshold. "
                           "Manual review recommended before proceeding.")

        else:
            action = "NEGOTIATE"
            suggestions = [f.suggestion for f in risk.red_flags]
            if margin.percentage < 15:
                suggestions.append(
                    f"Current margin is {margin.percentage:.1f}%. "
                    f"Consider requesting a price increase."
                )
            justification = ("Moderate risk with room for improvement. "
                           "Targeted counter-terms recommended.")

        return Recommendation(
            action=action,
            suggestions=suggestions,
            justification=justification,
        )
```

---

## Module 8 — Contracts

### Service: `contract_service.py`

```python
class ContractService:

    async def generate_contract(proposal_id: UUID) -> Contract:
        # 1. Fetch accepted proposal with latest version
        # 2. Load contract template (category-specific)
        # 3. Fill template with negotiated terms
        # 4. Generate PDF using PDF-Lib
        # 5. Create Contract record (status=PENDING_SIGNATURE)
        # 6. Create ContractVersion v1.0
        # 7. Notify both parties: "Contract ready for review and signature"
        # 8. Return contract with download URL

    async def initiate_signing(contract_id: UUID, user_id: UUID) -> SigningSession:
        # Option A: DocuSign
        # 1. Create DocuSign envelope
        # 2. Add both parties as signers
        # 3. Send signing emails
        # 4. Return signing URL for in-app redirect

        # Option B: In-App
        # 1. Generate signing token for user
        # 2. Return signing page URL

    async def record_signature(
        contract_id: UUID, user_id: UUID, signature_data: bytes
    ) -> Signature:
        # 1. Validate user is buyer or seller on this contract
        # 2. Store signature (image data or DocuSign ref)
        # 3. Create Signature record
        # 4. Check if BOTH parties have signed
        # 5. If yes:
        #    a. Embed signatures into PDF
        #    b. Compute SHA-256 hash of final PDF
        #    c. Store hash for tamper detection
        #    d. Transition proposal to SIGNED
        #    e. Notify both parties

    async def download_contract(contract_id: UUID, user_id: UUID) -> FileResponse:
        # 1. Validate user has access (buyer, seller, or admin)
        # 2. Return signed PDF file

    async def close_deal(contract_id: UUID) -> Contract:
        # 1. Validate proposal status == SIGNED
        # 2. Transition to CLOSED
        # 3. Prompt both parties for rating/review
        # 4. Update seller average_rating
```

---

## Module 9 — Notifications

### Service: `notification_service.py`

```python
class NotificationService:

    async def create_notification(
        user_id: UUID,
        type: str,        # proposal_received, counter_sent, accepted, etc.
        title: str,
        message: str,
        link: str,         # deep link to relevant page
        priority: str = "normal"
    ) -> Notification:
        # 1. Save to DB
        # 2. Push via WebSocket if user is online
        # 3. If priority == "high": queue email notification

    async def get_notifications(user_id: UUID, unread_only: bool) -> list:
        # Paginated list, newest first

    async def mark_read(notification_id: UUID, user_id: UUID) -> None:
        # Mark single notification as read

    async def mark_all_read(user_id: UUID) -> None:
        # Bulk mark all as read

    async def get_unread_count(user_id: UUID) -> int:
        # For badge counter in navbar
```

### WebSocket Handler

```python
@app.websocket("/ws/notifications")
async def notification_ws(websocket: WebSocket, token: str):
    # 1. Validate JWT from query param
    # 2. Accept connection
    # 3. Register in Redis: ws:{user_id} = connection_id
    # 4. Keep-alive loop with ping/pong
    # 5. On disconnect: remove from Redis
```

---

## Module 10 — Admin

### Service: `admin_service.py`

```python
class AdminService:

    async def get_all_users(filters, pagination) -> PaginatedList:
        # Filter by role, status, search by name/email

    async def toggle_user_status(user_id: UUID, active: bool) -> User:
        # Activate or deactivate a user account

    async def get_escalated_deals() -> list[EscalatedDeal]:
        # All proposals in ESCALATED status, ordered by escalation date
        # Includes full negotiation history

    async def resolve_escalation(
        proposal_id: UUID, admin_id: UUID, resolution: ResolutionSchema
    ) -> Proposal:
        # 1. Admin reviews negotiation history
        # 2. Transition to ACCEPTED or REJECTED based on resolution
        # 3. Add admin resolution notes
        # 4. Notify both parties
        # 5. Log audit entry

    async def get_platform_analytics() -> AnalyticsDashboard:
        # Aggregated metrics:
        # - Total deals: by status, over time
        # - Average deal cycle time (days from proposal to signed)
        # - Revenue volume (sum of accepted deal values)
        # - Top categories by deal volume
        # - AI accuracy: avg confidence scores
        # - User growth: registrations over time
        # - Matching effectiveness: avg composite scores
```

---

## Background Tasks (Celery)

| Task                        | Trigger                         | Queue     |
|-----------------------------|---------------------------------|-----------|
| `generate_embedding`        | Service created/updated         | ai        |
| `run_matching_pipeline`     | Requirement submitted           | ai        |
| `run_negotiation_analysis`  | New proposal version created    | ai        |
| `generate_contract_pdf`     | Proposal accepted               | default   |
| `send_email_notification`   | High-priority notification      | email     |
| `cleanup_expired_tokens`    | Periodic (every 6 hours)        | default   |
| `compute_analytics_snapshot`| Periodic (every 1 hour)         | default   |

### Task Configuration

```python
celery_app.conf.update(
    task_routes={
        "app.tasks.ai.*": {"queue": "ai"},
        "app.tasks.email.*": {"queue": "email"},
        "app.tasks.*": {"queue": "default"},
    },
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    task_soft_time_limit=120,   # 2 min soft limit
    task_time_limit=180,        # 3 min hard limit
)
```

---

## Error Handling Strategy

```python
# Custom exceptions hierarchy
class AppException(Exception):
    status_code: int
    detail: str

class NotFoundError(AppException):       # 404
class ForbiddenError(AppException):      # 403
class InvalidStateTransition(AppException):  # 409
class RateLimitExceeded(AppException):   # 429
class AIServiceError(AppException):      # 502 (upstream LLM failure)
class ValidationError(AppException):     # 422

# Global exception handler in main.py
@app.exception_handler(AppException)
async def app_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.__class__.__name__,
            "detail": exc.detail,
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

---

## Audit Logging

Every state-changing action is logged immutably:

```python
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID, primary_key=True)
    user_id = Column(UUID, ForeignKey("users.id"))
    action = Column(String)          # e.g., "proposal.countered"
    entity_type = Column(String)     # e.g., "proposal"
    entity_id = Column(UUID)
    old_state = Column(String)       # e.g., "PROPOSAL_SENT"
    new_state = Column(String)       # e.g., "COUNTERED"
    metadata = Column(JSONB)         # extra context (diff, reason, etc.)
    ip_address = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
```
