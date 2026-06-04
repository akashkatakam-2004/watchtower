# Watchtower Deployment Notes

Watchtower is a Gmail monitoring agent for job-search emails. It scans unread Gmail messages, classifies them with Groq/Llama through LangChain, sends urgent alerts to Discord, and can auto-reply to recruiter emails with a resume attachment when the email asks for details.

## Current Architecture

- Gmail access: Gmail API with OAuth token
- LLM: Groq using `llama-3.1-8b-instant`
- LLM wrapper: LangChain
- Scheduler: GitHub Actions cron
- Alerts: Discord bot direct message
- Auto-reply: Gmail API
- Local config: `.env`
- Hosted config: GitHub Secrets

## GitHub Actions Schedule

The workflow lives at:

`.github/workflows/watchtower.yml`

It runs:

- automatically every 2 hours
- manually from the GitHub Actions tab using `workflow_dispatch`

The Python app now runs one scan and exits. GitHub Actions provides the repeated schedule.

## Required GitHub Secrets

Add these repository secrets:

- `GROQ_API_KEY`
- `GMAIL_TOKEN_B64`
- `GMAIL_CREDENTIALS_B64`
- `DISCORD_BOT_TOKEN`
- `DISCORD_USER_ID`

`GMAIL_TOKEN_B64` is the important runtime secret for Gmail access. `GMAIL_CREDENTIALS_B64` stores the OAuth client file safely in GitHub Secrets for backup/rebuild use.

Old Twilio/WhatsApp keys are not needed for the GitHub Actions deployment.

## Setting Secrets From Local Files

From the project root, run:

```powershell
.\scripts\set_github_secrets.ps1 -Repo "akashkatakam-2004/watchtower"
```

This requires the GitHub CLI (`gh`) to be installed and logged in. It reads safe key names from `.env`, base64-encodes `token.pickle` and `credentials.json`, and stores everything as GitHub repository secrets.

## Files That Must Not Be Committed

Keep these local-only:

- `.env`
- `credentials.json`
- `token.pickle`
- any generated `*_b64.txt` secret helper files

The existing `.gitignore` protects these.
