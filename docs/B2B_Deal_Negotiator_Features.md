# B2B Deal Negotiator Agent — Comprehensive Feature Specification

> **Project:** B2B Deal Negotiator Agent  
> **Team:** Arnav Singh · Taniya Sumbul · Yash Tiwari · Priyanshi  
> **Institution:** KIET Group of Institutions, Ghaziabad  
> **Stack:** React.js · FastAPI · PostgreSQL · Pinecone/ChromaDB · LangChain · GPT-4 · SBERT · DocuSign · JWT · Docker

---

## Table of Contents

1. [Authentication & User Management](#1-authentication--user-management)
2. [Role-Based Access Control (RBAC)](#2-role-based-access-control-rbac)
3. [Seller Portal — Service Listing Management](#3-seller-portal--service-listing-management)
4. [Buyer Portal — Conversational Requirement Input](#4-buyer-portal--conversational-requirement-input)
5. [LLM-Based Requirement Extraction Engine](#5-llm-based-requirement-extraction-engine)
6. [Intelligent Matching Engine](#6-intelligent-matching-engine)
7. [Vendor Discovery & Results Page](#7-vendor-discovery--results-page)
8. [Proposal Creation & Management](#8-proposal-creation--management)
9. [Deal Lifecycle State Machine](#9-deal-lifecycle-state-machine)
10. [AI Negotiation Support Module](#10-ai-negotiation-support-module)
11. [Contract Versioning System](#11-contract-versioning-system)
12. [Digital Signature Workflow](#12-digital-signature-workflow)
13. [Audit Trail & History](#13-audit-trail--history)
14. [Notification System](#14-notification-system)
15. [Platform Administrator Dashboard](#15-platform-administrator-dashboard)
16. [Buyer Dashboard](#16-buyer-dashboard)
17. [Seller Dashboard](#17-seller-dashboard)
18. [AI Explainability Layer (XAI)](#18-ai-explainability-layer-xai)
19. [Vendor Reputation & Rating System](#19-vendor-reputation--rating-system)
20. [Search & Filter System](#20-search--filter-system)
21. [Messaging & Communication Module](#21-messaging--communication-module)
22. [Analytics & Reporting Module](#22-analytics--reporting-module)

---

## 1. Authentication & User Management

### 1.1 User Registration

**Description:**  
New users (Buyers and Sellers) can register on the platform by providing their details. Upon successful registration, a verification email is sent to activate the account.

**Fields Required:**
- Full Name
- Email Address
- Password (min 8 chars, must include uppercase, number, special character)
- Role Selection: `Buyer` or `Seller`
- Company Name
- Company Website (optional)
- Phone Number (optional)

**Behavior:**
- Password is hashed using `bcrypt` before storing in PostgreSQL
- A JWT email verification token is generated and emailed to the user
- Account remains in `PENDING_VERIFICATION` state until email is confirmed
- Duplicate email registrations are rejected with a clear error message

**API Endpoint:** `POST /api/auth/register`

---

### 1.2 Email Verification

**Description:**  
After registration, the user receives an email with a verification link. Clicking the link activates the account.

**Behavior:**
- Verification token expires in 24 hours
- On successful verification, account status changes to `ACTIVE`
- User is redirected to login page with a success message
- If token is expired, user can request a new verification email

**API Endpoint:** `GET /api/auth/verify-email?token={token}`

---

### 1.3 Login

**Description:**  
Registered and verified users log in using email and password. On success, a JWT access token and a refresh token are issued.

**Behavior:**
- Access token expires in 15 minutes
- Refresh token expires in 7 days, stored as an HTTP-only cookie
- Failed login attempts are tracked; account is temporarily locked after 5 consecutive failures
- On login, user is redirected to their role-specific dashboard (Buyer Dashboard / Seller Dashboard / Admin Dashboard)

**API Endpoint:** `POST /api/auth/login`

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "Bearer",
  "user": {
    "id": "uuid",
    "name": "John Doe",
    "role": "BUYER",
    "company": "Acme Corp"
  }
}
```

---

### 1.4 Token Refresh

**Description:**  
When the access token expires, the frontend silently calls the refresh endpoint using the HTTP-only refresh token cookie to get a new access token without requiring the user to re-login.

**API Endpoint:** `POST /api/auth/refresh`

---

### 1.5 Logout

**Description:**  
Invalidates the refresh token on the server side (stored in a token blacklist table in PostgreSQL) and clears the HTTP-only cookie.

**API Endpoint:** `POST /api/auth/logout`

---

### 1.6 Forgot Password / Reset Password

**Description:**  
Users who forget their password can request a reset link via email.

**Flow:**
1. User submits their email on the Forgot Password page
2. System generates a password reset token (expires in 1 hour) and emails a reset link
3. User clicks the link, enters new password
4. Old password is replaced, all existing refresh tokens are invalidated (force logout from all devices)

**API Endpoints:**
- `POST /api/auth/forgot-password`
- `POST /api/auth/reset-password`

---

### 1.7 User Profile Management

**Description:**  
Authenticated users can view and update their profile information.

**Editable Fields:**
- Full Name
- Phone Number
- Company Name
- Company Website
- Profile Picture (uploaded to S3/cloud storage, URL stored in DB)
- Company Description (for Sellers — visible on their vendor profile)

**API Endpoint:** `GET /api/users/me` | `PATCH /api/users/me`

---

## 2. Role-Based Access Control (RBAC)

### 2.1 Role Definitions

**Description:**  
The platform has three distinct roles. Each role has access only to its permitted routes and UI components. The backend enforces RBAC on every protected API endpoint via JWT middleware.

| Role | Description | Key Permissions |
|---|---|---|
| `BUYER` | Enterprise or SME looking to procure B2B services | Browse vendors, submit requirements, create proposals, view own deals |
| `SELLER` | Service provider/vendor listing their offerings | Manage service listings, receive and respond to proposals, view own deals |
| `ADMIN` | Platform operator | Full access to all users, deals, listings; dispute management; analytics |

---

### 2.2 Route Protection

**Description:**  
All API routes are protected with JWT authentication middleware. Role-specific routes additionally check that the authenticated user's role matches the required role.

**Implementation:**
- FastAPI `Depends` injection is used to attach `get_current_user` and `require_role(role)` guards to each route
- Unauthorized requests return `401 Unauthorized`
- Forbidden role access returns `403 Forbidden`
- Frontend React Router uses a `ProtectedRoute` component that checks token validity and role before rendering the route

---

### 2.3 Data Scoping

**Description:**  
Even within the same role, users can only access their own data.

**Rules:**
- A Buyer can only see proposals they created
- A Seller can only see proposals directed at their listings
- An Admin can see all records
- All database queries include a `user_id` or `owner_id` filter unless the requester is an Admin

---

## 3. Seller Portal — Service Listing Management

### 3.1 Create Service Listing

**Description:**  
Sellers can create detailed listings for the services they offer. These listings are what buyers will discover through the matching engine. When a listing is created, the service description is automatically embedded using SBERT and indexed in the vector database.

**Fields:**
- Service Title (e.g., "Full-Stack Web Development")
- Service Category (dropdown: IT Services, Marketing, Legal, HR, Logistics, Finance, Design, Consulting, Other)
- Service Sub-Category (dynamic based on category)
- Detailed Description (rich text, min 100 chars — this text is used for semantic embedding)
- Key Deliverables (list of bullet points)
- Pricing Model: `Fixed Price` | `Hourly Rate` | `Monthly Retainer` | `Custom`
- Price Range: Min and Max values with currency
- Timeline Options: e.g., "1–2 weeks", "1 month", "3–6 months"
- Geographic Availability: dropdown of regions/countries or "Global"
- Languages Supported
- Tags / Keywords (comma-separated, for rule-based filtering)
- Availability Status: `Active` | `Paused` | `Archived`

**Behavior:**
- On save, the `service_description` field is sent to the SBERT embedding service
- The generated embedding vector is stored in Pinecone/ChromaDB with the `listing_id` as metadata
- The listing is stored in PostgreSQL with all structured fields
- If the seller later edits the description, the embedding is automatically refreshed via a background Celery task

**API Endpoint:** `POST /api/listings`

---

### 3.2 Edit Service Listing

**Description:**  
Sellers can update any field of an existing listing. If the description is updated, the embedding is re-computed and updated in the vector DB.

**API Endpoint:** `PATCH /api/listings/{listing_id}`

---

### 3.3 Manage Listing Status

**Description:**  
Sellers can toggle a listing between Active, Paused, and Archived states.

- `Active`: Visible in buyer searches and matching results
- `Paused`: Temporarily hidden from matching results (seller is not accepting new proposals)
- `Archived`: Soft-deleted, not visible anywhere but preserved for audit purposes

**API Endpoint:** `PATCH /api/listings/{listing_id}/status`

---

### 3.4 View All Own Listings

**Description:**  
Sellers can view all their listings in a table/card layout with status, number of proposals received, and average rating.

**API Endpoint:** `GET /api/listings/mine`

---

### 3.5 Define Contract Terms Template

**Description:**  
Sellers can optionally define a default contract terms template for each listing. This template is pre-populated when a buyer initiates a proposal for that service. The template includes standard clauses that the seller always wants included.

**Fields:**
- Payment Terms (e.g., "50% upfront, 50% on delivery")
- Liability Cap
- Termination Clause
- Intellectual Property Terms
- Confidentiality Clause
- Dispute Resolution Mechanism

**Behavior:**
- Stored as a structured JSON object in PostgreSQL alongside the listing
- When a proposal is initiated, these terms are pre-filled in the proposal form for buyer review

**API Endpoint:** `POST /api/listings/{listing_id}/contract-template`

---

## 4. Buyer Portal — Conversational Requirement Input

### 4.1 Conversational Requirement Interface

**Description:**  
The buyer's primary entry point for finding services. Instead of filling a form, the buyer types a natural language description of what they need. The interface is designed to feel like a chat — the buyer types their requirement, and the system responds with confirmation of extracted parameters and then surfaces matching vendors.

**UI Behavior:**
- A text area with placeholder: *"Describe what you're looking for — e.g., 'I need a web development team to build a React-based e-commerce portal within 2 months, budget around ₹3–5 lakhs, team should be India-based...'"*
- A "Find Vendors" button triggers the extraction pipeline
- After extraction, the system displays the extracted structured parameters in a visually distinct "confirmation card" for the buyer to review and edit before proceeding to matching
- If extraction confidence is below threshold for any field, those fields are highlighted with a prompt asking the buyer to clarify

**Example Flow:**
```
Buyer Input:
"I need a digital marketing agency to run our LinkedIn and Google Ads campaigns 
for a product launch. Budget is $5,000–$8,000/month. Prefer agencies with 
B2B SaaS experience. Need to start within 2 weeks."

Extracted Output (shown to buyer):
{
  "service_category": "Marketing",
  "service_sub_category": "Digital Marketing / Paid Advertising",
  "budget_min": 5000,
  "budget_max": 8000,
  "budget_currency": "USD",
  "budget_period": "monthly",
  "timeline": "2 weeks to start",
  "geographic_preference": "not specified",
  "quality_keywords": ["B2B SaaS", "LinkedIn Ads", "Google Ads", "product launch"],
  "confidence": 0.92
}
```

---

### 4.2 Requirement Confirmation & Edit

**Description:**  
After extraction, the buyer sees the structured parameters in an editable form. They can correct any misextracted fields before triggering the matching engine. This is a critical UX step to prevent bad matches caused by extraction errors.

**Behavior:**
- Each extracted field is shown with its value and an edit icon
- Buyer can modify any field inline
- Once confirmed, the finalized requirement object is saved and passed to the matching engine
- The requirement is also saved to the buyer's profile history for future reuse

---

### 4.3 Saved Requirements

**Description:**  
Buyers can save their past requirement searches and re-run them at any time to discover newly listed vendors.

**API Endpoint:** `GET /api/requirements` | `POST /api/requirements` | `DELETE /api/requirements/{req_id}`

---

## 5. LLM-Based Requirement Extraction Engine

### 5.1 Extraction Pipeline

**Description:**  
The core AI pipeline that converts a buyer's free-form natural language description into a structured requirement object. This runs on the backend when the buyer submits their input.

**Technology:** LangChain + GPT-4 (via OpenAI API)

**Pipeline Steps:**

**Step 1 — Pre-processing**
- Strip leading/trailing whitespace
- Detect and reject prompt injection attempts (check for known injection patterns before sending to LLM)
- Log the raw input for audit purposes

**Step 2 — LLM Extraction Call**
- A carefully engineered system prompt instructs GPT-4 to act as a structured data extractor
- The buyer's input is passed as the user message
- GPT-4 is instructed to respond only in a defined JSON schema using OpenAI function calling (structured output mode)
- The JSON schema enforces the following fields:

```json
{
  "service_category": "string",
  "service_sub_category": "string | null",
  "budget_min": "number | null",
  "budget_max": "number | null",
  "budget_currency": "string | null",
  "budget_period": "one-time | monthly | hourly | null",
  "timeline": "string | null",
  "geographic_preference": "string | null",
  "quality_keywords": ["string"],
  "special_requirements": "string | null",
  "confidence_scores": {
    "service_category": 0.0–1.0,
    "budget": 0.0–1.0,
    "timeline": 0.0–1.0
  }
}
```

**Step 3 — Confidence Check**
- If any critical field (service_category, budget) has confidence below 0.7, those fields are flagged for buyer clarification
- The frontend highlights low-confidence fields in yellow with a tooltip: "We're not sure about this — please verify"

**Step 4 — Embedding Generation**
- The cleaned buyer requirement text (or a concatenation of key extracted fields) is passed to SBERT to generate a 768-dimensional embedding vector
- This vector is used in the next stage (semantic matching)

**Step 5 — Storage**
- The structured requirement object + raw text + embedding vector are stored in PostgreSQL (structured fields) and ChromaDB/Pinecone (embedding) linked by a `requirement_id`

**API Endpoint:** `POST /api/ai/extract-requirements`

**Expected Accuracy:** >85% on service_category and budget extraction for clear English descriptions

---

### 5.2 Fallback Handling

**Description:**  
If the LLM call fails (timeout, rate limit, API error), the system falls back gracefully.

**Behavior:**
- Retry the LLM call up to 3 times with exponential backoff (1s, 2s, 4s)
- If all retries fail, return a partial extraction result with all fields set to null and a user-facing message: "We had trouble understanding your requirement. Please fill in the details manually." — a manual form is then displayed

---

## 6. Intelligent Matching Engine

### 6.1 Overview

**Description:**  
The matching engine takes the structured requirement object (from the extraction engine) and returns a ranked list of the most relevant service listings. It operates as a 3-layer pipeline: hard filtering → semantic similarity → composite scoring.

**API Endpoint:** `POST /api/matching/find-vendors`

---

### 6.2 Layer 1 — Rule-Based Hard Filtering

**Description:**  
The first layer eliminates all listings that violate hard constraints. Only listings that pass all hard filters proceed to semantic matching.

**Hard Filter Rules:**
- `service_category` must match the extracted category (exact or parent-category match)
- `price_min` of the listing must be ≤ `budget_max` of the buyer requirement (budget compatibility)
- `listing.status` must be `ACTIVE`
- If `geographic_preference` is specified and not "Global", listing's `geographic_availability` must match

**Implementation:**
- Implemented as a PostgreSQL query with WHERE clauses
- Returns a list of `listing_id`s that passed hard filtering (can be hundreds)

---

### 6.3 Layer 2 — Semantic Vector Similarity Search

**Description:**  
From the listings that passed hard filtering, find the ones that are semantically most similar to the buyer's requirement using vector cosine similarity.

**Technology:** Pinecone or ChromaDB

**Process:**
- The buyer requirement embedding (generated in Section 5.1) is used as the query vector
- Query the vector DB with a filter: `listing_id` must be in the set from Layer 1
- Retrieve top-K results (K = 50) sorted by cosine similarity score
- Each result includes: `listing_id`, `cosine_similarity_score` (0.0–1.0)

---

### 6.4 Layer 3 — Multi-Factor Composite Scoring

**Description:**  
The top-K semantically matched listings are scored on multiple dimensions and ranked by a composite score. This is the final ranking that the buyer sees.

**Scoring Formula:**
```
composite_score = (
    w1 * semantic_similarity_score +
    w2 * price_fit_score +
    w3 * vendor_rating_score +
    w4 * (1 - risk_index)
)

Where default weights: w1=0.40, w2=0.25, w3=0.20, w4=0.15
```

**Sub-Score Definitions:**

| Sub-Score | How It's Calculated |
|---|---|
| `semantic_similarity_score` | Cosine similarity from Layer 2, already normalized 0–1 |
| `price_fit_score` | How well the listing price range overlaps with buyer budget. Perfect overlap = 1.0; listing price above budget_max = 0.0 |
| `vendor_rating_score` | Normalized average rating of the seller (0–5 stars normalized to 0–1). New sellers with no ratings receive a neutral score of 0.5 |
| `risk_index` | Pre-computed risk score of the seller's default contract template (see Section 10). Higher risk = lower composite score. New sellers without a template receive 0.5 |

**Output:**
- Top 10–20 listings ranked by composite score
- Each result includes: listing details, seller info, all sub-scores, composite score, and a plain-English explanation string

---

### 6.5 Composite Score Explanation Generation

**Description:**  
For each matched result, a short natural-language explanation is generated to tell the buyer *why* this vendor was matched.

**Technology:** GPT-4 with a simple prompt template

**Example Output:**
> "Strong match: This vendor specializes in B2B SaaS digital marketing (92% semantic match). Their pricing ($4,500–$7,000/month) fits your budget well. They have a 4.6/5 rating based on 12 completed deals."

**Implementation:** A lightweight GPT-4 call with the sub-scores and listing details as context. Since this is called for 10–20 listings, responses should be cached and concise (max 50 words each).

---

## 7. Vendor Discovery & Results Page

### 7.1 Matched Vendor Results Display

**Description:**  
After the matching engine runs, the buyer sees a results page showing the top matched vendors as cards, ranked by composite score.

**Each Vendor Card Shows:**
- Seller Company Name + Logo
- Service Title
- Short description (first 120 chars of listing description)
- Composite Score (displayed as a percentage or star-equivalent)
- Sub-score breakdown (collapsible): Semantic Match %, Price Fit, Vendor Rating, Contract Risk
- Price Range
- Timeline
- Geographic Availability
- Tags
- AI-generated match explanation (from Section 6.5)
- "View Full Profile" button
- "Initiate Proposal" button

---

### 7.2 Vendor Full Profile Page

**Description:**  
A detailed page for a specific vendor's listing, showing all information about the service and the seller.

**Sections:**
- Seller company info (name, description, website, location)
- Full service listing details (deliverables, pricing tiers, terms)
- Seller's ratings and reviews from past deals
- Number of successfully closed deals (from audit history — anonymized)
- Default contract terms preview (buyer can see what they'd be agreeing to)
- "Initiate Proposal" CTA button

**API Endpoint:** `GET /api/listings/{listing_id}` | `GET /api/sellers/{seller_id}/profile`

---

### 7.3 Results Filtering & Sorting

**Description:**  
Buyers can refine the matched results using filters and sort options.

**Filter Options:**
- Price Range slider
- Minimum Vendor Rating (1–5 stars)
- Geographic Region
- Timeline (dropdown)
- Tags (multi-select)

**Sort Options:**
- Best Match (default — by composite score)
- Lowest Price
- Highest Rating
- Most Deals Closed

---

## 8. Proposal Creation & Management

### 8.1 Initiate a Proposal

**Description:**  
A Buyer initiates a proposal by selecting a matched vendor listing and filling out the proposal form. Each proposal is a formal document that kicks off the deal lifecycle.

**Proposal Form Fields:**
- Selected Service (auto-filled from the listing)
- Project Title (buyer gives a name to this engagement)
- Detailed Project Description (what they specifically need from this vendor)
- Proposed Budget (buyer's specific offer — within the listing's price range)
- Proposed Timeline (start date + end date / duration)
- Contract Terms (pre-filled from the seller's default contract template; buyer can propose modifications)
  - Payment Terms
  - Liability Cap
  - Termination Clause
  - IP Terms
  - Confidentiality
  - Dispute Resolution
- Attachments (optional — PDFs, docs, specs)
- Special Notes to Seller

**Behavior:**
- On submission, a new `Proposal` record is created in PostgreSQL with status `DRAFT`
- A new `Contract` record is created, linked to the proposal, storing the proposed terms as a versioned JSON document (Version 1)
- The proposal is not yet sent to the seller — the buyer reviews it first

**API Endpoint:** `POST /api/proposals`

---

### 8.2 Send Proposal to Seller

**Description:**  
After reviewing their draft proposal, the buyer confirms and sends it. This transitions the proposal status from `DRAFT` to `PROPOSAL_SENT` and notifies the seller.

**Behavior:**
- Proposal status updated to `PROPOSAL_SENT`
- Seller receives an email notification: "You have received a new proposal for [Service Title]"
- A new entry is added to the `DealAuditLog` table: `{actor: buyer, action: PROPOSAL_SENT, timestamp: now}`

**API Endpoint:** `POST /api/proposals/{proposal_id}/send`

---

### 8.3 Buyer Views Their Proposals

**Description:**  
Buyers can see all proposals they've created, grouped by status.

**API Endpoint:** `GET /api/proposals/mine`

**Response includes:** Proposal summary, current status, last activity timestamp, seller name

---

### 8.4 Seller Views Received Proposals

**Description:**  
Sellers see all proposals directed at their listings, grouped by status.

**API Endpoint:** `GET /api/proposals/received`

---

### 8.5 Accept Proposal (Seller)

**Description:**  
The seller can accept the proposal as-is. This moves the proposal to `ACCEPTED` status.

**API Endpoint:** `POST /api/proposals/{proposal_id}/accept`

---

### 8.6 Counter-Propose (Seller)

**Description:**  
The seller can propose modified terms instead of accepting outright. They fill out a counter-proposal form with their modified contract terms and a note explaining the changes.

**Behavior:**
- Proposal status changes to `COUNTERED`
- A new Contract Version is created (e.g., Version 2 with seller's changes)
- The original terms (Version 1) are preserved immutably
- Buyer is notified: "Your proposal has received a counter-offer"
- The AI Negotiation Support Module (Section 10) automatically analyzes the counter-proposal and generates a risk score and recommendation for the buyer

**API Endpoint:** `POST /api/proposals/{proposal_id}/counter`

---

### 8.7 Reject Proposal (Seller)

**Description:**  
The seller can decline the proposal with an optional reason.

**Behavior:**
- Status changes to `REJECTED`
- Buyer is notified
- Audit log entry created

**API Endpoint:** `POST /api/proposals/{proposal_id}/reject`

---

### 8.8 Buyer Accepts Counter-Proposal

**Description:**  
After reviewing the seller's counter-proposal and the AI recommendation, the buyer can accept the counter-offer.

**Behavior:**
- Status changes to `ACCEPTED`
- Both parties are notified
- Deal proceeds to digital signing workflow

**API Endpoint:** `POST /api/proposals/{proposal_id}/accept-counter`

---

### 8.9 Buyer Counters Back (Multi-Round Negotiation)

**Description:**  
The buyer can respond to the seller's counter with their own revised terms, creating another round of negotiation. Each round creates a new contract version.

**Behavior:**
- Status returns to `PROPOSAL_SENT` (buyer's updated terms now back with the seller)
- New contract version created
- AI re-analyzes the new terms

**API Endpoint:** `POST /api/proposals/{proposal_id}/buyer-counter`

---

### 8.10 Escalate to Admin

**Description:**  
If buyer and seller cannot reach agreement or a dispute arises, either party can escalate to the platform administrator for manual review.

**Behavior:**
- Status changes to `ESCALATED`
- Admin receives a notification and can view the full deal history, all contract versions, and the audit log
- Admin can post a resolution note visible to both parties

**API Endpoint:** `POST /api/proposals/{proposal_id}/escalate`

---

## 9. Deal Lifecycle State Machine

### 9.1 State Definitions

**Description:**  
Every proposal in the system exists in exactly one state at any time. State transitions are strictly controlled — invalid transitions are rejected by the backend.

| State | Code | Description |
|---|---|---|
| Draft | `DRAFT` | Buyer has created but not yet sent the proposal |
| Proposal Sent | `PROPOSAL_SENT` | Buyer has submitted proposal to seller |
| Countered | `COUNTERED` | Seller has responded with modified terms |
| Accepted | `ACCEPTED` | Both parties have agreed on the current version of terms |
| Rejected | `REJECTED` | Proposal has been declined (terminal state) |
| Escalated | `ESCALATED` | Dispute routed for admin review |
| Signed | `SIGNED` | Both parties have digitally signed the contract |
| Closed | `CLOSED` | Contract execution is complete (terminal state) |

---

### 9.2 Valid State Transitions

```
DRAFT → PROPOSAL_SENT (buyer sends proposal)
PROPOSAL_SENT → COUNTERED (seller counter-proposes)
PROPOSAL_SENT → ACCEPTED (seller accepts)
PROPOSAL_SENT → REJECTED (seller rejects)
COUNTERED → PROPOSAL_SENT (buyer counters back)
COUNTERED → ACCEPTED (buyer accepts counter)
COUNTERED → REJECTED (buyer rejects counter)
COUNTERED → ESCALATED (either party escalates)
PROPOSAL_SENT → ESCALATED (either party escalates)
ACCEPTED → SIGNED (after digital signature workflow completes)
SIGNED → CLOSED (buyer marks contract as fulfilled)
ESCALATED → REJECTED (admin closes as rejected)
ESCALATED → ACCEPTED (admin mediates to agreement)
```

Any other transition attempt returns `400 Bad Request: Invalid state transition`.

---

### 9.3 State Transition Logging

**Description:**  
Every state transition is automatically recorded in the `DealAuditLog` table.

**Log Entry Schema:**
```json
{
  "log_id": "uuid",
  "proposal_id": "uuid",
  "from_state": "PROPOSAL_SENT",
  "to_state": "COUNTERED",
  "actor_id": "uuid",
  "actor_role": "SELLER",
  "timestamp": "ISO 8601 datetime",
  "note": "optional free-text note from the actor"
}
```

---

## 10. AI Negotiation Support Module

### 10.1 Overview

**Description:**  
Every time a new contract version is created (proposal sent, counter-proposal submitted), the AI Negotiation Support Module automatically analyzes the contract terms and produces: a Risk Score, a Profit/Margin Score, and a Recommendation. These are surfaced to the receiving party (buyer or seller, depending on whose turn it is to review) alongside the proposal.

**Trigger:** Automatically invoked as a background task (Celery) whenever a new contract version is saved.

**Technology:** LangChain + GPT-4 for clause analysis, plus rule-based post-processing for score computation.

---

### 10.2 Contract Risk Scoring

**Description:**  
Analyzes each key clause in the contract terms and assigns a risk level. The aggregate produces a Risk Score between 0.0 (no risk) and 1.0 (very high risk).

**Clauses Analyzed:**

| Clause | Risk Signal |
|---|---|
| **Liability Cap** | Cap < 1x contract value = HIGH RISK. Cap = 1–2x = MEDIUM. Cap > 2x or uncapped = LOW |
| **Payment Terms** | >50% upfront demanded by seller = HIGH RISK for buyer. Milestone-based = LOW |
| **Termination Clause** | Less than 14 days notice = HIGH RISK. No-cause termination without penalty = LOW |
| **IP Ownership** | IP retained by seller = HIGH RISK for buyer. Full IP transfer to buyer = LOW |
| **Confidentiality** | No NDA clause = HIGH RISK. Strong mutual NDA = LOW |
| **Dispute Resolution** | Arbitration with high costs = MEDIUM. Standard court jurisdiction = LOW |

**Risk Score Formula:**
```
risk_score = weighted_average(clause_risk_levels)
Where: LIABILITY(0.30) + PAYMENT(0.25) + TERMINATION(0.20) + IP(0.15) + CONFIDENTIALITY(0.10)
```

**Output:**
```json
{
  "overall_risk_score": 0.65,
  "risk_level": "HIGH",
  "clause_breakdown": {
    "liability": {"risk": "HIGH", "reason": "Liability cap is only $500, far below the $5,000 contract value"},
    "payment_terms": {"risk": "MEDIUM", "reason": "70% upfront payment required"},
    "termination": {"risk": "LOW", "reason": "30-day notice period with clear terms"},
    "ip_ownership": {"risk": "HIGH", "reason": "Seller retains all IP rights"},
    "confidentiality": {"risk": "LOW", "reason": "Mutual NDA with 2-year duration"}
  }
}
```

---

### 10.3 Profit / Margin Score

**Description:**  
Estimates the financial attractiveness of the deal from the buyer's perspective. Compares the proposed price against the buyer's stated budget and against the market benchmark for this service category.

**Computation:**
- `budget_utilization` = `proposed_price / buyer_budget_max` → lower is better (buyer gets it under budget)
- `market_comparison` = comparison against average price for this service category/sub-category in the platform's historical deal data (or a seeded benchmark table)
- `margin_score` = 1.0 - normalized budget_utilization (higher score = better deal for buyer)

**Output:**
```json
{
  "margin_score": 0.78,
  "proposed_price": 4500,
  "buyer_budget_max": 8000,
  "market_avg_price": 5200,
  "assessment": "Good deal — proposed price is 13% below market average for this category"
}
```

---

### 10.4 Negotiation Recommendation

**Description:**  
Combines the Risk Score and Margin Score to produce one of three recommendations: **ACCEPT**, **NEGOTIATE**, or **ESCALATE**.

**Decision Logic:**
```
IF risk_score < 0.35 AND margin_score > 0.60:
    recommendation = "ACCEPT"
    
ELIF risk_score > 0.70 OR (risk_score > 0.50 AND margin_score < 0.30):
    recommendation = "ESCALATE"
    
ELSE:
    recommendation = "NEGOTIATE"
```

**Justification Generation:**
GPT-4 generates a 2–4 sentence plain-English justification explaining the recommendation, referencing the specific clauses and scores.

**Example Output:**
> "**Recommendation: NEGOTIATE** — While the pricing is fair (18% below market), the contract carries elevated risk. The liability cap of $500 is critically low relative to your $4,500 investment, and the seller retains all intellectual property. We recommend negotiating the liability cap upward to at least $9,000 and requesting IP transfer to your company."

---

### 10.5 Displaying AI Analysis to Users

**Description:**  
The AI analysis is shown to the reviewing party in a dedicated "AI Analysis" panel next to the proposal terms. It is clearly labeled as "AI-generated advisory — not legal advice."

**UI Components:**
- Risk Score gauge (0–10 scale, color-coded: green/yellow/red)
- Margin Score gauge
- Recommendation badge (green ACCEPT / yellow NEGOTIATE / red ESCALATE)
- Expandable clause-by-clause risk breakdown
- AI Justification text
- Disclaimer: *"This analysis is for informational purposes only and does not constitute legal or financial advice. Consult a qualified professional for binding decisions."*

---

## 11. Contract Versioning System

### 11.1 Immutable Contract Versions

**Description:**  
Every time terms are proposed or counter-proposed, a new contract version is created. No version is ever deleted or modified. This ensures a complete, immutable history of all negotiation positions.

**Data Schema:**
```json
{
  "contract_version_id": "uuid",
  "proposal_id": "uuid",
  "version_number": 1,
  "created_by_id": "uuid",
  "created_by_role": "BUYER",
  "created_at": "ISO 8601",
  "terms": {
    "payment_terms": "50% upfront, 50% on delivery",
    "liability_cap": 10000,
    "termination_notice_days": 30,
    "ip_ownership": "BUYER",
    "confidentiality_duration_years": 2,
    "dispute_resolution": "Arbitration under ICC rules",
    "additional_clauses": "..."
  },
  "ai_analysis": { ... },
  "status": "SUPERSEDED | CURRENT | ACCEPTED | REJECTED"
}
```

**API Endpoint:** `GET /api/proposals/{proposal_id}/versions`

---

### 11.2 Version Diff View

**Description:**  
When a new counter-proposal comes in, the UI shows a side-by-side diff of the previous version vs. the new version. Changed clauses are highlighted so the reviewing party can immediately see what was modified.

**Implementation:**
- Backend computes a JSON diff between `version[n-1].terms` and `version[n].terms`
- Frontend renders the diff with green (added/increased buyer-favorable) and red (changed buyer-unfavorable) highlighting

---

## 12. Digital Signature Workflow

### 12.1 Trigger Signing Workflow

**Description:**  
When a proposal reaches the `ACCEPTED` state, the platform automatically initiates the digital signature workflow. Both buyer and seller must sign the finalized contract document.

**Process:**

**Step 1 — Contract Document Generation**
- The system generates a PDF of the accepted contract terms (using PDF-Lib or WeasyPrint in the backend)
- The PDF includes: deal title, both parties' names and companies, all agreed terms, date, and signature placeholders

**Step 2 — DocuSign Envelope Creation**
- The generated PDF is sent to DocuSign API to create an "envelope"
- Signature and date fields are programmatically placed on the document
- Both buyer and seller email addresses are added as signers with defined signing order (buyer first, then seller)

**Step 3 — Email Notifications**
- DocuSign sends signing request emails to both parties
- The platform also sends its own notification: "Your contract is ready for signature"

**Step 4 — Signature Tracking**
- The platform polls the DocuSign API (or uses a webhook) to track signing status
- When both parties have signed, DocuSign returns the signed PDF
- The signed PDF is stored in the platform's cloud storage (S3)
- Proposal status is updated to `SIGNED`
- Both parties can download the signed PDF from their dashboards

**API Endpoints:**
- `POST /api/proposals/{proposal_id}/initiate-signing`
- `GET /api/proposals/{proposal_id}/signing-status`
- DocuSign Webhook: `POST /api/webhooks/docusign`

---

### 12.2 Signed Contract Download

**Description:**  
After signing, both parties can download the signed PDF contract at any time from the deal detail page.

**API Endpoint:** `GET /api/proposals/{proposal_id}/contract/download`

---

## 13. Audit Trail & History

### 13.1 Deal Audit Log

**Description:**  
Every action taken on a proposal is recorded in an append-only audit log. This log is immutable — records are never updated or deleted.

**Events Logged:**
- Proposal created
- Proposal sent
- Proposal viewed by seller (with timestamp)
- Counter-proposal submitted (with version number)
- AI analysis generated (with scores)
- Proposal accepted / rejected
- Escalation triggered (with reason)
- Signing workflow initiated
- Document signed by buyer
- Document signed by seller
- Deal closed

**API Endpoint:** `GET /api/proposals/{proposal_id}/audit-log`

**Access Control:** Buyer and Seller can only see logs for their own deals. Admin can see all logs.

---

### 13.2 Full Deal Timeline View

**Description:**  
A visual timeline UI component on the deal detail page showing all events in chronological order — who did what, when, with notes.

---

## 14. Notification System

### 14.1 Email Notifications

**Description:**  
The platform sends transactional email notifications for all key deal lifecycle events. Emails are sent via an Email API (SendGrid / AWS SES).

**Email Templates (one per trigger event):**

| Trigger | Recipient | Subject |
|---|---|---|
| New proposal received | Seller | "New proposal: [Project Title]" |
| Counter-proposal received | Buyer | "Counter-offer on your proposal: [Project Title]" |
| Proposal accepted | Both | "Deal accepted: [Project Title]" |
| Proposal rejected | Buyer | "Your proposal was declined: [Project Title]" |
| Deal escalated | Admin + Both | "Dispute escalated: [Project Title]" |
| Contract ready for signing | Both | "Sign your contract: [Project Title]" |
| Contract fully signed | Both | "Contract signed — [Project Title]" |
| Deal closed | Both | "Deal closed: [Project Title]" |

---

### 14.2 In-App Notification Center

**Description:**  
A bell icon in the top navigation bar shows unread in-app notifications. Clicking a notification navigates to the relevant proposal.

**Data Schema:**
```json
{
  "notification_id": "uuid",
  "user_id": "uuid",
  "type": "NEW_PROPOSAL | COUNTER_PROPOSAL | ACCEPTED | REJECTED | ...",
  "message": "You received a counter-offer on 'Website Redesign Project'",
  "related_proposal_id": "uuid",
  "is_read": false,
  "created_at": "ISO 8601"
}
```

**API Endpoints:**
- `GET /api/notifications` (paginated, unread first)
- `PATCH /api/notifications/{id}/read`
- `PATCH /api/notifications/read-all`

---

## 15. Platform Administrator Dashboard

### 15.1 User Management

**Description:**  
Admin can view all registered users, search by name/email/role, activate/deactivate accounts, and view any user's profile.

**API Endpoint:** `GET /api/admin/users` | `PATCH /api/admin/users/{user_id}/status`

---

### 15.2 Listing Moderation

**Description:**  
Admin can review all service listings, flag inappropriate content, and force-archive listings that violate platform policies.

**API Endpoint:** `GET /api/admin/listings` | `PATCH /api/admin/listings/{listing_id}/moderate`

---

### 15.3 Dispute Resolution (Escalated Deals)

**Description:**  
Admin sees a dedicated queue of all escalated deals. For each escalated deal, admin can view the full proposal history, all contract versions, the AI analysis, and the audit log. Admin posts a resolution decision with notes, which is emailed to both parties.

**API Endpoint:** `GET /api/admin/escalations` | `POST /api/admin/escalations/{proposal_id}/resolve`

---

### 15.4 Platform Analytics Overview

**Description:**  
A high-level dashboard showing platform health metrics.

**Metrics Displayed:**
- Total registered users (Buyers / Sellers breakdown)
- Total active listings
- Total proposals created (this week / month / all time)
- Deals by status (pie chart)
- Average deal cycle time (Draft → Signed)
- Top service categories by deal volume
- Most active buyers and sellers

---

## 16. Buyer Dashboard

### 16.1 Overview Panel

**Description:**  
The Buyer's home dashboard showing a summary of their activity.

**Widgets:**
- Active deals count (with status breakdown)
- Recent proposals (last 5, with status badges)
- Saved requirements
- Quick action: "Find New Vendors" button
- Notifications preview (last 3 unread)

---

### 16.2 My Deals View

**Description:**  
A full list of all proposals the buyer has initiated, with filtering by status and search by project title.

**Each row shows:** Project title, Seller name, Current status, Last activity, AI Risk badge, Actions (View / Withdraw)

---

### 16.3 Deal Detail Page (Buyer View)

**Description:**  
Full detail view of a single proposal. Includes:
- Current status + status timeline
- Contract Terms (current version, with version history accessible)
- AI Analysis Panel (risk score, margin score, recommendation, clause breakdown)
- Version diff view (if a counter-proposal was received)
- Action buttons based on current state (Accept Counter / Counter Back / Reject / Escalate)
- Audit trail timeline
- Download signed contract (if SIGNED)

---

## 17. Seller Dashboard

### 17.1 Overview Panel

**Description:**  
Seller's home dashboard.

**Widgets:**
- My Listings (active count, paused count)
- Incoming proposals count (unread count highlighted)
- Active negotiations count
- Successfully closed deals count
- Recent activity feed

---

### 17.2 My Listings Management

**Description:**  
Table view of all the seller's listings with quick actions to edit, pause, archive, or view received proposals per listing.

---

### 17.3 Incoming Proposals View

**Description:**  
All proposals received, sorted by most recent. Unread proposals are highlighted.

---

### 17.4 Deal Detail Page (Seller View)

**Description:**  
Full detail view of a proposal from the seller's perspective. Includes:
- Buyer's project description and requirements
- Current proposed contract terms
- AI Analysis of the proposed terms (from the seller's perspective — risk that the buyer's terms pose to the seller)
- Action buttons: Accept / Counter-Propose / Reject / Escalate
- Negotiation history and audit trail

---

## 18. AI Explainability Layer (XAI)

### 18.1 Match Score Breakdown

**Description:**  
On the vendor results page and on the deal detail page, every AI-generated score includes a visual breakdown explaining exactly what contributed to that score and why.

**Components:**
- Bar chart showing the contribution of each sub-score to the composite match score
- Hover tooltip on each bar explaining the metric
- Plain-English summary: "This vendor scored 91% mainly because their service description closely matches your requirement for B2B SaaS marketing, and their pricing is well within your budget."

---

### 18.2 Clause-Level Risk Explanations

**Description:**  
In the AI Negotiation Analysis panel, each risky clause is flagged with a specific, plain-English explanation of *why* it is risky and *what the buyer should ask to change*.

**Format:**
```
⚠️ Liability Cap — HIGH RISK
   Current: "Liability is capped at $500"
   Why it's risky: This cap is 0.01x the contract value of $4,500. If the vendor 
   fails to deliver, your maximum compensation is only $500.
   What to negotiate: Request a liability cap of at least 1x the contract value ($4,500).
```

---

### 18.3 Recommendation Justification

**Description:**  
The ACCEPT / NEGOTIATE / ESCALATE recommendation always includes a 2–4 sentence GPT-4 generated justification citing specific scores and clauses. The user can expand to see the full reasoning.

---

## 19. Vendor Reputation & Rating System

### 19.1 Post-Deal Rating

**Description:**  
After a deal reaches the `CLOSED` state, both buyer and seller are prompted to rate each other. Ratings are used in future matching composite scores.

**Rating Components (Buyer rates Seller):**
- Overall Satisfaction (1–5 stars)
- Quality of Deliverables (1–5 stars)
- Communication (1–5 stars)
- Adherence to Timeline (1–5 stars)
- Written Review (optional, max 500 chars)

**Behavior:**
- Ratings are only enabled after the deal is CLOSED
- Each party can rate only once per deal
- Ratings are averaged into the seller's `average_rating` field in PostgreSQL
- The embedding of the written review is also stored for future sentiment analysis

**API Endpoint:** `POST /api/deals/{proposal_id}/rate`

---

### 19.2 Rating Display

**Description:**  
Seller ratings are publicly visible on their vendor profile and vendor cards in search results. Individual reviews (without reviewer identity — anonymized) are shown on the vendor full profile page.

---

### 19.3 Rating Integration in Matching

**Description:**  
The `vendor_rating_score` used in the composite scoring formula (Section 6.4) is derived from the seller's average rating. Ratings are re-computed after every new review and the listing's score in the vector DB metadata is updated.

---

## 20. Search & Filter System

### 20.1 Direct Vendor Search

**Description:**  
In addition to AI-powered matching via natural language input, buyers can also directly search for vendors using a keyword search bar. This is useful for buyers who already know what they're looking for and don't need the conversational extraction flow.

**Behavior:**
- Keyword is embedded using SBERT and a vector similarity search is run
- Results are filtered and ranked (same Layer 2 + Layer 3 pipeline, but without the rule-based hard filter step — broader results)
- Results shown as vendor cards (same UI as matching results)

**API Endpoint:** `GET /api/search?q={keyword}&category={cat}&min_price={p}&max_price={p}&rating={r}`

---

### 20.2 Browse by Category

**Description:**  
A category browser page showing all service categories with the count of active listings in each. Buyers can browse all listings in a category without needing to use the AI interface.

**API Endpoint:** `GET /api/categories` | `GET /api/listings?category={cat}`

---

## 21. Messaging & Communication Module

### 21.1 In-Platform Deal Messaging

**Description:**  
Buyers and sellers can exchange messages within the context of a specific deal/proposal. This keeps all deal-related communication in one place rather than scattered across email.

**Features:**
- Each proposal has its own message thread
- Messages are timestamped and attributed to sender (name + role)
- Sellers and buyers can attach files (PDFs, images) to messages
- New message triggers an in-app notification and an email notification to the other party

**Data Schema:**
```json
{
  "message_id": "uuid",
  "proposal_id": "uuid",
  "sender_id": "uuid",
  "sender_role": "BUYER | SELLER",
  "content": "string",
  "attachments": ["s3_url"],
  "sent_at": "ISO 8601",
  "is_read_by_recipient": false
}
```

**API Endpoints:**
- `GET /api/proposals/{proposal_id}/messages`
- `POST /api/proposals/{proposal_id}/messages`

---

## 22. Analytics & Reporting Module

### 22.1 Buyer Analytics

**Description:**  
Buyers can view analytics about their procurement activity.

**Metrics:**
- Total spend across closed deals (sum of accepted proposal values)
- Average deal cycle time (from DRAFT to SIGNED)
- Number of deals by status (pie chart)
- Most used service categories
- Average AI risk score of accepted contracts (trend over time — are they improving their deal quality?)

**API Endpoint:** `GET /api/analytics/buyer`

---

### 22.2 Seller Analytics

**Description:**  
Sellers can view analytics about their listing performance and deal pipeline.

**Metrics:**
- Total proposals received per listing
- Proposal win rate (Signed / Total Sent)
- Average time to respond to proposals
- Revenue from closed deals (sum of signed deal values)
- Average buyer rating received
- Most commonly flagged risk clauses in rejected proposals (tells seller what's driving rejection)

**API Endpoint:** `GET /api/analytics/seller`

---

### 22.3 Matching Quality Feedback Loop

**Description:**  
Buyers can give a thumbs-up or thumbs-down on individual vendor match results. This feedback is logged and can be used to fine-tune the composite scoring weights over time.

**Behavior:**
- Thumbs-up on a match logs a positive signal: this query + this listing pair was relevant
- Thumbs-down logs a negative signal
- Feedback is stored in a `MatchFeedback` table: `{requirement_id, listing_id, feedback: positive/negative, timestamp}`
- In a future iteration, these signals can be used to optimize the scoring weights (w1, w2, w3, w4) via a simple gradient-based method

**API Endpoint:** `POST /api/matching/feedback`

---

## Appendix: Technology Stack Summary

| Layer | Technology |
|---|---|
| Frontend | React.js + Tailwind CSS |
| Backend API | FastAPI (Python) |
| Relational Database | PostgreSQL + SQLAlchemy ORM |
| Vector Database | Pinecone or ChromaDB |
| LLM | OpenAI GPT-4 via API |
| Embedding Model | SBERT (SentenceTransformers) |
| AI Orchestration | LangChain |
| Async Task Queue | Celery + Redis |
| Authentication | JWT (access + refresh tokens) |
| Digital Signature | DocuSign API |
| Email | SendGrid or AWS SES |
| File Storage | AWS S3 or equivalent |
| Containerization | Docker + Docker Compose |
| Deployment | AWS EC2 / Render / Railway |
| Version Control | Git + GitHub |

---

## Appendix: Database Tables Summary

| Table | Purpose |
|---|---|
| `users` | All registered users with role, status, profile |
| `listings` | Seller service listings with all fields |
| `listing_contract_templates` | Default contract term templates per listing |
| `requirements` | Saved buyer requirement objects (structured + raw text) |
| `proposals` | All proposals with current status |
| `contract_versions` | Immutable contract terms per negotiation round |
| `ai_analysis_results` | Stored AI risk/margin/recommendation outputs per version |
| `deal_audit_logs` | Append-only log of all deal state transitions |
| `messages` | In-platform deal messages |
| `notifications` | In-app notification records |
| `ratings` | Post-deal ratings and reviews |
| `match_feedback` | Buyer thumbs-up/down on matching results |
| `token_blacklist` | Invalidated JWT refresh tokens |
