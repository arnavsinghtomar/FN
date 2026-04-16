# B2B Deal Negotiator Agent — Screens & Pages

## Route Map

```
/                           → Landing page (public)
/login                      → Login
/register                   → Register (role selection)
/verify-email/:token        → Email verification

/buyer/
  dashboard                 → Buyer dashboard
  new-requirement           → AI conversational requirement intake
  requirements              → All requirements list
  requirements/:id          → Requirement detail
  matches/:requirementId    → Match results for a requirement
  proposals                 → All proposals list
  proposals/:id             → Proposal detail + negotiation
  proposals/:id/counter     → Counter-proposal form
  contracts                 → All contracts list
  contracts/:id             → Contract detail + signing
  profile                   → Buyer profile settings
  notifications             → Notification center

/seller/
  dashboard                 → Seller dashboard
  services                  → All service listings
  services/new              → Create new service
  services/:id/edit         → Edit service listing
  proposals                 → Incoming proposals inbox
  proposals/:id             → Proposal detail + respond
  proposals/:id/counter     → Counter-proposal form
  contracts                 → All contracts list
  contracts/:id             → Contract detail + signing
  profile                   → Seller profile settings
  notifications             → Notification center

/admin/
  dashboard                 → Admin analytics dashboard
  users                     → User management table
  users/:id                 → User detail
  escalations               → Escalated deals queue
  escalations/:id           → Escalation detail + resolution
  deals                     → All platform deals overview
  analytics                 → Detailed analytics
  notifications             → Admin notifications
```

---

## Public Pages

### 1. Landing Page (`/`)

```
┌────────────────────────────────────────────────────────┐
│  [Navbar]  Logo          [Login]  [Get Started]        │
├────────────────────────────────────────────────────────┤
│                                                        │
│          AI-Powered B2B Service                        │
│          Marketplace                                   │
│                                                        │
│   Find, negotiate, and close B2B service deals         │
│   with intelligent automation.                         │
│                                                        │
│   [I'm a Buyer]         [I'm a Seller]                │
│                                                        │
├────────────────────────────────────────────────────────┤
│  HOW IT WORKS                                          │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐   │
│  │ Tell │  │ Get  │  │ Send │  │  AI  │  │ Sign │   │
│  │ Us   │→ │Matches│→│Prop. │→ │Advise│→ │Deal  │   │
│  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘   │
│                                                        │
├────────────────────────────────────────────────────────┤
│  KEY FEATURES                                          │
│  [AI Matching]  [Smart Negotiation]  [Digital Sign]    │
│                                                        │
├────────────────────────────────────────────────────────┤
│  TRUSTED BY 500+ BUSINESSES                           │
│  [Logos / Testimonials]                                │
│                                                        │
├────────────────────────────────────────────────────────┤
│  [Footer]  Links  |  Contact  |  Privacy  |  Terms    │
└────────────────────────────────────────────────────────┘
```

### 2. Login Page (`/login`)

```
┌────────────────────────────────────────────────────────┐
│                                                        │
│              ┌─────────────────────────┐               │
│              │   GLASS CARD             │               │
│              │                         │               │
│              │   Welcome Back          │               │
│              │                         │               │
│              │   [Email input       ]  │               │
│              │   [Password input    ]  │               │
│              │                         │               │
│              │   [Forgot password?  ]  │               │
│              │                         │               │
│              │   [   Log In         ]  │               │
│              │                         │               │
│              │   ─── or ───            │               │
│              │   Don't have an account?│               │
│              │   [Register]            │               │
│              └─────────────────────────┘               │
│                                                        │
└────────────────────────────────────────────────────────┘
```

### 3. Register Page (`/register`)

```
┌─────────────────────────────────────────────────────┐
│              ┌─────────────────────────┐            │
│              │   Create Account        │            │
│              │                         │            │
│              │   I am a:               │            │
│              │   [◉ Buyer] [◯ Seller]  │            │
│              │                         │            │
│              │   [Full Name         ]  │            │
│              │   [Email             ]  │            │
│              │   [Company Name      ]  │            │
│              │   [Industry ▼        ]  │            │
│              │   [Password          ]  │            │
│              │   [Confirm Password  ]  │            │
│              │                         │            │
│              │   Password strength:    │            │
│              │   ████████░░ Strong     │            │
│              │                         │            │
│              │   [   Create Account ]  │            │
│              │                         │            │
│              │   Already registered?   │            │
│              │   [Log in]              │            │
│              └─────────────────────────┘            │
└─────────────────────────────────────────────────────┘
```

---

## Buyer Screens

### 4. Buyer Dashboard (`/buyer/dashboard`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Dashboard                          [🔔 3] [Avatar]  │
│            │───────────────────────────────────────────────────────│
│  Dashboard │                                                      │
│  New Req.  │  Welcome back, Angad                                │
│  Requir.   │                                                      │
│  Proposals │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐│
│  Contracts │  │ Active   │ │ Pending  │ │ Signed   │ │ Total   ││
│  Profile   │  │ Deals    │ │ Proposals│ │ Contracts│ │ Saved   ││
│            │  │   5      │ │   3      │ │   12     │ │  $240k  ││
│            │  └──────────┘ └──────────┘ └──────────┘ └─────────┘│
│            │                                                      │
│            │  RECENT ACTIVITY                                     │
│            │  ┌──────────────────────────────────────────────────┐│
│            │  │ ● Seller countered your proposal for Cloud...   ││
│            │  │   2 hours ago                         [View →]  ││
│            │  │ ● New matches found for "IT Security Audit"     ││
│            │  │   5 hours ago                         [View →]  ││
│            │  │ ● Contract signed: Marketing Analytics          ││
│            │  │   1 day ago                          [View →]   ││
│            │  └──────────────────────────────────────────────────┘│
│            │                                                      │
│            │  ACTIVE PROPOSALS           DEAL PROGRESS            │
│            │  ┌────────────────┐        ┌────────────────┐       │
│            │  │ [Table of      │        │ [Pie chart:    │       │
│            │  │  active        │        │  Draft: 2      │       │
│            │  │  proposals     │        │  Sent: 3       │       │
│            │  │  with status   │        │  Countered: 1  │       │
│            │  │  badges]       │        │  Accepted: 5]  │       │
│            │  └────────────────┘        └────────────────┘       │
└────────────┴──────────────────────────────────────────────────────┘
```

### 5. New Requirement — AI Chat (`/buyer/new-requirement`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  New Requirement                                     │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  ┌──────────────────────────────────────────────┐    │
│            │  │  AI ASSISTANT                                │    │
│            │  │                                              │    │
│            │  │  🤖 Hello! Tell me about the B2B service    │    │
│            │  │     you're looking for. Describe your needs  │    │
│            │  │     in as much detail as possible.           │    │
│            │  │                                              │    │
│            │  │  👤 I need a cloud migration service for     │    │
│            │  │     200 VMs, budget around $50k, must be     │    │
│            │  │     completed in 3 months, provider in       │    │
│            │  │     North America.                           │    │
│            │  │                                              │    │
│            │  │  🤖 Great! I've extracted the following.     │    │
│            │  │     Let me confirm a few things:             │    │
│            │  │                                              │    │
│            │  │     • Is the $50k budget the total or        │    │
│            │  │       per-VM cost?                           │    │
│            │  │     • Do you need any specific compliance    │    │
│            │  │       (SOC2, ISO 27001)?                     │    │
│            │  │                                              │    │
│            │  │  👤 Total budget. Yes, SOC2 is required.    │    │
│            │  │                                              │    │
│            │  │  🤖 Perfect. Here's what I've extracted:     │    │
│            │  │     [EXTRACTED FIELDS CARD]                  │    │
│            │  │                                              │    │
│            │  │  ┌──────────────────────────────────────┐   │    │
│            │  │  │ Category: Cloud Services     ✅ 0.95 │   │    │
│            │  │  │ Subcategory: Cloud Migration ✅ 0.92 │   │    │
│            │  │  │ Budget: $40k - $55k          ✅ 0.88 │   │    │
│            │  │  │ Timeline: 90 days            ✅ 0.90 │   │    │
│            │  │  │ Region: North America        ✅ 0.95 │   │    │
│            │  │  │ Compliance: SOC2             ✅ 0.85 │   │    │
│            │  │  │ Scale: 200 VMs               ✅ 0.93 │   │    │
│            │  │  │ Priority: High               ⚠ 0.72  │   │    │
│            │  │  └──────────────────────────────────────┘   │    │
│            │  │                                              │    │
│            │  │  [Edit Fields]     [Find Matches →]         │    │
│            │  │                                              │    │
│            │  ├──────────────────────────────────────────────┤    │
│            │  │  [Type your message...              ] [Send] │    │
│            │  └──────────────────────────────────────────────┘    │
│            │                                                      │
└────────────┴──────────────────────────────────────────────────────┘
```

### 6. Match Results (`/buyer/matches/:requirementId`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Matches for "Cloud Migration"                       │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  ┌─ Filters ──────┐  ┌─ Results ────────────────┐   │
│            │  │                 │  │                          │   │
│            │  │ Sort by:        │  │ 10 matches found         │   │
│            │  │ [Relevance ▼]   │  │                          │   │
│            │  │                 │  │ ┌────────────────────┐   │   │
│            │  │ Price Range:    │  │ │ ★ 92% MATCH        │   │   │
│            │  │ [$10k]─[$80k]   │  │ │                    │   │   │
│            │  │                 │  │ │ CloudScale Inc.    │   │   │
│            │  │ Rating:         │  │ │ Enterprise Cloud   │   │   │
│            │  │ ★★★★☆ & up     │  │ │ Migration Service  │   │   │
│            │  │                 │  │ │                    │   │   │
│            │  │ Response Time:  │  │ │ $45,000 · Fixed    │   │   │
│            │  │ [< 48h]        │  │ │ ★★★★★ (4.8)       │   │   │
│            │  │                 │  │ │ SOC2 · ISO27001   │   │   │
│            │  │                 │  │ │                    │   │   │
│            │  │                 │  │ │ Score breakdown:   │   │   │
│            │  │                 │  │ │ Price ████░ 82%    │   │   │
│            │  │                 │  │ │ Semantic █████ 96% │   │   │
│            │  │                 │  │ │ Rating █████ 96%   │   │   │
│            │  │                 │  │ │ Risk ████░ Low     │   │   │
│            │  │                 │  │ │                    │   │   │
│            │  │                 │  │ │ [Details] [Propose]│   │   │
│            │  │                 │  │ └────────────────────┘   │   │
│            │  │                 │  │                          │   │
│            │  │                 │  │ ┌────────────────────┐   │   │
│            │  │                 │  │ │ ★ 87% MATCH        │   │   │
│            │  │                 │  │ │ MigrateNow Ltd ... │   │   │
│            │  │                 │  │ └────────────────────┘   │   │
│            │  │                 │  │                          │   │
│            │  └─────────────────┘  │ [Load More]             │   │
│            │                       └──────────────────────────┘   │
└────────────┴──────────────────────────────────────────────────────┘
```

### 7. Proposal Detail (`/buyer/proposals/:id` or `/seller/proposals/:id`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Proposal #P-2024-0042                               │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  ┌── Deal Info ──────────────────────────────────┐   │
│            │  │ Service: Enterprise Cloud Migration           │   │
│            │  │ Seller: CloudScale Inc.                       │   │
│            │  │ Status: [COUNTERED] (v3 of 5)                │   │
│            │  │ Created: March 15, 2026                       │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  ┌── Current Terms ────┐  ┌── AI Advisor ────────┐  │
│            │  │                      │  │                      │  │
│            │  │  Price: $47,500      │  │ Risk: 42/100 ██░░░  │  │
│            │  │  ← was $50,000      │  │ (Medium)             │  │
│            │  │                      │  │                      │  │
│            │  │  Timeline: 85 days   │  │ Margin: 22%          │  │
│            │  │  ← was 90 days      │  │ (Acceptable)         │  │
│            │  │                      │  │                      │  │
│            │  │  Payment: NET-30     │  │ Rec: NEGOTIATE       │  │
│            │  │  ← was NET-60       │  │                      │  │
│            │  │                      │  │ Suggestions:         │  │
│            │  │  Liability:          │  │ • Add liability cap  │  │
│            │  │  [clause text...]    │  │   at $75,000         │  │
│            │  │                      │  │ • Request milestone  │  │
│            │  │  Termination:        │  │   payment structure  │  │
│            │  │  [clause text...]    │  │                      │  │
│            │  │                      │  │ Red Flags:           │  │
│            │  └──────────────────────┘  │ ⚠ Unlimited         │  │
│            │                            │   liability (4.2)    │  │
│            │                            └──────────────────────┘  │
│            │                                                      │
│            │  ┌── Negotiation Timeline ──────────────────────┐   │
│            │  │                                              │   │
│            │  │  v1 ──── v2 ──── v3                         │   │
│            │  │  Buyer   Seller   Buyer   (current)         │   │
│            │  │  Mar 15  Mar 17   Mar 19                    │   │
│            │  │                                              │   │
│            │  │  [View Full Diff History]                    │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  ┌── Actions ───────────────────────────────────┐   │
│            │  │ [Accept Terms]  [Counter]  [Reject] [Escalate]│  │
│            │  └──────────────────────────────────────────────┘   │
└────────────┴──────────────────────────────────────────────────────┘
```

### 8. Counter-Proposal Form (`/proposals/:id/counter`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Counter-Proposal                                    │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  Current terms (v3) vs. Your counter (v4)           │
│            │                                                      │
│            │  Price:                                              │
│            │  Current: $47,500                                    │
│            │  Your offer: [$46,000        ]                      │
│            │                                                      │
│            │  Timeline (days):                                    │
│            │  Current: 85                                         │
│            │  Your offer: [80              ]                      │
│            │                                                      │
│            │  Payment Terms:                                      │
│            │  Current: NET-30                                     │
│            │  Your offer: [Milestone-based ▼]                    │
│            │                                                      │
│            │  Liability Clause:                                   │
│            │  ┌──────────────────────────────────────────────┐   │
│            │  │ [Rich text editor with current clause        │   │
│            │  │  pre-filled. Changed text highlighted.]      │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  Termination Clause:                                 │
│            │  ┌──────────────────────────────────────────────┐   │
│            │  │ [Rich text editor]                           │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  Additional Notes:                                   │
│            │  ┌──────────────────────────────────────────────┐   │
│            │  │ [Free text for justification]                │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  [Cancel]                   [Send Counter-Proposal] │
└────────────┴──────────────────────────────────────────────────────┘
```

### 9. Contract View + Signing (`/contracts/:id`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Contract #C-2024-0018                               │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  Status: [PENDING SIGNATURE]                        │
│            │  Related Proposal: #P-2024-0042                     │
│            │                                                      │
│            │  ┌── PDF Preview ───────────────────────────────┐   │
│            │  │                                              │   │
│            │  │  ┌────────────────────────────────────────┐  │   │
│            │  │  │                                        │  │   │
│            │  │  │     SERVICE AGREEMENT                  │  │   │
│            │  │  │                                        │  │   │
│            │  │  │     Between: Buyer Co. and CloudScale  │  │   │
│            │  │  │     Date: March 20, 2026               │  │   │
│            │  │  │     Value: $46,000                     │  │   │
│            │  │  │                                        │  │   │
│            │  │  │     [Contract content...]              │  │   │
│            │  │  │                                        │  │   │
│            │  │  │     Signature: _________________      │  │   │
│            │  │  │                                        │  │   │
│            │  │  └────────────────────────────────────────┘  │   │
│            │  │                                              │   │
│            │  │  Page 1 of 5    [◀ Prev]  [Next ▶]          │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  ┌── Signatures ────────────────────────────────┐   │
│            │  │ Buyer (You):    [ ✅ Signed — Mar 20 ]      │   │
│            │  │ Seller:         [ ⏳ Pending ]               │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  [Download PDF]   [Sign Contract]                   │
└────────────┴──────────────────────────────────────────────────────┘
```

---

## Seller Screens

### 10. Seller Dashboard (`/seller/dashboard`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Dashboard                          [🔔 5] [Avatar]  │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐│
│            │  │ Active   │ │ Incoming │ │ Signed   │ │ Revenue ││
│            │  │ Listings │ │ Proposals│ │ Deals    │ │ (total) ││
│            │  │   8      │ │   5      │ │   23     │ │  $1.2M  ││
│            │  └──────────┘ └──────────┘ └──────────┘ └─────────┘│
│            │                                                      │
│            │  PROPOSALS REQUIRING ACTION                         │
│            │  ┌──────────────────────────────────────────────────┐│
│            │  │ Buyer         Service          Status    Action  ││
│            │  │ Acme Corp     Cloud Migration  NEW       [View] ││
│            │  │ TechStart     Security Audit   COUNTER   [View] ││
│            │  │ BigRetail     Data Analytics   NEW       [View] ││
│            │  └──────────────────────────────────────────────────┘│
│            │                                                      │
│            │  REVENUE CHART              RATING BREAKDOWN         │
│            │  ┌──────────────────┐      ┌──────────────────┐     │
│            │  │ [Line chart:     │      │ Overall: ★4.7    │     │
│            │  │  monthly revenue │      │ ★5: 18 deals     │     │
│            │  │  trend]          │      │ ★4: 4 deals      │     │
│            │  └──────────────────┘      │ ★3: 1 deal       │     │
│            │                            └──────────────────┘     │
└────────────┴──────────────────────────────────────────────────────┘
```

### 11. Create/Edit Service (`/seller/services/new`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Create Service Listing                              │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  Service Details                                     │
│            │  ────────────────                                    │
│            │  Title:        [Enterprise Cloud Migration      ]   │
│            │  Category:     [Cloud Services               ▼ ]   │
│            │  Subcategory:  [Cloud Migration               ▼ ]   │
│            │                                                      │
│            │  Description (min 100 chars):                        │
│            │  ┌──────────────────────────────────────────────┐   │
│            │  │ [Rich text editor]                           │   │
│            │  │ Full enterprise cloud migration service...   │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  Pricing Tiers                                       │
│            │  ─────────────                                       │
│            │  ┌─────────┬───────────┬──────────┬────────────┐   │
│            │  │         │  Basic    │ Standard │  Premium   │   │
│            │  │ Price   │ [$25,000] │ [$50,000]│ [$100,000] │   │
│            │  │ Model   │ [Fixed ▼] │ [Fixed ▼]│ [Fixed  ▼] │   │
│            │  │ Incl.   │ [50 VMs ] │ [200 VMs]│ [Unlimited]│   │
│            │  └─────────┴───────────┴──────────┴────────────┘   │
│            │                                                      │
│            │  Delivery & Availability                             │
│            │  ───────────────────────                             │
│            │  Timeline Range:  [60] to [120] days                │
│            │  Regions:         [☑ North America] [☑ Europe]      │
│            │                   [☐ Asia Pacific] [☐ Global]       │
│            │                                                      │
│            │  Certifications:  [☑ SOC2] [☑ ISO 27001]           │
│            │                   [☐ GDPR] [☐ HIPAA]               │
│            │                                                      │
│            │  Default Contract Terms                              │
│            │  ──────────────────────                              │
│            │  Liability Clause:                                   │
│            │  ┌──────────────────────────────────────────────┐   │
│            │  │ [Template pre-filled, editable]              │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  Termination Clause:                                 │
│            │  ┌──────────────────────────────────────────────┐   │
│            │  │ [Template pre-filled, editable]              │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  [Cancel]                     [Publish Listing]     │
└────────────┴──────────────────────────────────────────────────────┘
```

### 12. Seller Proposal Inbox (`/seller/proposals`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Incoming Proposals                                  │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  [All] [New] [Countered] [Accepted] [Rejected]      │
│            │  [Search...                                    ]    │
│            │                                                      │
│            │  ┌──────────────────────────────────────────────────┐│
│            │  │ #ID    Buyer        Service        Status  Date  ││
│            │  │────────────────────────────────────────────────── ││
│            │  │ P-42   Acme Corp   Cloud Migr.   🟡 NEW   2h   ││
│            │  │ P-39   TechStart   Sec. Audit    🔵 CTR   1d   ││
│            │  │ P-35   BigRetail   Analytics     🟢 ACC   3d   ││
│            │  │ P-31   SmallBiz    Consulting    🔴 REJ   5d   ││
│            │  │ P-28   EntCorp     Migration     🟣 ESC   7d   ││
│            │  └──────────────────────────────────────────────────┘│
│            │                                                      │
│            │  Showing 1-10 of 42      [◀ 1  2  3  4  5 ▶]      │
└────────────┴──────────────────────────────────────────────────────┘
```

---

## Admin Screens

### 13. Admin Dashboard (`/admin/dashboard`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Platform Overview                                   │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐│
│            │  │ Total    │ │ Active   │ │ Escalated│ │ Platform││
│            │  │ Users    │ │ Deals    │ │ (urgent) │ │ GMV     ││
│            │  │   1,240  │ │   156    │ │   7      │ │  $4.2M  ││
│            │  └──────────┘ └──────────┘ └──────────┘ └─────────┘│
│            │                                                      │
│            │  DEALS OVER TIME                DEALS BY STATUS      │
│            │  ┌──────────────────────┐      ┌────────────────┐   │
│            │  │ [Area chart:         │      │ [Donut chart:  │   │
│            │  │  daily deals over    │      │  breakdown by  │   │
│            │  │  last 30 days]       │      │  lifecycle     │   │
│            │  └──────────────────────┘      │  stage]        │   │
│            │                                └────────────────┘   │
│            │                                                      │
│            │  ESCALATION QUEUE (needs attention)                  │
│            │  ┌──────────────────────────────────────────────────┐│
│            │  │ Deal        Buyer ↔ Seller     Escalated  Action ││
│            │  │ P-42        Acme ↔ CloudScale  2h ago     [View]││
│            │  │ P-38        Tech ↔ SecureFirm  1d ago     [View]││
│            │  └──────────────────────────────────────────────────┘│
│            │                                                      │
│            │  TOP CATEGORIES          AVG DEAL CYCLE TIME         │
│            │  ┌────────────────┐     ┌──────────────────┐        │
│            │  │ [Bar chart]    │     │   8.3 days       │        │
│            │  │ Cloud: 42      │     │   ↓ 12% vs last  │        │
│            │  │ IT: 38         │     │     month         │        │
│            │  │ Marketing: 25  │     └──────────────────┘        │
│            │  └────────────────┘                                  │
└────────────┴──────────────────────────────────────────────────────┘
```

### 14. Escalation Detail (`/admin/escalations/:id`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Escalation #P-2024-0042                             │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  ┌── Parties ────────────────────────────────────┐   │
│            │  │ Buyer: Acme Corp (buyer@acme.com)            │   │
│            │  │ Seller: CloudScale Inc. (admin@cloudscale.io)│   │
│            │  │ Escalated by: Buyer · Reason: "Unfair terms" │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  ┌── Full Negotiation History ───────────────────┐   │
│            │  │                                              │   │
│            │  │  v1 (Buyer, Mar 15)                          │   │
│            │  │  Price: $50k · NET-60 · 90 days             │   │
│            │  │                                              │   │
│            │  │  v2 (Seller, Mar 17)                         │   │
│            │  │  Price: $55k · NET-30 · 85 days             │   │
│            │  │  ↑ Price +$5k, Payment changed              │   │
│            │  │                                              │   │
│            │  │  v3 (Buyer, Mar 19) — ESCALATED              │   │
│            │  │  Price: $47.5k · NET-30 · 85 days           │   │
│            │  │  ↑ Price -$7.5k                              │   │
│            │  │  "Seller's liability clause is unreasonable" │   │
│            │  └──────────────────────────────────────────────┘   │
│            │                                                      │
│            │  ┌── Admin Resolution ──────────────────────────┐   │
│            │  │                                              │   │
│            │  │  Message to parties:                         │   │
│            │  │  ┌──────────────────────────────────────┐   │   │
│            │  │  │ [Text input for admin message]       │   │   │
│            │  │  └──────────────────────────────────────┘   │   │
│            │  │                                              │   │
│            │  │  Suggested terms (optional):                 │   │
│            │  │  Price: [$50,000]  Timeline: [85]           │   │
│            │  │                                              │   │
│            │  │  Resolution:                                 │   │
│            │  │  [Force Accept]  [Force Reject]  [Send Msg] │   │
│            │  └──────────────────────────────────────────────┘   │
└────────────┴──────────────────────────────────────────────────────┘
```

### 15. User Management (`/admin/users`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  User Management                                     │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  [Search by name or email...          ] [Filter ▼]  │
│            │  Roles: [All] [Buyers] [Sellers]                    │
│            │  Status: [All] [Active] [Suspended]                 │
│            │                                                      │
│            │  ┌──────────────────────────────────────────────────┐│
│            │  │ Name        Email           Role   Status  Act.  ││
│            │  │─────────────────────────────────────────────────  ││
│            │  │ Alice J.    alice@acme.com  Buyer  🟢 Act  [⋮]  ││
│            │  │ Bob S.      bob@cloud.io    Seller 🟢 Act  [⋮]  ││
│            │  │ Carol W.    carol@bad.com   Buyer  🔴 Sus  [⋮]  ││
│            │  └──────────────────────────────────────────────────┘│
│            │                                                      │
│            │  [⋮] menu: View Profile | Suspend | Activate | Delete│
└────────────┴──────────────────────────────────────────────────────┘
```

---

## Shared Components

### 16. Notification Center

```
┌─────────────────────────────────┐
│  Notifications         [Mark all read]
│─────────────────────────────────│
│  ● New proposal received       │
│    from Acme Corp for Cloud...  │
│    2 minutes ago                │
│─────────────────────────────────│
│  ● Counter-proposal sent       │
│    TechStart modified terms...  │
│    1 hour ago                   │
│─────────────────────────────────│
│  ○ Contract signed             │
│    Marketing Analytics deal...  │
│    1 day ago                    │
│─────────────────────────────────│
│  [View All Notifications]      │
└─────────────────────────────────┘
```

### 17. Profile Settings (`/*/profile`)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Sidebar]  │  Profile Settings                                    │
│            │──────────────────────────────────────────────────────│
│            │                                                      │
│            │  ┌── Avatar ─┐                                      │
│            │  │  [  📷  ]  │  [Upload Photo]                     │
│            │  └───────────┘                                      │
│            │                                                      │
│            │  Personal Information                                │
│            │  Full Name:     [Angad Singh              ]         │
│            │  Email:         [angad@company.com        ] (verify)│
│            │  Company:       [Tech Solutions Pvt. Ltd.  ]        │
│            │  Industry:      [Information Technology   ▼]        │
│            │  Bio:           [Short bio...              ]        │
│            │                                                      │
│            │  Security                                            │
│            │  [Change Password]                                   │
│            │                                                      │
│            │  Notification Preferences                            │
│            │  Email notifications:  [☑ Proposals] [☑ Contracts]  │
│            │                       [☑ Escalations] [☐ Marketing]│
│            │                                                      │
│            │  [Save Changes]                                      │
└────────────┴──────────────────────────────────────────────────────┘
```
