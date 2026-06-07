---
name: prospecting
description: >
  Update the CRM prospecting section. Triggered when the user says things like
  "update this in the CRM", "log this to prospecting", "add this company to
  prospecting", or "update the touchpoint in the app". Handles creating prospects,
  logging touchpoints, updating fields, and creating new verticals.
metadata:
  version: 1.0.0
  author: Summit Builders
  category: gtm
  updated: 2026-05-01
---

# prospecting

Creates and updates records in a sales CRM prospecting system via the REST API.

## Trigger Phrases

- "Update this in the CRM"
- "Log this to prospecting"
- "Add [company] to prospecting"
- "Update the touchpoint in the app"
- "Log this conversation / call / email in the CRM"
- "Create a new prospect for [company]"

## Auth

All requests use:
```
-H "x-api-key: $CRM_API_KEY"
-H "Content-Type: application/json"
```
Base URL: `https://api.example.com`
Key is in `.env` as `CRM_API_KEY`.

## Key Endpoints

| Action | Method | Path |
|--------|--------|------|
| List prospects | GET | `POST to the CRM's prospects endpoint` |
| Search prospects | GET | `GET from the CRM's prospects search endpoint with ?q=name` |
| Create prospect | POST | `POST to the CRM's prospects endpoint` |
| Update prospect | PATCH | `PATCH the CRM's prospect by id` |
| Log touchpoint | POST | `POST to the CRM's touchpoints endpoint for a prospect` |
| List verticals | GET | `GET from the CRM's verticals endpoint` |
| Create vertical | POST | `POST to the CRM's verticals endpoint` |

Example paths (adjust to your CRM's actual routes):
- `GET  /prospects`
- `GET  /prospects/search?q={name}`
- `POST /prospects`
- `PATCH /prospects/{id}`
- `POST /prospects/{id}/touchpoints`
- `GET  /verticals`
- `POST /verticals`

## Workflow

1. **Check if the company exists first.** Search before creating: `GET /prospects/search?q={name}`
2. **Create vertical if needed.** GET existing verticals first. Only create a new one if none fits.
3. **Create or update the prospect.**
4. **Log touchpoints for any communications.**

## Prospect Fields (POST/PATCH)

Required on create: `company_name`, `vertical_id`

Common optional fields:
- `stage`: `prospected` | `call_attempted` | `voicemail_left` | `connected` | `engaged` | `meeting_booked` | `not_now` | `not_a_fit`
- `kdms`: array of `{ name, role, phone, email, linkedin_url, identified_via, is_primary }`
- `notes`: free text context
- `next_action` / `next_action_date`: follow-up tracking
- `website_url`, `linkedin_url`, `phone`, `email`, `address`

Note: KDMs must be PATCHed separately after creation — the POST endpoint accepts the field but does not persist it reliably. Always follow up with a PATCH to set KDMs.

## Touchpoint Fields (POST)

Required: `type`, `logged_by`

- `type`: `call_attempt` | `voicemail` | `email` | `linkedin_connection` | `linkedin_message` | `material_sent` | `note`
- `summary`: short description of the interaction
- `outcome`: result or key takeaway
- `body`: full transcript or message body
- `kdm_name`: name of the person contacted
- `follow_up_action` / `follow_up_date`: if a follow-up was set
- `logged_by`: always `"assistant"`

## Stage Guidelines

| Stage | When to use |
|-------|-------------|
| `prospected` | Identified, no contact yet |
| `call_attempted` | Called, no answer |
| `voicemail_left` | Left a voicemail |
| `connected` | Made contact, got a response |
| `engaged` | Active back-and-forth, showing interest |
| `meeting_booked` | Meeting scheduled |
| `not_now` | Interested but timing is off |
| `not_a_fit` | Not a viable prospect |

## Existing Verticals

Check the CRM's verticals endpoint for the current list. Example verticals:
- Construction
- Plumbing
- Landscaping
- Electrical
- Associations (for industry associations, not sales targets)

## Best Practices

- Always search for the company before creating to avoid duplicates.
- Use `python3` subprocess with `json.dumps(payload)` for API calls to avoid shell quoting issues with apostrophes.
- Log every meaningful communication as a touchpoint, even if brief.
- Keep `summary` short (what happened), `outcome` factual (what it means), `body` as the raw transcript.
- Use `"logged_by": "assistant"` on all touchpoints.
