# B2B Deal Negotiator Agent — System Workflow

## Overview

The platform operates as a 5-stage pipeline that takes a buyer from a raw natural-language
requirement all the way to a digitally signed contract. Three user roles interact with
the system at different points: **Buyer**, **Seller (Admin)**, and **Platform Administrator**.

---

## Stage 0 — Onboarding & Authentication

### 0.1 Registration

```
User lands on /register
  ├─ Selects role: Buyer | Seller
  ├─ Fills: name, email, company name, industry, password
  ├─ Backend hashes password (bcrypt), creates User record
  ├─ Sends email verification link (JWT token in URL)
  └─ User verifies email → account activated
```

### 0.2 Login

```
User lands on /login
  ├─ Submits email + password
  ├─ Backend validates credentials
  ├─ Issues JWT access token (15 min) + refresh token (7 days)
  ├─ Stores refresh token in httpOnly cookie
  └─ Redirects to role-specific dashboard
```

### 0.3 Role-Based Routing

| Role       | Dashboard Route      | Primary Actions                              |
|------------|----------------------|----------------------------------------------|
| Buyer      | `/buyer/dashboard`   | Search services, manage proposals, contracts |
| Seller     | `/seller/dashboard`  | List services, respond to proposals          |
| Admin      | `/admin/dashboard`   | Manage users, monitor deals, resolve disputes|

---

## Stage 1 — Requirement Extraction (Buyer)

This is the conversational AI entry point. The buyer describes what they need in
plain English; the system extracts structured fields using an LLM prompt chain.

### 1.1 Conversational Flow

```
Buyer opens /buyer/new-requirement
  │
  ├─ Step 1: Free-text input
  │   "I need a cloud migration service for 200 VMs,
  │    budget around $50k, must be completed in 3 months,
  │    provider should be in North America."
  │
  ├─ Step 2: LLM Prompt Chain (backend)
  │   ┌─────────────────────────────────────────────────────┐
  │   │  Prompt 1 — Entity Extraction                      │
  │   │  Extract: category, subcategory, scope/scale,      │
  │   │  budget_min, budget_max, currency, timeline,       │
  │   │  geographic_constraint, quality_expectations,      │
  │   │  compliance_requirements, priority                 │
  │   │                                                     │
  │   │  Prompt 2 — Clarification Check                    │
  │   │  If any critical field is ambiguous or missing,    │
  │   │  generate a clarifying question for the buyer.     │
  │   │  e.g. "Is the $50k budget per-VM or total?"        │
  │   │                                                     │
  │   │  Prompt 3 — Structured Output                      │
  │   │  Return final JSON with confidence scores per      │
  │   │  field. Mark low-confidence fields for review.     │
  │   └─────────────────────────────────────────────────────┘
  │
  ├─ Step 3: Review & Confirm
  │   UI shows extracted fields in an editable form.
  │   Buyer can override any AI-extracted value.
  │   Low-confidence fields are highlighted in amber.
  │
  └─ Step 4: Submit Requirement
      Backend saves RequirementProfile to PostgreSQL.
      Triggers async matching pipeline (Stage 2).
```

### 1.2 Requirement Profile Schema (what gets saved)

| Field                    | Type       | Example                          |
|--------------------------|------------|----------------------------------|
| id                       | UUID       | auto-generated                   |
| buyer_id                 | FK → User  | ref                              |
| raw_text                 | text       | original input                   |
| category                 | string     | "Cloud Services"                 |
| subcategory              | string     | "Cloud Migration"                |
| budget_min               | decimal    | 40000                            |
| budget_max               | decimal    | 55000                            |
| currency                 | string     | "USD"                            |
| timeline_days            | integer    | 90                               |
| geographic_constraint    | string     | "North America"                  |
| quality_expectations     | text       | "ISO 27001, 99.9% uptime SLA"   |
| compliance_requirements  | text[]     | ["SOC2", "GDPR"]                 |
| scale_description        | text       | "200 virtual machines"           |
| priority                 | enum       | high / medium / low              |
| confidence_scores        | jsonb      | {"category": 0.95, "budget": 0.8}|
| status                   | enum       | draft / submitted / matched      |
| created_at               | timestamp  |                                  |
| updated_at               | timestamp  |                                  |

---

## Stage 2 — Intelligent Matching

Once a requirement is submitted, the matching engine runs asynchronously and produces
a ranked list of vendor services.

### 2.1 Layer A — Rule-Based Filtering

```
Input: RequirementProfile
  │
  ├─ Filter 1: Category match
  │   Service.category == Requirement.category
  │
  ├─ Filter 2: Budget range
  │   Service.base_price <= Requirement.budget_max
  │   (soft filter — allow 10% overshoot for high-quality vendors)
  │
  ├─ Filter 3: Geographic availability
  │   Service.regions CONTAINS Requirement.geographic_constraint
  │
  ├─ Filter 4: Compliance
  │   Service.certifications ⊇ Requirement.compliance_requirements
  │
  └─ Output: Filtered candidate set (typically 10–50 services)
```

### 2.2 Layer B — Semantic Vector Search

```
Input: Filtered candidates + Requirement embedding
  │
  ├─ Embed buyer requirement text using SBERT
  │   model: all-MiniLM-L6-v2 (384-dim)
  │
  ├─ Query vector DB (Pinecone/ChromaDB)
  │   namespace: "services"
  │   filter: IDs from Layer A output
  │   top_k: 20
  │
  └─ Output: Ranked by cosine similarity score (0–1)
```

### 2.3 Layer C — Multi-Factor Composite Scoring

```
For each candidate service:
  │
  ├─ price_fit (0–1)
  │   = 1 - |service_price - budget_midpoint| / budget_range
  │   Penalize prices far from buyer's sweet spot
  │
  ├─ semantic_score (0–1)
  │   = cosine similarity from Layer B
  │
  ├─ vendor_rating (0–1)
  │   = average_rating / 5.0
  │   From historical deal ratings
  │
  ├─ risk_index (0–1, lower = better)
  │   = f(vendor complaint rate, contract dispute history,
  │       delivery delay rate)
  │
  └─ COMPOSITE SCORE
      = w1 * price_fit
      + w2 * semantic_score
      + w3 * vendor_rating
      - w4 * risk_index

      Default weights: w1=0.25, w2=0.35, w3=0.25, w4=0.15
```

### 2.4 Results Presentation

```
Buyer sees /buyer/matches/:requirementId
  │
  ├─ Ranked list of top 10 services
  │   Each card shows:
  │   ├─ Vendor name, logo, rating (stars)
  │   ├─ Service title + short description
  │   ├─ Base price + pricing model (fixed/hourly/monthly)
  │   ├─ Composite score (displayed as percentage match)
  │   ├─ Score breakdown (hover tooltip):
  │   │   price_fit, semantic, rating, risk
  │   └─ "View Details" / "Initiate Proposal" buttons
  │
  └─ Filters sidebar:
      Sort by: relevance / price / rating
      Filter by: price range, rating, response time
```

---

## Stage 3 — Proposal & Deal Lifecycle

### 3.1 Proposal Creation (Buyer)

```
Buyer clicks "Initiate Proposal" on a matched service
  │
  ├─ Auto-populated proposal form:
  │   ├─ Service reference (linked)
  │   ├─ Buyer requirements summary
  │   ├─ Proposed price (editable, default = service base price)
  │   ├─ Proposed timeline
  │   ├─ Payment terms (dropdown: NET-30, NET-60, milestone-based)
  │   ├─ Liability clauses (template + editable)
  │   ├─ Termination conditions (template + editable)
  │   ├─ Special requirements (free text)
  │   └─ Attachments (optional files)
  │
  ├─ "Save as Draft" — status: DRAFT
  └─ "Send Proposal" — status: PROPOSAL_SENT
      ├─ Creates immutable proposal record (version 1)
      ├─ Sends notification to seller (in-app + email)
      └─ Starts deal timer (SLA: seller must respond within X days)
```

### 3.2 Deal Lifecycle State Machine

```
                        ┌──────────────────────────────────────────┐
                        │                                          │
   ┌─────────┐    ┌─────┴──────┐    ┌───────────┐    ┌──────────┐ │
   │  DRAFT   │───▶│ PROPOSAL   │───▶│ COUNTERED │───▶│ ACCEPTED │ │
   │          │    │   SENT     │    │           │    │          │ │
   └─────────┘    └─────┬──────┘    └─────┬─────┘    └────┬─────┘ │
                        │                 │                │       │
                        │                 │    ┌───────────┘       │
                        │                 │    │                   │
                   ┌────▼────┐       ┌────▼────▼┐          ┌──────▼──┐    ┌────────┐
                   │REJECTED │       │ESCALATED │          │ SIGNED  │───▶│ CLOSED │
                   │         │       │          │          │         │    │        │
                   └─────────┘       └──────────┘          └─────────┘    └────────┘
```

### 3.3 State Transition Rules

| From           | To            | Actor           | Action                            |
|----------------|---------------|-----------------|-----------------------------------|
| DRAFT          | PROPOSAL_SENT | Buyer           | Submits proposal                  |
| PROPOSAL_SENT  | COUNTERED     | Seller          | Modifies terms, sends counter     |
| PROPOSAL_SENT  | ACCEPTED      | Seller          | Accepts as-is                     |
| PROPOSAL_SENT  | REJECTED      | Seller          | Declines proposal                 |
| COUNTERED      | COUNTERED     | Buyer or Seller | Sends another counter (max 5 rounds) |
| COUNTERED      | ACCEPTED      | Buyer or Seller | Accepts current terms             |
| COUNTERED      | REJECTED      | Buyer or Seller | Declines                          |
| COUNTERED      | ESCALATED     | Buyer or Seller | Flags for platform admin review   |
| PROPOSAL_SENT  | ESCALATED     | Buyer or Seller | Flags dispute                     |
| ACCEPTED       | SIGNED        | Both parties    | Both digitally sign               |
| ESCALATED      | ACCEPTED      | Admin           | Admin resolves, parties agree     |
| ESCALATED      | REJECTED      | Admin           | Admin closes dispute              |
| SIGNED         | CLOSED        | System          | Contract execution complete       |

### 3.4 Counter-Proposal Flow (negotiation rounds)

```
Round 1: Buyer sends proposal (v1) → status: PROPOSAL_SENT
Round 2: Seller counters (v2) → status: COUNTERED
  │ Seller modifies: price, timeline, payment terms, clauses
  │ System creates new proposal version (immutable)
  │ AI Negotiation module runs (Stage 4) on v2
  │
Round 3: Buyer counters (v3) → status: COUNTERED
  │ Same process, new version
  │
Round N: Either party accepts or rejects
  │ Max negotiation rounds: 5 (configurable)
  │ After max rounds → auto-escalate option shown
```

### 3.5 Versioning & Audit Trail

Every proposal version is stored immutably:

| Field               | Description                                    |
|---------------------|------------------------------------------------|
| proposal_id         | Parent proposal reference                      |
| version_number      | 1, 2, 3...                                     |
| proposed_by         | buyer_id or seller_id                          |
| price               | Proposed price at this version                 |
| timeline_days       | Proposed timeline                              |
| payment_terms       | Payment structure                              |
| liability_clause    | Full text                                      |
| termination_clause  | Full text                                      |
| special_terms       | Any additional terms                           |
| ai_risk_score       | Computed by Stage 4                            |
| ai_recommendation   | accept / negotiate / escalate                  |
| created_at          | Timestamp                                      |
| diff_from_previous  | JSON diff showing what changed                 |

---

## Stage 4 — AI Negotiation Support

Runs automatically on every new proposal version.

### 4.1 Risk Score Computation

```
Input: Proposal version (latest)
  │
  ├─ LLM Clause Analysis
  │   Prompt: "Analyze the following contract clauses for risk.
  │            Rate each on a 1-10 scale. Identify red flags."
  │
  │   Analyzed clauses:
  │   ├─ Liability: unlimited liability? one-sided indemnity?
  │   ├─ Payment: unfavorable terms? no milestone protection?
  │   ├─ Termination: termination-for-convenience too broad?
  │   ├─ IP ownership: unclear IP transfer?
  │   └─ SLA penalties: excessive penalty clauses?
  │
  ├─ Risk Score = weighted average of clause scores (0–100)
  │   0–30: Low risk (green)
  │   31–60: Medium risk (amber)
  │   61–100: High risk (red)
  │
  └─ Red Flags List
      Specific clauses flagged with explanations:
      "Liability clause imposes unlimited liability on buyer
       with no cap. Recommend adding a liability cap of 2x
       contract value."
```

### 4.2 Profit / Margin Score

```
For the SELLER side:
  margin = (proposed_price - estimated_cost) / proposed_price * 100

  Score interpretation:
  ├─ > 30% margin → Highly profitable
  ├─ 15-30% → Acceptable
  ├─ 5-15% → Thin margin, consider negotiating
  └─ < 5% → Below threshold, recommend rejecting

For the BUYER side:
  value_score = composite_match_score * (budget_max - proposed_price) / budget_max
  Higher = more value for money
```

### 4.3 AI Recommendation Engine

```
Input: risk_score + margin_score + deal_context
  │
  ├─ ACCEPT recommendation when:
  │   risk_score < 30 AND margin_score > 15%
  │   AND no red-flag clauses
  │
  ├─ NEGOTIATE recommendation when:
  │   risk_score 30–60 OR margin_score 5–15%
  │   Includes: suggested counter-terms
  │   "Consider proposing NET-30 instead of NET-60 payment"
  │   "Request liability cap at 1.5x contract value"
  │
  └─ ESCALATE recommendation when:
      risk_score > 60 OR margin_score < 5%
      OR red-flag clauses detected
      "Multiple high-risk clauses detected. Recommend
       platform admin review before proceeding."
```

### 4.4 Recommendation Display

```
On the proposal detail page, a side panel shows:
  ┌─────────────────────────────────────────┐
  │  AI NEGOTIATION ADVISOR                 │
  │─────────────────────────────────────────│
  │  Risk Score: 42/100 (Medium) ██████░░░  │
  │  Margin Score: 22% (Acceptable)         │
  │                                         │
  │  Recommendation: NEGOTIATE              │
  │                                         │
  │  Suggested Actions:                     │
  │  • Reduce liability exposure by adding  │
  │    a cap at $75,000                     │
  │  • Request milestone-based payment      │
  │    instead of NET-60                    │
  │  • SLA penalty clause is reasonable     │
  │                                         │
  │  Red Flags:                             │
  │  ⚠ Unlimited liability (clause 4.2)    │
  │  ⚠ No termination notice period        │
  └─────────────────────────────────────────┘
```

---

## Stage 5 — Contract Finalization

### 5.1 Contract Generation

```
Proposal reaches ACCEPTED status
  │
  ├─ System generates contract document
  │   ├─ Pulls final proposal terms (last accepted version)
  │   ├─ Applies contract template (legal boilerplate)
  │   ├─ Inserts negotiated terms into template
  │   ├─ Generates PDF using PDF-Lib
  │   └─ Assigns contract version 1.0
  │
  ├─ Both parties review final contract
  │   ├─ Buyer confirms
  │   └─ Seller confirms
  │
  └─ Status → ready for signature
```

### 5.2 Digital Signature Flow

```
Contract ready for signature
  │
  ├─ Option A: DocuSign Integration
  │   ├─ System creates DocuSign envelope
  │   ├─ Sends signature requests to both parties
  │   ├─ Parties sign via DocuSign
  │   ├─ Webhook callback confirms completion
  │   └─ Signed PDF stored in system
  │
  ├─ Option B: In-App Signature (PDF-Lib)
  │   ├─ Each party draws/types signature
  │   ├─ Signature embedded in PDF
  │   ├─ Hash of signed document computed (SHA-256)
  │   └─ Hash stored for tamper detection
  │
  ├─ Both signatures received → status: SIGNED
  │
  └─ Contract execution begins → eventually status: CLOSED
```

### 5.3 Post-Signing

```
After SIGNED status:
  ├─ Contract stored with full version history
  ├─ Negotiation audit trail archived
  ├─ Both parties can download signed PDF
  ├─ Deal marked CLOSED when service delivery is confirmed
  ├─ Rating/review prompt sent to both parties
  └─ Analytics updated (deal value, cycle time, etc.)
```

---

## Cross-Cutting Workflows

### Notification System

| Event                    | Channels          | Recipient          |
|--------------------------|-------------------|--------------------|
| New proposal received    | In-app + Email    | Seller             |
| Counter-proposal sent    | In-app + Email    | Other party        |
| Proposal accepted        | In-app + Email    | Both parties       |
| Proposal rejected        | In-app + Email    | Other party        |
| Deal escalated           | In-app + Email    | Admin + Both       |
| Contract ready to sign   | In-app + Email    | Both parties       |
| Contract signed          | In-app + Email    | Both parties       |
| SLA response timer near  | In-app            | Responding party   |

### Platform Admin Workflow

```
Admin dashboard shows:
  ├─ All escalated deals (priority queue)
  ├─ User management (ban, verify, role change)
  ├─ Platform analytics (deals/day, avg cycle time, revenue)
  ├─ System health (API latency, AI model metrics)
  │
  Escalation resolution:
  ├─ Admin reviews full negotiation history
  ├─ Can message both parties
  ├─ Can suggest modified terms
  ├─ Can force-accept or force-reject
  └─ Resolution logged in audit trail
```

### Seller Service Listing Workflow

```
Seller navigates to /seller/services/new
  │
  ├─ Fills service listing form:
  │   ├─ Title, category, subcategory
  │   ├─ Detailed description (rich text)
  │   ├─ Base price + pricing model
  │   ├─ Pricing tiers (basic/standard/premium)
  │   ├─ Delivery timeline range
  │   ├─ Service regions / geographic availability
  │   ├─ Certifications / compliance
  │   ├─ Portfolio / case studies (links)
  │   └─ Default contract terms template
  │
  ├─ On save:
  │   ├─ Record saved to PostgreSQL
  │   ├─ SBERT embedding generated from description
  │   ├─ Embedding indexed in vector DB
  │   └─ Service becomes searchable
  │
  └─ Seller can edit/deactivate listings anytime
```
