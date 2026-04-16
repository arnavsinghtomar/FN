# B2B Deal Negotiator Agent — Workflow Improvements & Recommendations

## Overview

This document proposes changes and enhancements to the workflow described in the
synopsis. Each recommendation identifies a gap in the current design, explains
the impact, and provides a concrete implementation path.

---

## 1. Add a "Saved / Shortlisted" Stage Before Proposal

### Problem
The current flow goes directly from match results to proposal creation. Buyers
often want to compare multiple vendors before committing to a formal proposal.
There's no way to bookmark services for later.

### Recommendation
Add a **shortlist/favorites** feature between matching and proposal creation.

```
Current:   Match Results → Create Proposal
Improved:  Match Results → Shortlist → Compare → Create Proposal
```

### Implementation
- Add a "Save to Shortlist" button on each match result card
- Create `/buyer/shortlist` page showing saved services in a comparison table
- Side-by-side comparison: price, rating, timeline, certifications, scores
- "Create Proposal" CTA available from the comparison view
- DB: `shortlisted_services` table (buyer_id, service_id, added_at, notes)

### Impact
- Reduces premature proposals (less noise for sellers)
- Better buyer decision-making with direct comparison
- Analytics insight: which services get shortlisted but not proposed

---

## 2. Add a Seller "Interested / Decline" Pre-Response Step

### Problem
Currently, when a buyer sends a proposal, the seller's only options are to accept,
reject, counter, or escalate. For high-volume sellers, they may receive many proposals
and need a way to quickly indicate interest without committing to a full response.

### Recommendation
Add an **INTERESTED** status after PROPOSAL_SENT. Seller can quickly signal interest
(which resets the SLA timer) or decline (soft reject without closing the door).

```
Current:   PROPOSAL_SENT → COUNTERED / ACCEPTED / REJECTED
Improved:  PROPOSAL_SENT → INTERESTED → COUNTERED / ACCEPTED / REJECTED
                          → DECLINED (soft, buyer can re-propose)
```

### Implementation
- New states: `INTERESTED` (seller acknowledges, buys time), `DECLINED` (soft no)
- INTERESTED resets the SLA response timer and notifies the buyer
- DECLINED lets the buyer modify and re-send (unlike hard REJECTED)
- Seller's inbox shows "New" vs "Reviewed" indicators

### Impact
- Reduces SLA pressure on sellers
- Gives buyers signal that their proposal was seen
- DECLINED creates a re-engagement opportunity instead of a dead end

---

## 3. Implement a Multi-Service RFQ (Request for Quote) Flow

### Problem
Buyers may need the same type of service from multiple vendors simultaneously
(e.g., get 3 quotes for cloud migration). The current flow only supports
one-to-one proposal creation.

### Recommendation
Allow buyers to send an **RFQ to multiple sellers** from match results.

```
Current:   1 match → 1 proposal
Improved:  Select 3-5 matches → Send RFQ to all → Receive multiple responses
           → Compare → Select winner → Create formal proposal
```

### Implementation
- Checkbox selection on match results (max 5)
- "Request Quotes" action sends a standardized RFQ to all selected sellers
- RFQ includes: requirement summary, desired price range, timeline
- Sellers respond with their quote (price, terms, availability)
- Buyer sees all quotes in a comparison table
- Buyer selects one and converts the quote into a formal proposal
- DB: `rfq` table, `rfq_responses` table

### Impact
- Closer to real-world B2B procurement (competitive bidding)
- Sellers compete, potentially better deals for buyers
- More data points for platform analytics

---

## 4. Add Smart Notification Digest (Batch Emails)

### Problem
The current design sends individual emails for every event. For active users,
this creates email fatigue and increases the chance notifications are ignored.

### Recommendation
Implement **notification batching** with configurable digest frequency.

```
Current:   Every event → immediate email
Improved:  User chooses: Instant | Hourly Digest | Daily Digest | Off
```

### Implementation
- Add `email_frequency` preference: instant / hourly / daily / off
- Celery Beat periodic task: every hour, query pending notifications per user
- Group notifications by type, render into a single digest email
- "Instant" notifications (e.g., proposal accepted) bypass the digest
- Priority levels: critical (always instant), normal (respects preference)

### Impact
- Reduces email noise, increases engagement with emails that are sent
- Users retain control over their communication preferences
- Lower email costs (fewer individual sends)

---

## 5. Add AI-Suggested Counter-Terms in the Counter Form

### Problem
The AI Negotiation Advisor shows suggestions in a side panel, but the user must
manually type the counter-terms. This creates friction, especially for contract
clauses which are long text.

### Recommendation
Add **"Apply AI Suggestion"** buttons that auto-fill counter-proposal fields.

```
Current:   AI panel shows "Add liability cap at $75k" → user manually types
Improved:  AI panel shows "Add liability cap at $75k" → [Apply] → clause updated
```

### Implementation
- Each AI suggestion includes a `field` target and `suggested_value`
- "Apply" button next to each suggestion pre-fills the corresponding form field
- For clause text: AI generates the exact replacement text with diff highlighting
- User can still edit after applying (it's a pre-fill, not a commit)

### Impact
- Dramatically reduces counter-proposal friction
- Higher adoption of AI recommendations
- Faster negotiation cycles

---

## 6. Add Negotiation Templates / Playbooks

### Problem
Experienced sellers develop negotiation strategies (e.g., "always counter 10% above
initial ask, never accept NET-60"). The current system has no way to encode these
patterns.

### Recommendation
Allow sellers to create **negotiation playbooks** — reusable rule sets that
auto-suggest counter-terms based on incoming proposals.

```
Playbook: "Standard Cloud Services"
  Rules:
  - If proposed_price < base_price * 0.85 → auto-counter at base_price * 0.95
  - If payment_terms == NET-60 → counter with NET-30
  - If no liability cap → add cap at 2x contract value
  - If timeline < min_timeline → counter with min_timeline + 15 days
```

### Implementation
- `/seller/playbooks` management page
- Rule builder UI: condition (field + operator + value) → action (set field to value)
- Playbooks linked to service categories
- When counter form opens, applicable playbook auto-fills suggested values
- Seller can accept, modify, or ignore the auto-fill

### Impact
- Consistency in seller responses
- Faster seller response times (less manual work per proposal)
- Scalable for high-volume sellers

---

## 7. Add Post-Deal Rating & Review System

### Problem
The synopsis mentions updating seller ratings after deal closure but doesn't detail
the rating system. Without a structured review, ratings lack context and trust.

### Recommendation
Implement a **dual-sided review system** after deal closure.

```
After CLOSED status:
  ├─ Buyer reviews seller: rating (1-5) + text review
  │   Dimensions: quality, communication, timeliness, value
  ├─ Seller reviews buyer: rating (1-5) + text review
  │   Dimensions: clarity of requirements, payment reliability, communication
  └─ Reviews visible after both parties submit (or after 7-day grace period)
```

### Implementation
- `reviews` table: reviewer_id, reviewee_id, proposal_id, overall_rating,
  dimension_scores (jsonb), text, created_at
- Review prompt sent via notification + email after deal closure
- 7-day window to submit review
- Reviews visible only after both submit (prevents retaliation bias)
- Or after 7 days (in case one party doesn't review)
- Average rating computed from dimension scores

### Impact
- Builds marketplace trust
- Higher-quality vendors surface in matching (via vendor_rating scorer)
- Accountability for both parties

---

## 8. Add Deal SLA Timer with Reminders

### Problem
The synopsis mentions SLA timers for seller response but doesn't define reminder
logic or consequences for timeout.

### Recommendation
Implement a **tiered reminder system** with clear timeout consequences.

```
Proposal sent → SLA timer starts (default: 72 hours)
  ├─ 24h remaining: In-app + email reminder to responding party
  ├─ 12h remaining: Urgent notification
  ├─ Timer expired: Auto-options presented to sender
  │   ├─ Extend timer (add 48h, max 2 extensions)
  │   ├─ Withdraw proposal (return to DRAFT, can re-send)
  │   └─ Escalate to admin
  └─ Seller response resets/stops the timer
```

### Implementation
- `sla_deadline` field on proposals
- Celery Beat checks every 15 minutes for approaching deadlines
- Reminder notifications at 24h and 12h marks
- After expiry: buyer sees action modal with extend/withdraw/escalate options
- Analytics: avg response time per seller (affects risk_index scoring)

### Impact
- Prevents proposals from languishing indefinitely
- Creates accountability for timely responses
- Response time data improves matching quality

---

## 9. Add Bulk Service Import for Sellers

### Problem
Sellers with many services must create listings one by one through the form.
Enterprise sellers may have 50+ services to onboard.

### Recommendation
Add **CSV/Excel bulk import** for service listings.

```
Seller uploads CSV:
  title, category, subcategory, description, base_price, pricing_model,
  timeline_min, timeline_max, regions, certifications

System:
  ├─ Validates each row
  ├─ Shows preview with error highlighting
  ├─ Bulk-creates services on confirm
  └─ Queues embedding generation for all new services
```

### Implementation
- Upload endpoint: `POST /services/bulk-import` (multipart form)
- CSV parser with validation (report row-level errors)
- Preview page showing valid rows + flagged errors
- Confirm button triggers bulk creation
- Celery task processes embeddings in batch

### Impact
- Enterprise seller onboarding from hours to minutes
- Lower barrier to entry for the marketplace

---

## 10. Add Contract Amendment Workflow (Post-Signing)

### Problem
The current flow ends at CLOSED. Real B2B contracts often need amendments during
execution (scope change, timeline extension, price adjustment).

### Recommendation
Add a **contract amendment flow** that creates a new version of a signed contract.

```
SIGNED/CLOSED contract
  ├─ Either party requests amendment
  ├─ Amendment proposal (like a mini-negotiation)
  │   ├─ Shows original terms vs. proposed changes
  │   ├─ AI risk analysis on the amendment
  │   └─ Other party accepts/rejects/counters
  ├─ On accept: new contract version generated
  ├─ Both parties re-sign the amendment
  └─ Contract version incremented (v1.0 → v2.0)
```

### Implementation
- "Request Amendment" button on signed contracts
- Amendment form: select which fields to change + justification
- Lightweight negotiation (max 3 rounds)
- New contract version with amendment section highlighted
- All prior versions preserved in history

### Impact
- Covers the full contract lifecycle (not just negotiation)
- Reduces need for off-platform communication
- Maintains audit trail for amendments

---

## 11. Add Vendor Verification / Trust Badges

### Problem
Any seller can register and list services. Buyers have no way to distinguish
verified/trusted vendors from new/unverified ones.

### Recommendation
Add a **vendor verification system** with trust tiers.

```
Trust Tiers:
  🔵 New — just registered, no deals completed
  🟢 Verified — email + company verified, completed 3+ deals
  ⭐ Trusted — 10+ deals, 4.5+ rating, admin-verified credentials
  💎 Premium — manual admin review, background check, priority listing
```

### Implementation
- Auto-promotion: system checks deal count + rating on each deal closure
- Admin verification: manual review for Trusted/Premium tiers
- Trust badge displayed on: service listings, match results, proposals
- Filter option in matching: "Verified vendors only"
- Premium vendors get priority in matching (small score boost)

### Impact
- Increases buyer confidence
- Incentivizes sellers to maintain quality
- Premium tier could be a monetization path

---

## 12. Add Smart Search for Buyers (Beyond AI Chat)

### Problem
The conversational AI intake works for detailed requirements but is overkill for
buyers who know exactly what category they want. There's no direct search/browse.

### Recommendation
Add a **dual entry point**: AI chat for complex needs + direct search/browse for
simple lookups.

```
Buyer entry points:
  ├─ AI Chat (existing) — "I need help figuring out what I need"
  └─ Direct Search (new) — "I know I want cloud migration services"
      ├─ Category browse (tree view)
      ├─ Search bar with autocomplete
      ├─ Filter by price, rating, region, certifications
      └─ Results link to the same match/proposal flow
```

### Implementation
- `/buyer/browse` page with category tree + search
- Search uses full-text PostgreSQL search + vector similarity hybrid
- Autocomplete powered by category + service title index
- Results page reuses match result card component
- "Get AI Recommendations" CTA for users who want the full pipeline

### Impact
- Lowers barrier for buyers who know what they want
- Faster time-to-proposal for simple needs
- Captures both "I'm exploring" and "I know what I need" user intents

---

## Priority Matrix

| # | Improvement                       | Impact | Effort | Priority |
|---|-----------------------------------|--------|--------|----------|
| 5 | AI auto-fill counter-terms        | High   | Low    | P0       |
| 8 | SLA timer with reminders          | High   | Low    | P0       |
| 1 | Shortlist / Compare               | High   | Medium | P1       |
| 7 | Rating & review system            | High   | Medium | P1       |
| 12| Direct search/browse              | High   | Medium | P1       |
| 4 | Notification digest               | Medium | Low    | P1       |
| 11| Vendor verification badges        | High   | Medium | P1       |
| 2 | Interested / Decline pre-response | Medium | Low    | P2       |
| 3 | Multi-service RFQ                 | High   | High   | P2       |
| 6 | Negotiation playbooks             | Medium | High   | P2       |
| 9 | Bulk service import               | Medium | Medium | P2       |
| 10| Post-signing amendments           | Medium | High   | P3       |

**Recommended implementation order**: P0 items first (quick wins, high impact),
then P1 items in the order listed, then P2/P3 as time allows.
