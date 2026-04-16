# B2B Deal Negotiator Agent — Features & Functionalities

## Feature Matrix by Role

| #  | Feature                              | Buyer | Seller | Admin |
|----|--------------------------------------|-------|--------|-------|
| F1 | Conversational AI Requirement Input  | yes   | —      | —     |
| F2 | AI-Powered Service Matching          | yes   | —      | —     |
| F3 | Service Listing Management           | —     | yes    | view  |
| F4 | Proposal Creation & Submission       | yes   | —      | —     |
| F5 | Counter-Proposal Negotiation         | yes   | yes    | —     |
| F6 | AI Negotiation Advisor               | yes   | yes    | —     |
| F7 | Proposal Accept / Reject             | yes   | yes    | force |
| F8 | Deal Escalation                      | yes   | yes    | resolve|
| F9 | Contract Generation (auto)           | —     | —      | auto  |
| F10| Digital Signature                    | yes   | yes    | —     |
| F11| Contract Version History             | yes   | yes    | yes   |
| F12| Real-Time Notifications              | yes   | yes    | yes   |
| F13| Email Notifications                  | yes   | yes    | yes   |
| F14| Dashboard & Analytics                | yes   | yes    | yes   |
| F15| User Profile Management              | yes   | yes    | yes   |
| F16| User Administration                  | —     | —      | yes   |
| F17| Platform Analytics                   | —     | —      | yes   |
| F18| Audit Trail                          | yes   | yes    | yes   |
| F19| Theme Toggle (Light/Dark)            | yes   | yes    | yes   |
| F20| Responsive Design                    | yes   | yes    | yes   |

---

## F1 — Conversational AI Requirement Input

### Description
Buyers describe their service needs in natural language through a chat-like interface.
The AI extracts structured fields, asks clarifying questions, and presents a reviewable
summary.

### Detailed Functionality

1. **Free-text input**: Buyer types requirement in plain English
2. **LLM entity extraction**: GPT-4 extracts 12+ structured fields
   - Category, subcategory, budget range, currency, timeline, geographic constraint,
     quality expectations, compliance requirements, scale, priority
3. **Confidence scoring**: Each extracted field has a 0.0–1.0 confidence score
   - Fields below 0.7 are highlighted as uncertain (amber indicator)
4. **Clarifying questions**: AI generates targeted follow-up questions for ambiguous fields
5. **Multi-turn conversation**: Buyer answers questions, AI refines extraction
6. **Review & edit**: Extracted fields shown in an editable form for manual correction
7. **Submit**: Finalized requirement is saved and triggers the matching pipeline

### Edge Cases Handled
- Empty or too-short input (< 20 chars) → validation error
- Nonsensical input → AI returns low confidence, asks clarifying questions
- Multiple services in one request → AI flags and asks buyer to split
- Missing budget → system marks as "flexible" and uses wider matching range

---

## F2 — AI-Powered Service Matching

### Description
Three-layer matching engine that combines hard filters, semantic similarity, and
multi-factor scoring to rank vendor services against buyer requirements.

### Detailed Functionality

1. **Rule-based filtering** (Layer A)
   - Category exact match
   - Budget range filter (with 10% soft tolerance)
   - Geographic availability match
   - Compliance/certification requirement intersection
   - Active services only
   - Result: ~10–50 candidates

2. **Semantic vector search** (Layer B)
   - Buyer requirement → SBERT embedding (all-MiniLM-L6-v2, 384-dim)
   - Query Pinecone/ChromaDB with candidate ID filter
   - Returns top-K by cosine similarity (0–1)

3. **Multi-factor composite scoring** (Layer C)
   - Price fit (25%): proximity to buyer's budget midpoint
   - Semantic score (35%): cosine similarity from vector search
   - Vendor rating (25%): normalized historical rating
   - Risk index (-15%): penalty for vendor complaint/dispute history
   - Final composite score = weighted sum, ranked descending

4. **Results presentation**
   - Top 10 matches displayed as ranked cards
   - Each card: vendor name, service title, price, rating, composite match %
   - Score breakdown visible on hover/expand
   - Filter sidebar: sort by relevance/price/rating, price range slider
   - "Initiate Proposal" CTA on each card

---

## F3 — Service Listing Management (Seller)

### Description
Sellers create, edit, and manage their service listings with pricing tiers, delivery
details, certifications, and default contract terms.

### Detailed Functionality

1. **Create listing**
   - Title, category (from predefined taxonomy), subcategory
   - Rich-text description (min 100 chars for meaningful embedding)
   - Pricing tiers: 1–3 tiers (e.g., Basic / Standard / Premium)
     - Each tier: name, price, pricing model (fixed/hourly/monthly), included scope
   - Delivery timeline range (min–max days)
   - Geographic availability (multi-select regions)
   - Certifications (multi-select: SOC2, ISO 27001, GDPR, HIPAA, etc.)
   - Default contract terms: liability clause template, termination clause template
   - Portfolio links / case study URLs

2. **Auto-embedding**: On create/update, SBERT embedding is generated asynchronously
   and indexed in the vector DB for semantic search

3. **Edit listing**: All fields editable. Description changes re-trigger embedding

4. **Deactivate/Reactivate**: Soft toggle. Deactivated listings excluded from matching
   but preserved for existing proposals

5. **Service dashboard**: Table of all listings with status, proposal count, views

---

## F4 — Proposal Creation & Submission

### Description
Buyers select a matched service and create a formal proposal with customized terms.

### Detailed Functionality

1. **Auto-populated form**: Pre-filled with service base price, standard timeline,
   and default contract terms from the seller's listing
2. **Editable fields**: Proposed price, timeline, payment terms, liability clause,
   termination clause, special requirements, attachments
3. **Payment terms dropdown**: NET-30, NET-60, milestone-based, upfront
4. **Save as draft**: Buyer can save and return to edit later
5. **Send proposal**: Transitions to PROPOSAL_SENT, creates immutable version v1,
   notifies seller, starts SLA response timer
6. **Attachment support**: Upload supporting documents (RFP, specs)

---

## F5 — Counter-Proposal Negotiation

### Description
Multi-round negotiation where buyer and seller exchange modified terms until agreement.

### Detailed Functionality

1. **Counter form**: Shows current terms vs. proposed changes side-by-side
2. **Field-level diffs**: Changed values highlighted (red for removed, green for added)
3. **Notes field**: Free text to explain/justify changes
4. **Version tracking**: Each counter creates an immutable ProposalVersion
5. **Round limit**: Maximum 5 counter rounds (configurable). After max rounds,
   only accept/reject/escalate actions available
6. **Round indicator**: "Round 3 of 5" shown in UI
7. **Auto AI analysis**: Negotiation Advisor runs on every new version

---

## F6 — AI Negotiation Advisor

### Description
AI module that analyzes each proposal version and provides risk scoring, margin
analysis, and actionable recommendations.

### Detailed Functionality

1. **Risk Score** (0–100)
   - Clause-by-clause analysis: liability, payment, termination, IP, SLA
   - Each clause rated 1–10 by GPT-4 with explanation
   - Overall risk = weighted average
   - Color coding: 0–30 green, 31–60 amber, 61–100 red

2. **Red Flag Detection**
   - Specific problematic clauses identified with exact language cited
   - Each red flag includes: clause reference, issue description, suggested fix
   - Examples: "Unlimited liability", "No termination notice period",
     "Automatic renewal without opt-out"

3. **Profit/Margin Score** (seller perspective)
   - Margin % = (proposed_price - estimated_cost) / proposed_price
   - Assessment: highly profitable (>30%), acceptable (15–30%),
     thin margin (5–15%), below threshold (<5%)

4. **Recommendation Engine**
   - **ACCEPT**: Risk < 30 AND margin > 15% AND no red flags
   - **NEGOTIATE**: Risk 30–60 OR margin 5–15% — includes specific counter-suggestions
   - **ESCALATE**: Risk > 60 OR margin < 5% OR critical red flags

5. **Suggested Actions**: Concrete, actionable counter-terms
   - "Reduce liability exposure by adding a cap at $75,000"
   - "Request milestone-based payment instead of NET-60"
   - "Add 30-day termination notice period"

6. **Side Panel Display**: Always visible alongside proposal detail. Updates
   automatically when viewing different versions.

---

## F7 — Proposal Accept / Reject

### Description
Either party can accept or reject the current terms at any point during negotiation.

### Detailed Functionality

1. **Accept**: Transition to ACCEPTED. Triggers automatic contract generation.
   Both parties notified.
2. **Reject**: Requires a reason (mandatory text field). Deal ends.
   Other party notified with reason.
3. **Admin force-accept/reject**: For escalated deals, admin can override.

---

## F8 — Deal Escalation

### Description
Either party can escalate a deal to platform admin for dispute resolution.

### Detailed Functionality

1. **Escalate action**: Available during PROPOSAL_SENT or COUNTERED states
2. **Reason required**: Free text explaining the dispute
3. **Escalation queue**: Admin sees all escalated deals ordered by urgency
4. **Resolution interface**: Admin reviews full negotiation history, can message
   both parties, suggest modified terms, or force accept/reject
5. **Resolution audit**: All admin actions logged with timestamp and notes

---

## F9 — Automatic Contract Generation

### Description
When a proposal is accepted, the system automatically generates a legally structured
contract document.

### Detailed Functionality

1. **Template selection**: Category-specific contract template loaded
2. **Term injection**: All negotiated terms (price, timeline, clauses) inserted
   into template placeholders
3. **PDF generation**: Uses PDF-Lib to create a professional PDF
4. **Contract versioning**: v1.0 created. Any pre-signing amendments create v1.1, etc.
5. **Review period**: Both parties can review the generated contract before signing
6. **Notification**: Both parties notified that contract is ready for signature

---

## F10 — Digital Signature

### Description
Dual signature flow supporting both in-app and DocuSign integration.

### Detailed Functionality

1. **In-App Signing**
   - Draw signature on canvas (touch/mouse)
   - Or type name → auto-generate signature font
   - Signature embedded in PDF at designated positions
   - SHA-256 hash of final document stored for tamper detection

2. **DocuSign Integration**
   - System creates DocuSign envelope
   - Both parties receive signing email
   - Sign via DocuSign's interface
   - Webhook callback confirms completion
   - Signed document retrieved and stored

3. **Dual-party flow**: Both buyer and seller must sign
4. **Order-independent**: Either party can sign first
5. **Status tracking**: Shows who has/hasn't signed
6. **Both signed → SIGNED status**: Automatic transition, both notified

---

## F11 — Contract Version History

### Description
Complete version trail for every contract with tamper detection.

### Detailed Functionality

1. **Version list**: Every version of the contract (v1.0, v1.1, etc.)
2. **Diff view**: What changed between versions
3. **Download any version**: PDF download for any historical version
4. **Hash verification**: SHA-256 hash stored for signed documents
5. **Negotiation archive**: Full proposal version history linked to contract

---

## F12 — Real-Time Notifications (WebSocket)

### Description
Instant in-app notifications pushed via WebSocket connection.

### Detailed Functionality

1. **Connection**: Authenticated WebSocket on page load
2. **Auto-reconnect**: Exponential backoff on disconnect
3. **Notification types**: proposal_received, counter_sent, accepted, rejected,
   escalated, contract_ready, contract_signed, escalation_resolved
4. **Bell icon badge**: Unread count displayed in navbar
5. **Dropdown panel**: Click bell to see recent notifications
6. **Deep links**: Each notification links to the relevant page
7. **Mark as read**: Click to dismiss, or "Mark all read"

---

## F13 — Email Notifications

### Description
Email notifications for high-priority events and users who are offline.

### Detailed Functionality

1. **Triggered events**: New proposal, counter-proposal, accepted, rejected,
   escalation, contract ready, SLA timer warning
2. **Email templates**: Branded HTML emails with action buttons
3. **Preference control**: Users can toggle email categories on/off
4. **Queued delivery**: Sent via Celery worker to avoid blocking API

---

## F14 — Dashboard & Analytics

### Description
Role-specific dashboards with key metrics and recent activity.

### Buyer Dashboard
- Stat cards: active deals, pending proposals, signed contracts, total saved
- Recent activity feed (last 10 events)
- Active proposals table with status badges
- Deal status distribution pie chart

### Seller Dashboard
- Stat cards: active listings, incoming proposals, signed deals, total revenue
- Proposals requiring action (urgency queue)
- Revenue trend line chart (monthly)
- Rating breakdown

### Admin Dashboard
- Stat cards: total users, active deals, escalated (urgent), platform GMV
- Deals over time area chart
- Deal status donut chart
- Escalation queue with priority ordering
- Top categories bar chart
- Average deal cycle time metric

---

## F15 — User Profile Management

### Description
Users manage their account details and notification preferences.

### Detailed Functionality

1. **Avatar upload**: Image upload with crop/resize
2. **Profile fields**: Name, email, company, industry, bio
3. **Email change**: Triggers re-verification flow
4. **Password change**: Current password required + new password validation
5. **Notification preferences**: Toggle email categories (proposals, contracts,
   escalations, marketing)

---

## F16 — User Administration (Admin)

### Description
Platform admin manages all user accounts.

### Detailed Functionality

1. **User table**: Paginated, searchable, filterable by role and status
2. **User detail**: View full profile, activity history, deal history
3. **Suspend/Activate**: Toggle user account status
4. **Role management**: Promote/demote (future: multi-role)

---

## F17 — Platform Analytics (Admin)

### Description
Comprehensive platform health and business metrics.

### Detailed Functionality

1. **User metrics**: Total users, registrations over time, active vs. inactive
2. **Deal metrics**: Total deals by status, over time, avg cycle time
3. **Financial metrics**: Platform GMV, avg deal size, top categories by value
4. **AI metrics**: Avg extraction confidence, match scores, recommendation distribution
5. **Matching effectiveness**: How often matches lead to proposals, and proposals to deals

---

## F18 — Audit Trail

### Description
Every state-changing action is logged immutably for compliance and traceability.

### Detailed Functionality

1. **Logged events**: User login, proposal created/sent/countered/accepted/rejected/
   escalated, contract generated/signed/closed, admin actions
2. **Log fields**: User, action, entity type/ID, old state, new state, metadata,
   IP address, timestamp
3. **Accessible via**: Proposal history tab, admin audit logs page
4. **Immutable**: Logs are append-only, never modified or deleted
5. **Retention**: Permanent (regulatory compliance)

---

## F19 — Theme System (Light/Dark)

### Description
Global theme toggle with CSS variable-based design token system.

### Detailed Functionality

1. **Default theme**: Dark (Amber Forge palette)
2. **Light theme**: Warm cream/parchment variation
3. **Toggle**: In navbar via toggle switch component
4. **Persistence**: Saved to localStorage, restored on load
5. **Smooth transition**: All color properties animate on switch
6. **All components use CSS variables**: Zero hardcoded colors

---

## F20 — Responsive Design

### Description
Full responsiveness for desktop, tablet, and mobile browsers.

### Detailed Functionality

1. **Breakpoints**: mobile (<640px), tablet (640–1024px), desktop (>1024px)
2. **Sidebar**: Collapsible on mobile (hamburger menu)
3. **Tables**: Horizontal scroll on small screens
4. **Cards**: Stack vertically on mobile, grid on desktop
5. **Chat interface**: Full-screen on mobile
6. **Touch-friendly**: All interactive elements min 44px tap target
