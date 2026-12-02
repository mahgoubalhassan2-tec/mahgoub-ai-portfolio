# Mahgoub — Personal AI Portfolio

A dark, futuristic personal portfolio with a chat interface. The chat endpoint is prepared to connect to an n8n webhook.

## 1. Requirements
- Python 3.10+
- n8n account or local n8n instance (for the AI assistant connection)
- OpenAI API key added securely inside n8n credentials, not in frontend code

## 2. Setup on Windows

Open Command Prompt in this project folder and run:

```cmd
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## 3. Connect n8n later
1. Create a workflow in n8n with a **Webhook** trigger.
2. Set it to accept `POST` requests.
3. Make the workflow read `message` and `history` from the incoming JSON.
4. Connect your AI model and your approved personal knowledge.
5. Return a JSON response containing a `reply` field.
6. Copy the production webhook URL into `.env`:

```env
N8N_WEBHOOK_URL=https://your-n8n-host/webhook/your-path
```

7. Restart Flask.

## 4. Personal information
The current site uses a deliberately small public profile. Review every claim before publishing. Add only information you are comfortable sharing publicly. Do not publish student numbers, private contact details, API keys, or sensitive personal information.

## 5. Important
The assistant currently uses a demo response until the n8n webhook is configured. The website does not claim to have a working AI knowledge base yet.
