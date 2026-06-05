# LinkedIn AI Agent

An AI-powered LinkedIn automation agent built with Azure Functions, Claude AI, and Twilio WhatsApp.

## What it does

- Drafts a daily LinkedIn post every morning at 9am using Claude AI
- Sends the draft to your WhatsApp for approval
- Approve, Edit, Regenerate, or Skip — all from WhatsApp
- Posts to LinkedIn automatically on approval
- Sends a daily activity report at 9pm via WhatsApp

## Tech Stack

- **Azure Functions** — serverless compute, timer and HTTP triggers
- **Anthropic Claude API** — AI post generation
- **Twilio WhatsApp API** — notifications and approvals
- **LinkedIn API** — publishing posts
- **Azure Blob Storage** — state management

## Architecture

- `function_app.py` — main Azure Functions app with 3 triggers
- `shared/claude_client.py` — Claude API integration
- `shared/whatsapp_client.py` — Twilio WhatsApp integration
- `shared/linkedin_client.py` — LinkedIn API integration
- `shared/state_store.py` — Azure Blob Storage state management

## Setup

1. Clone this repo
2. Copy `local.settings.template.json` to `local.settings.json`
3. Fill in your API keys (Anthropic, Twilio, LinkedIn, Azure)
4. Run `func start` to test locally
5. Deploy to Azure with `func azure functionapp publish`

See full setup guide in `SETUP.md`

## Built by

Saicharan Gundlapally — Product Manager at Medtronic
