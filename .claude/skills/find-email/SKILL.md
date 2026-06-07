---
name: find-email
description: >
  Find and verify a person's direct work email given their name and company
  domain. Uses Findymail as the primary lookup, falls back to pattern testing
  through MillionVerifier when Findymail comes up empty. Use whenever Yoan
  needs a real inbox for a specific person at a known company: "find email
  for [name] at [company]", "get me [name]'s email", "find [name]'s direct
  email", "what's [name]'s email at [company]", "look up email for [person]",
  "verify [email]", or any variation asking for a contact's email. Returns
  the verified address and stops. Does NOT draft or send anything.
metadata:
  version: 1.0.0
  author: Summit Builders
  category: prospecting
  updated: 2026-05-27
---

# find-email

One job: take a name + company domain and return a verified work email. This
skill replaces the manual workflow of guessing patterns and testing them by
hand.

## When to Use

- "Find email for [name] at [company]"
- "Get me [name]'s email"
- "Find [name]'s direct email"
- "What's [name]'s email at [company]"
- "Look up email for [person]"
- "Verify this email: [address]" (skip to verify step)
- Job application outreach, founder-to-founder messages, warm intro lookups,
  any time Yoan needs to reach a specific person on their real inbox

## Inputs Required

1. **Full name** (e.g., "Jane Smith")
2. **Company domain** (e.g., "acmeconstruction.example")
3. Optional: LinkedIn URL, known email prefix hint (e.g., ZoomInfo showed
   "p***@..." so the first initial is known)

If Yoan provides only a company name, look up or ask for the domain before
proceeding. Findymail and pattern testing both require the bare domain.

## Tools

Both keys live in the project `.env` file. Source before any API call:

```bash
source .env
```

- `FINDYMAIL_API_KEY` — primary email finder
- `MILLIONVERIFIER_API_KEY` — verifier, also used to test patterns

## Workflow

### Step 1: Findymail name + domain lookup

```bash
source .env && curl -s -X POST \
  "https://app.findymail.com/api/search/name" \
  -H "Authorization: Bearer $FINDYMAIL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "FULL NAME", "domain": "DOMAIN"}'
```

Successful response includes `contact.email`. Findymail pre-verifies before
returning, so a clean hit is usually trustworthy. Still run Step 2 to confirm
and capture a quality score.

If `contact` is null or the response is empty, jump to Step 3.

### Step 2: Verify with MillionVerifier

```bash
source .env && curl -s --max-time 30 \
  "https://api.millionverifier.com/api/v3/?api=$MILLIONVERIFIER_API_KEY&email=EMAIL&timeout=20"
```

Interpret the response:

| `result` | Meaning | Action |
|---|---|---|
| `ok` | Mailbox exists and accepts mail | Return as verified. |
| `catch_all` | Domain accepts everything (can't distinguish real inboxes) | Return with a warning. Usable for outreach but no delivery guarantee. |
| `unknown` | Server refused to confirm or timed out | Return with a warning. Worth sending, low confidence. |
| `invalid` | Address does not exist | Discard. Try next pattern (Step 3) or report no match found. |
| `disposable` | Throwaway address | Discard. |

Also surface `quality` (good/risky/bad), `role` (true means generic like
info@, hr@), and `free` (true means gmail/outlook). For a KDM email, `role=true`
is a red flag — the goal is the direct inbox, not a shared address.

### Step 3: Pattern fallback (only if Findymail returns nothing)

Generate candidate addresses from the name. For "Jane Smith" at
"acmeconstruction.example":

1. `jane@acmeconstruction.example` (firstname)
2. `jane.smith@acmeconstruction.example` (firstname.lastname)
3. `jsmith@acmeconstruction.example` (firstinitiallastname)
4. `j.smith@acmeconstruction.example` (firstinitial.lastname)
5. `janesmith@acmeconstruction.example` (firstnamelastname)

If the user passed a hint (e.g., "ZoomInfo says p***"), filter to patterns
matching the hint first.

Verify each through MillionVerifier (Step 2). Take the first `ok`. If no
`ok` shows up, fall back to the best `catch_all` result and report
explicitly that the domain is catch-all so Yoan knows the confidence level.

If every candidate comes back `invalid`, report "no deliverable address
found" and stop. Do not guess past the standard patterns.

### Step 4: Return the result

Output cleanly. Example for the canonical run:

```
Verified email: jane@acmeconstruction.example
Source: Findymail (name + domain lookup)
MillionVerifier: result=ok, quality=good, role=false, free=false
```

For pattern-derived results, show which pattern hit and how many were tested:

```
Verified email: jsmith@acmeconstruction.example
Source: pattern test (firstinitiallastname), 3 of 5 patterns tried
MillionVerifier: result=ok, quality=good
```

For catch-all domains, state it plainly:

```
Best guess: jane@acmeconstruction.example
Source: pattern test, domain is catch-all
MillionVerifier: result=catch_all — no delivery guarantee
```

Then stop. Do not draft, do not save, do not chain into another skill.
Yoan decides what to do with the address.

## Canonical Example

Reference run: Jane Smith, Founder of Acme Construction
(acmeconstruction.example), surfaced as a decision-maker via LinkedIn.
Findymail name+domain returned `jane@acmeconstruction.example` directly.
MillionVerifier confirmed `result=ok, quality=good`. Total cost: one
Findymail credit and one MillionVerifier credit. Time: under five seconds.

## Cost Notes

- Findymail charges per successful contact returned
- MillionVerifier charges per verification call (~$0.001-0.005 depending on
  plan). Pattern testing burns up to 5 credits per lookup.
- Always try Findymail first. Pattern fallback only when Findymail comes up
  empty, since it costs more verifier credits per attempt.

## Edge Cases

- **Compound first or last names** (e.g., "Mary-Anne Van Der Berg"): try the
  hyphenated form, the unhyphenated form, and the last-name-only collapsed
  form. Add patterns like `mavanderberg` and `mvanderberg`.
- **Single-name founders or culturally non-standard names**: ask Yoan to
  confirm what to use as first/last before generating patterns.
- **Personal domain on a company website** (founder using a gmail.com or
  similar): Findymail won't find it. Pattern testing on gmail.com is wasted
  credit. Stop and report that the company likely doesn't issue email on
  their own domain.
- **Subdomain emails** (e.g., `@mail.company.com` vs `@company.com`): if the
  main domain returns nothing, ask Yoan whether to try a subdomain.

## Error Handling

- **Findymail 401/redirect**: key is wrong or expired. Tell Yoan and stop.
- **MillionVerifier `error: "Apikey not found"`**: key is wrong or expired.
- **MillionVerifier `resultcode: 4` (error)**: API issue, not an email
  verdict. Retry once, then report.
- **Network timeout**: increase `--max-time` and retry once. If it fails
  again, stop and tell Yoan.
