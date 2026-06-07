---
name: email-draft
description: >
  Draft outbound emails and save them to Gmail Drafts for Yoan to review and
  send. Enforces communication standards: no em dashes, no filler,
  ASCII-safe subject lines, short and direct. Use when the user says "draft an
  email to [person]", "create a Gmail draft for [purpose]", or "send an email
  to [contact] about [topic]".
metadata:
  version: 1.0.0
  author: Summit Builders
  category: communications
  updated: 2026-04-24
---

# email-draft

Draft outbound emails following communication standards and save
them to Gmail Drafts via the gws CLI.

## When to Use

- "Draft an email to [person]"
- "Create a Gmail draft for [purpose]"
- "Send an email to [contact] about [topic]"
- "Write an email to [association/lead/contact]"
- Also used as a sub-routine by other skills (e.g., gmail-triage, meeting-debrief)

## Account Selection

**Always confirm which account to use before drafting.** The two accounts have
different CLI commands, From addresses, and signatures. Never mix them up.

| Account | Address | Use for |
|---|---|---|
| Work | `name@example.com` | All business correspondence: leads, clients, partners |
| Personal | `personal@gmail.com` | Personal outreach, anything not work-related |

If the context makes it obvious (e.g., drafting for a job application, or
drafting a client proposal), confirm with Yoan rather than assuming.

**How to tell them apart in the environment:**

The personal account config dir is `~/.config/gws-personal`; the default
`~/.config/gws` is always the work account. Switch between them by setting
`GOOGLE_WORKSPACE_CLI_CONFIG_DIR` (see below).

The gws CLI uses whichever config dir is active. Set the env var to switch:

```bash
# Work account — default, no prefix needed
gws gmail users drafts create ...

# Personal account — prefix every gws command
GOOGLE_WORKSPACE_CLI_CONFIG_DIR="$HOME/.config/gws-personal" gws gmail users drafts create ...
```

**Signatures by account:**

Work:
```
Cheers,

Yoan Gosselin
[Title]
[Company] | name@example.com
```

Personal:
```
Cheers,

Yoan Gosselin
```

No company title or work email on personal outreach.

## Communication Rules

Every draft enforces the following. These are non-negotiable:

- No em dashes. Replace with a comma, colon, or rephrase the sentence.
- No double dashes as punctuation.
- No filler: "I hope this finds you well", "Just following up", "Please don't
  hesitate to reach out", "As per my last email"
- Lead with the point. No preamble.
- End with a clear next step or ask.
- Short. Never use 3 sentences when 1 works.
- Casual contractions: "let's", "I'll", "we'll", "won't"

## Email Format

```
Salutation: Hi [Name],          (casual/standard)
            Dear [Name],        (formal or sensitive)
            (none)              (internal)

Body: 3-4 sentences max for cold outreach. Longer only when context demands it.

Sign-off: Cheers,               (standard)
          Best regards,         (formal)

Signature (always append, with blank line between sign-off and name):
Cheers,

Yoan Gosselin
[Title]
[Company] | name@example.com
```

## Encoding Rules

Gmail shows encoding artifacts when non-ASCII characters appear in headers or
when encoding is not declared. To prevent this:

1. Subject lines must be ASCII only. No em dashes, smart quotes, ellipses, or
   any character outside the 7-bit ASCII range.
   - Use a colon instead of em dash: "Topic: Subtopic"
   - Use a hyphen if a colon doesn't fit: "Topic - Subtopic"
2. Body text must also be ASCII only. Em dashes in body copy are a style
   violation anyway. Replace with commas or rephrase.
3. Always encode the raw message as ASCII bytes, not UTF-8.

## gws CLI Draft Creation

Build the raw RFC 2822 message and base64url-encode it, then post to Gmail API:

```bash
# Step 1: Build and encode the message (Python)
RAW=$(python3 -c "
import base64
body = '''To: RECIPIENT_EMAIL
From: FROM_ADDRESS
Subject: SUBJECT_LINE
Content-Type: text/plain; charset=utf-8
MIME-Version: 1.0

BODY_TEXT'''
# Use CRLF line endings (RFC 2822 requirement)
body = body.replace('\n', '\r\n')
raw = base64.urlsafe_b64encode(body.encode('ascii')).decode('ascii')
print(raw)
")

# Step 2: Create draft
# Work account (default):
gws gmail users drafts create \
  --params '{"userId": "me"}' \
  --json "{\"message\": {\"raw\": \"$RAW\"}}"

# Personal account:
GOOGLE_WORKSPACE_CLI_CONFIG_DIR="$HOME/.config/gws-personal" \
gws gmail users drafts create \
  --params '{"userId": "me"}' \
  --json "{\"message\": {\"raw\": \"$RAW\"}}"
```

Use only one of the two draft commands above based on the confirmed account.

**Important:** Use `body.encode('ascii')` not `encode('utf-8')`. If the body
contains any non-ASCII character, it will raise an error — which is the correct
behavior. Fix the content, don't change the encoding.

## Workflow

1. Confirm which account: work (`name@example.com`) or personal (`personal@gmail.com`). If context makes it obvious, state the assumption and give Yoan a chance to correct it.
2. Confirm: recipient name, recipient email, purpose, any specific points to hit
3. Draft the email text applying all communication rules and the correct signature for the confirmed account
4. Show the draft to Yoan for review before creating it in Gmail
5. On approval: build the encoded raw message and run the correct gws CLI command for the confirmed account
6. Confirm: "Draft saved to Gmail ([account]). Subject: [subject]"

When Yoan says "just send it" or "go ahead" without reviewing: still create a
draft only. Never send directly. The send action belongs to Yoan.

## Output Format

After saving, confirm with:

```
Draft saved to Gmail.

To: [email]
Subject: [subject]

[Full email text]
```

## Error Handling

- ASCII encoding error: a non-ASCII character slipped through. Find it, remove
  or replace it, then retry.
- gws auth error: run `gws auth login` to re-authenticate.
- Draft API error (400): check that userId is set to "me" in --params.
