# B2B Deal Negotiator Agent — API Endpoints

## Base URL

```
Production:  https://api.b2b-negotiator.com/api/v1
Development: http://localhost:8000/api/v1
```

## Authentication

All endpoints except `/auth/*` and the landing page require a Bearer token:

```
Authorization: Bearer <access_token>
```

---

## Auth Endpoints

### POST `/auth/register`

Create a new user account.

| Field         | Type   | Required | Validation                    |
|---------------|--------|----------|-------------------------------|
| email         | string | yes      | Valid email, unique           |
| password      | string | yes      | Min 8 chars, 1 upper, 1 num, 1 special |
| name          | string | yes      | Min 2 chars                   |
| company_name  | string | yes      | Min 2 chars                   |
| industry      | string | yes      | From predefined list          |
| role          | enum   | yes      | "buyer" or "seller"           |

**Response** `201 Created`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "John Doe",
  "role": "buyer",
  "is_verified": false,
  "message": "Verification email sent"
}
```

**Errors**: `409 Conflict` (email exists), `422 Validation Error`

---

### POST `/auth/login`

Authenticate and receive tokens.

| Field    | Type   | Required |
|----------|--------|----------|
| email    | string | yes      |
| password | string | yes      |

**Response** `200 OK`
```json
{
  "access_token": "eyJ...",
  "refresh_token": "uuid-token",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": "uuid",
    "name": "John Doe",
    "role": "buyer",
    "email": "user@example.com"
  }
}
```

**Errors**: `401 Unauthorized` (bad credentials), `403 Forbidden` (not verified, account locked)

---

### POST `/auth/refresh`

Rotate tokens using refresh token.

| Field         | Type   | Required |
|---------------|--------|----------|
| refresh_token | string | yes      |

**Response** `200 OK` — same shape as login response

**Errors**: `401 Unauthorized` (expired or revoked)

---

### POST `/auth/verify-email`

| Field | Type   | Required |
|-------|--------|----------|
| token | string | yes      |

**Response** `200 OK` `{ "message": "Email verified successfully" }`

**Errors**: `400 Bad Request` (invalid/expired token)

---

### POST `/auth/logout`

Revoke refresh token.

| Field         | Type   | Required |
|---------------|--------|----------|
| refresh_token | string | yes      |

**Response** `200 OK`

---

### POST `/auth/forgot-password`

| Field | Type   | Required |
|-------|--------|----------|
| email | string | yes      |

**Response** `200 OK` (always, to prevent email enumeration)

---

### POST `/auth/reset-password`

| Field    | Type   | Required |
|----------|--------|----------|
| token    | string | yes      |
| password | string | yes      |

**Response** `200 OK`

---

## User Endpoints

### GET `/users/me`

Get current user's profile. **Auth required.**

**Response** `200 OK`
```json
{
  "id": "uuid",
  "name": "John Doe",
  "email": "user@example.com",
  "role": "buyer",
  "company_name": "Acme Corp",
  "industry": "Technology",
  "avatar_url": "https://...",
  "bio": "...",
  "created_at": "2026-01-15T10:30:00Z",
  "stats": {
    "total_requirements": 12,
    "active_deals": 3,
    "completed_deals": 8,
    "total_value": 240000
  }
}
```

---

### PATCH `/users/me`

Update current user's profile. **Auth required.**

| Field        | Type   | Required |
|--------------|--------|----------|
| name         | string | no       |
| company_name | string | no       |
| industry     | string | no       |
| bio          | string | no       |
| avatar_url   | string | no       |

**Response** `200 OK` — updated user profile

---

### GET `/users/me/dashboard`

Role-specific dashboard stats. **Auth required.**

**Response** `200 OK`
```json
{
  "role": "buyer",
  "stats": {
    "active_deals": 5,
    "pending_proposals": 3,
    "signed_contracts": 12,
    "total_saved": 240000
  },
  "recent_activity": [
    {
      "type": "proposal_countered",
      "message": "Seller countered your proposal for Cloud Migration",
      "timestamp": "2026-04-16T08:00:00Z",
      "link": "/buyer/proposals/uuid"
    }
  ]
}
```

---

## Service Endpoints (Seller)

### POST `/services`

Create a new service listing. **Auth: seller only.**

| Field                 | Type     | Required |
|-----------------------|----------|----------|
| title                 | string   | yes      |
| category              | string   | yes      |
| subcategory           | string   | yes      |
| description           | string   | yes (min 100 chars) |
| base_price            | number   | yes      |
| pricing_model         | enum     | yes (fixed/hourly/monthly) |
| tiers                 | array    | yes (1-3 tiers) |
| tiers[].name          | string   | yes      |
| tiers[].price         | number   | yes      |
| tiers[].description   | string   | yes      |
| timeline_min_days     | integer  | yes      |
| timeline_max_days     | integer  | yes      |
| regions               | string[] | yes      |
| certifications        | string[] | no       |
| default_liability     | string   | no       |
| default_termination   | string   | no       |

**Response** `201 Created`
```json
{
  "id": "uuid",
  "title": "Enterprise Cloud Migration",
  "category": "Cloud Services",
  "status": "active",
  "embedding_status": "processing",
  "created_at": "..."
}
```

---

### GET `/services`

List services. Public (for buyers browsing) or filtered for seller's own.

| Query Param  | Type   | Description                |
|--------------|--------|----------------------------|
| category     | string | Filter by category         |
| min_price    | number | Minimum price              |
| max_price    | number | Maximum price              |
| region       | string | Filter by region           |
| seller_id    | uuid   | Filter by specific seller  |
| search       | string | Full-text search           |
| page         | int    | Page number (default 1)    |
| limit        | int    | Items per page (default 20)|
| sort         | string | price_asc, price_desc, rating, newest |

**Response** `200 OK`
```json
{
  "items": [
    {
      "id": "uuid",
      "title": "...",
      "category": "...",
      "base_price": 50000,
      "pricing_model": "fixed",
      "seller": {
        "id": "uuid",
        "company_name": "CloudScale Inc.",
        "average_rating": 4.8
      },
      "regions": ["North America"],
      "certifications": ["SOC2", "ISO27001"]
    }
  ],
  "total": 42,
  "page": 1,
  "pages": 3
}
```

---

### GET `/services/:id`

Get service detail. Public.

**Response** `200 OK` — full service object with tiers, seller profile, and default terms

---

### PUT `/services/:id`

Update service listing. **Auth: seller (owner only).**

Same body as POST. Partial updates allowed.

**Response** `200 OK`

---

### DELETE `/services/:id`

Soft-deactivate service. **Auth: seller (owner only).**

**Response** `200 OK` `{ "message": "Service deactivated" }`

---

### GET `/services/me`

List current seller's own services. **Auth: seller only.**

**Response** `200 OK` — paginated list with status, proposal counts

---

## Requirement Endpoints (Buyer)

### POST `/requirements/extract`

Submit raw text for AI extraction. Does NOT save yet. **Auth: buyer only.**

| Field    | Type   | Required |
|----------|--------|----------|
| raw_text | string | yes (min 20 chars) |

**Response** `200 OK`
```json
{
  "extracted": {
    "category": "Cloud Services",
    "subcategory": "Cloud Migration",
    "budget_min": 40000,
    "budget_max": 55000,
    "currency": "USD",
    "timeline_days": 90,
    "geographic_constraint": "North America",
    "quality_expectations": "99.9% uptime SLA",
    "compliance_requirements": ["SOC2"],
    "scale_description": "200 virtual machines",
    "priority": "high"
  },
  "confidence_scores": {
    "category": 0.95,
    "budget_min": 0.88,
    "budget_max": 0.88,
    "timeline_days": 0.90,
    "priority": 0.72
  },
  "clarifying_questions": [
    "Is the $50k budget per-VM or total project cost?"
  ]
}
```

---

### POST `/requirements/chat`

Continue conversational extraction (answer clarifying questions). **Auth: buyer only.**

| Field      | Type   | Required |
|------------|--------|----------|
| session_id | string | yes      |
| message    | string | yes      |

**Response** `200 OK` — updated extraction with new confidence scores, or more questions

---

### POST `/requirements`

Submit finalized requirement (triggers matching). **Auth: buyer only.**

| Field                   | Type     | Required |
|-------------------------|----------|----------|
| raw_text                | string   | yes      |
| category                | string   | yes      |
| subcategory             | string   | yes      |
| budget_min              | number   | no       |
| budget_max              | number   | no       |
| currency                | string   | no (default USD) |
| timeline_days           | integer  | no       |
| geographic_constraint   | string   | no       |
| quality_expectations    | string   | no       |
| compliance_requirements | string[] | no       |
| scale_description       | string   | no       |
| priority                | enum     | no (default medium) |

**Response** `201 Created`
```json
{
  "id": "uuid",
  "status": "submitted",
  "message": "Requirement submitted. Matching in progress.",
  "estimated_match_time": "30 seconds"
}
```

---

### GET `/requirements`

List buyer's requirements. **Auth: buyer only.**

| Query Param | Type   | Description              |
|-------------|--------|--------------------------|
| status      | string | draft/submitted/matched  |
| page        | int    |                          |
| limit       | int    |                          |

**Response** `200 OK` — paginated list

---

### GET `/requirements/:id`

Requirement detail with match results (if available). **Auth: buyer (owner).**

**Response** `200 OK`

---

## Matching Endpoints

### GET `/matching/:requirementId`

Get match results for a requirement. **Auth: buyer (owner).**

| Query Param | Type   | Description                 |
|-------------|--------|-----------------------------|
| sort        | string | relevance/price/rating      |
| min_price   | number | Filter results              |
| max_price   | number | Filter results              |
| min_rating  | number | Minimum vendor rating       |
| limit       | int    | Number of results (max 20)  |

**Response** `200 OK`
```json
{
  "requirement_id": "uuid",
  "total_matches": 10,
  "matches": [
    {
      "rank": 1,
      "service": {
        "id": "uuid",
        "title": "Enterprise Cloud Migration",
        "base_price": 45000,
        "pricing_model": "fixed",
        "seller": {
          "company_name": "CloudScale Inc.",
          "average_rating": 4.8
        }
      },
      "scores": {
        "composite": 0.92,
        "price_fit": 0.82,
        "semantic": 0.96,
        "vendor_rating": 0.96,
        "risk_index": 0.08
      },
      "match_percentage": 92
    }
  ]
}
```

---

### POST `/matching/:requirementId/retry`

Re-run matching (e.g., after new services are added). **Auth: buyer (owner).**

**Response** `202 Accepted`

---

## Proposal Endpoints

### POST `/proposals`

Create a proposal. **Auth: buyer only.**

| Field               | Type   | Required |
|---------------------|--------|----------|
| requirement_id      | uuid   | yes      |
| service_id          | uuid   | yes      |
| proposed_price      | number | yes      |
| timeline_days       | int    | yes      |
| payment_terms       | string | yes      |
| liability_clause    | string | yes      |
| termination_clause  | string | yes      |
| special_terms       | string | no       |

**Response** `201 Created`
```json
{
  "id": "uuid",
  "status": "DRAFT",
  "version": 1,
  "created_at": "..."
}
```

---

### POST `/proposals/:id/send`

Send a draft proposal to the seller. **Auth: buyer (owner).**

**Response** `200 OK`
```json
{
  "id": "uuid",
  "status": "PROPOSAL_SENT",
  "ai_analysis": {
    "risk_score": 35,
    "margin_score": 22.5,
    "recommendation": "NEGOTIATE",
    "suggested_actions": ["..."]
  }
}
```

---

### POST `/proposals/:id/counter`

Submit a counter-proposal. **Auth: buyer or seller on this deal.**

| Field               | Type   | Required |
|---------------------|--------|----------|
| proposed_price      | number | yes      |
| timeline_days       | int    | yes      |
| payment_terms       | string | yes      |
| liability_clause    | string | yes      |
| termination_clause  | string | yes      |
| special_terms       | string | no       |
| notes               | string | no       |

**Response** `200 OK`
```json
{
  "id": "uuid",
  "status": "COUNTERED",
  "version": 3,
  "diff_from_previous": {
    "proposed_price": { "old": 50000, "new": 47500 },
    "payment_terms": { "old": "NET-60", "new": "NET-30" }
  },
  "ai_analysis": { "..." }
}
```

**Errors**: `409 Conflict` (max counter rounds reached)

---

### POST `/proposals/:id/accept`

Accept the current terms. **Auth: responding party.**

**Response** `200 OK`
```json
{
  "id": "uuid",
  "status": "ACCEPTED",
  "contract_generation": "in_progress",
  "message": "Contract is being generated."
}
```

---

### POST `/proposals/:id/reject`

Reject the proposal. **Auth: responding party.**

| Field  | Type   | Required |
|--------|--------|----------|
| reason | string | yes      |

**Response** `200 OK`

---

### POST `/proposals/:id/escalate`

Escalate to platform admin. **Auth: buyer or seller on this deal.**

| Field  | Type   | Required |
|--------|--------|----------|
| reason | string | yes      |

**Response** `200 OK`

---

### GET `/proposals`

List proposals. **Auth required.** Returns only proposals where user is buyer or seller.

| Query Param | Type   | Description                               |
|-------------|--------|-------------------------------------------|
| status      | string | DRAFT/PROPOSAL_SENT/COUNTERED/ACCEPTED/...|
| role        | string | as_buyer / as_seller                      |
| page        | int    |                                           |
| limit       | int    |                                           |
| sort        | string | newest/oldest/price_asc/price_desc        |

**Response** `200 OK` — paginated list with latest version summary

---

### GET `/proposals/:id`

Proposal detail with all versions and AI analysis. **Auth: buyer, seller, or admin.**

**Response** `200 OK`
```json
{
  "id": "uuid",
  "status": "COUNTERED",
  "buyer": { "id": "uuid", "name": "...", "company": "..." },
  "seller": { "id": "uuid", "name": "...", "company": "..." },
  "service": { "id": "uuid", "title": "..." },
  "requirement": { "id": "uuid", "summary": "..." },
  "current_version": {
    "version": 3,
    "proposed_by": "buyer",
    "price": 47500,
    "timeline_days": 85,
    "payment_terms": "NET-30",
    "liability_clause": "...",
    "termination_clause": "...",
    "special_terms": "...",
    "created_at": "..."
  },
  "ai_analysis": {
    "risk_score": 42,
    "risk_level": "medium",
    "risk_details": { "..." },
    "red_flags": ["..."],
    "margin_score": 22.5,
    "margin_assessment": "acceptable",
    "recommendation": "NEGOTIATE",
    "suggested_actions": ["..."],
    "justification": "..."
  },
  "versions": [
    { "version": 1, "proposed_by": "buyer", "price": 50000, "created_at": "..." },
    { "version": 2, "proposed_by": "seller", "price": 55000, "created_at": "..." },
    { "version": 3, "proposed_by": "buyer", "price": 47500, "created_at": "..." }
  ],
  "max_counter_rounds": 5,
  "rounds_remaining": 2,
  "created_at": "...",
  "updated_at": "..."
}
```

---

### GET `/proposals/:id/versions/:version`

Get specific version detail with diff. **Auth: buyer, seller, or admin.**

---

### GET `/proposals/:id/history`

Full audit trail for a proposal. **Auth: buyer, seller, or admin.**

**Response** `200 OK`
```json
{
  "events": [
    {
      "action": "proposal.created",
      "actor": "buyer",
      "timestamp": "...",
      "details": {}
    },
    {
      "action": "proposal.sent",
      "actor": "buyer",
      "timestamp": "...",
      "details": { "version": 1 }
    },
    {
      "action": "proposal.countered",
      "actor": "seller",
      "timestamp": "...",
      "details": { "version": 2, "diff": { "price": { "old": 50000, "new": 55000 } } }
    }
  ]
}
```

---

## Contract Endpoints

### GET `/contracts`

List contracts. **Auth required.**

| Query Param | Type   | Description                     |
|-------------|--------|---------------------------------|
| status      | string | PENDING_SIGNATURE/SIGNED/CLOSED |
| page        | int    |                                 |
| limit       | int    |                                 |

---

### GET `/contracts/:id`

Contract detail. **Auth: buyer, seller, or admin.**

**Response** `200 OK`
```json
{
  "id": "uuid",
  "proposal_id": "uuid",
  "status": "PENDING_SIGNATURE",
  "version": "1.0",
  "document_url": "/api/v1/contracts/uuid/download",
  "signatures": {
    "buyer": { "signed": true, "signed_at": "..." },
    "seller": { "signed": false, "signed_at": null }
  },
  "terms_summary": {
    "price": 47500,
    "timeline_days": 85,
    "payment_terms": "NET-30"
  },
  "created_at": "...",
  "hash": null
}
```

---

### POST `/contracts/:id/sign`

Sign the contract. **Auth: buyer or seller on this deal.**

| Field          | Type   | Required | Description              |
|----------------|--------|----------|--------------------------|
| signature_data | string | yes      | Base64-encoded signature image or DocuSign callback |
| method         | enum   | yes      | "in_app" or "docusign"   |

**Response** `200 OK`
```json
{
  "signed": true,
  "both_signed": false,
  "message": "Your signature has been recorded. Waiting for the other party."
}
```

When both sign:
```json
{
  "signed": true,
  "both_signed": true,
  "document_hash": "sha256:abc123...",
  "message": "Contract fully signed. Deal is now active."
}
```

---

### GET `/contracts/:id/download`

Download signed PDF. **Auth: buyer, seller, or admin.**

**Response** `200 OK` — `application/pdf` file stream

---

### POST `/contracts/:id/close`

Mark deal as completed. **Auth: buyer or seller.**

**Response** `200 OK`

---

## Notification Endpoints

### GET `/notifications`

**Auth required.**

| Query Param | Type   | Description        |
|-------------|--------|--------------------|
| unread_only | bool   | default false      |
| page        | int    |                    |
| limit       | int    | default 20         |

**Response** `200 OK`
```json
{
  "items": [
    {
      "id": "uuid",
      "type": "proposal_received",
      "title": "New proposal received",
      "message": "Acme Corp sent a proposal for Cloud Migration",
      "link": "/seller/proposals/uuid",
      "is_read": false,
      "created_at": "..."
    }
  ],
  "unread_count": 3
}
```

---

### PATCH `/notifications/:id/read`

Mark one notification as read. **Auth required.**

---

### PATCH `/notifications/read-all`

Mark all as read. **Auth required.**

---

### WebSocket `ws://host/ws/notifications?token=<jwt>`

Real-time notification stream. Server pushes JSON messages:

```json
{
  "type": "notification",
  "data": {
    "id": "uuid",
    "type": "proposal_countered",
    "title": "Counter-proposal received",
    "message": "...",
    "link": "..."
  }
}
```

---

## Admin Endpoints

### GET `/admin/users`

List all platform users. **Auth: admin only.**

| Query Param | Type   | Description          |
|-------------|--------|----------------------|
| role        | string | buyer/seller/admin   |
| status      | string | active/suspended     |
| search      | string | Name or email search |
| page        | int    |                      |
| limit       | int    |                      |

---

### PATCH `/admin/users/:id/status`

Activate or suspend a user. **Auth: admin only.**

| Field  | Type | Required |
|--------|------|----------|
| active | bool | yes      |

---

### GET `/admin/escalations`

List all escalated proposals. **Auth: admin only.**

---

### GET `/admin/escalations/:id`

Escalation detail with full negotiation history. **Auth: admin only.**

---

### POST `/admin/escalations/:id/resolve`

Resolve an escalation. **Auth: admin only.**

| Field      | Type   | Required |
|------------|--------|----------|
| resolution | enum   | yes (accept/reject) |
| message    | string | yes      |
| terms      | object | no (suggested modified terms) |

---

### GET `/admin/analytics`

Platform analytics. **Auth: admin only.**

**Response** `200 OK`
```json
{
  "overview": {
    "total_users": 1240,
    "total_deals": 892,
    "platform_gmv": 4200000,
    "avg_deal_cycle_days": 8.3
  },
  "deals_by_status": {
    "DRAFT": 45,
    "PROPOSAL_SENT": 120,
    "COUNTERED": 85,
    "ACCEPTED": 340,
    "REJECTED": 180,
    "ESCALATED": 7,
    "SIGNED": 310,
    "CLOSED": 280
  },
  "deals_over_time": [
    { "date": "2026-04-01", "count": 12 },
    { "date": "2026-04-02", "count": 15 }
  ],
  "top_categories": [
    { "category": "Cloud Services", "count": 142 },
    { "category": "IT Consulting", "count": 98 }
  ],
  "ai_metrics": {
    "avg_extraction_confidence": 0.89,
    "avg_match_score": 0.78,
    "recommendation_distribution": {
      "ACCEPT": 45,
      "NEGOTIATE": 38,
      "ESCALATE": 17
    }
  }
}
```

---

## Error Response Format (all endpoints)

```json
{
  "error": "InvalidStateTransition",
  "detail": "Cannot transition from DRAFT to ACCEPTED",
  "timestamp": "2026-04-16T10:30:00Z"
}
```

| Status Code | Meaning                        |
|-------------|--------------------------------|
| 400         | Bad request / invalid input    |
| 401         | Not authenticated              |
| 403         | Forbidden (wrong role/owner)   |
| 404         | Resource not found             |
| 409         | Conflict (state transition)    |
| 422         | Validation error               |
| 429         | Rate limit exceeded            |
| 500         | Internal server error          |
| 502         | Upstream service error (LLM)   |

---

## Rate Limits

| Endpoint Group    | Limit                |
|-------------------|----------------------|
| `/auth/*`         | 10 req/min per IP    |
| `/requirements/extract` | 5 req/min per user |
| `/matching/*`     | 10 req/min per user  |
| All other         | 60 req/min per user  |
| WebSocket         | 1 connection per user|
