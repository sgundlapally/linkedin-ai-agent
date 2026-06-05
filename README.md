# LinkedIn AI Agent

An AI-powered LinkedIn automation agent built with Azure Functions, Claude AI, and Twilio WhatsApp. Posts daily thought leadership content inspired by real trending topics in Product Management and Tech.

## What it does

- Searches trending PM and Tech topics every morning
- Uses Claude AI to write an original, professional post inspired by the trend
- Sends the draft to your WhatsApp with Approve, Edit, Regenerate, or Skip options
- Posts to LinkedIn automatically on approval
- Sends a daily activity report at 9pm via WhatsApp
- Built-in safety filters — never posts anything controversial or unprofessional

## Tech Stack

- **Azure Functions** — serverless compute, timer and HTTP triggers
- **Anthropic Claude API** — AI post generation with safety guardrails
- **Twilio WhatsApp API** — human-in-the-loop approval workflow
- **LinkedIn API** — publishing posts programmatically
- **Azure Blob Storage** — state management between sessions
- **NewsAPI** — real-time trending topic discovery

## Architecture

- `function_app.py` — main Azure Functions app with 3 triggers
- `shared/claude_client.py` — Claude API integration with prompt engineering
- `shared/whatsapp_client.py` — Twilio WhatsApp integration
- `shared/linkedin_client.py` — LinkedIn API integration
- `shared/trending.py` — trending topic discovery via NewsAPI
- `shared/state_store.py` — Azure Blob Storage state management

## How it works

1. Every morning at 9am CT the agent searches for trending PM/Tech topics
2. Claude writes an original post inspired by the trend
3. Post arrives on your WhatsApp with 4 options:
   - Approve → posts to LinkedIn immediately
   - Edit → opens a form to edit before posting
   - Regenerate → Claude writes a completely different post
   - Skip → no post today
4. Every evening at 9pm a daily summary is sent to WhatsApp

## Setup

1. Clone this repo
2. Copy `local.settings.template.json` to `local.settings.json`
3. Fill in your API keys:
   - Anthropic API key (console.anthropic.com)
   - Twilio Account SID and Auth Token (twilio.com)
   - LinkedIn Access Token and Person URN (linkedin.com/developers)
   - Azure Storage connection string
   - NewsAPI key (newsapi.org)
4. Run `func start` to test locally
5. Deploy to Azure with `func azure functionapp publish`

See full setup guide in `SETUP.md`

## Built by

Saicharan Gundlapally — Product Manager at Medtronic  
Building AI tools to automate and amplify professional presence on LinkedIn.
