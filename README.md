# Multi-Agent DevOps Incident Analysis System

A cost-effective multi-agent system for automated DevOps incident analysis, remediation, and notification.

## 🏗️ Architecture

The system uses 6 specialized AI agents coordinated by an orchestrator:

1. **Orchestrator Agent** - Manages workflow between agents
2. **Log Reader Agent** - Parses and classifies operational logs
3. **Remediation Agent** - Maps issues to solutions *(coming soon)*
4. **Cookbook Agent** - Generates actionable runbooks *(coming soon)*
5. **Slack Agent** - Sends real-time notifications *(coming soon)*
6. **JIRA Agent** - Creates tickets for critical issues *(coming soon)*

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` and add your **OpenRouter API key** (required):

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=meta-llama/llama-3.2-3b-instruct:free
```

**Optional integrations:**
- **Slack**: Add `SLACK_WEBHOOK_URL` for notifications
- **JIRA**: Add `JIRA_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` for ticket creation

### 3. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📋 Features

- ✅ **Log Upload** - Support for .txt, .log, .json files
- ✅ **AI-Powered Analysis** - Error detection and classification
- ✅ **Structured Output** - JSON format at each agent step
- ✅ **Real-time Dashboard** - Live processing status
- ⏳ **Slack Notifications** - Coming soon
- ⏳ **JIRA Integration** - Coming soon
- ⏳ **Runbook Export** - Coming soon

## 💰 Cost Optimization

To keep costs low:
- Uses **free OpenRouter models** by default (`llama-3.2-3b-instruct:free`)
- Estimated cost: **$0.01-0.05 per log analysis**
- Token usage optimization with structured prompts

## 🔑 Required API Keys

### OpenRouter (Required)
1. Sign up at [openrouter.ai](https://openrouter.ai)
2. Get your API key from the dashboard
3. Add to `.env` as `OPENROUTER_API_KEY`

### Slack Webhook (Optional - FREE)
1. Go to [api.slack.com/apps](https://api.slack.com/apps)
2. Create a new app
3. Add "Incoming Webhooks" feature
4. Copy webhook URL to `.env` as `SLACK_WEBHOOK_URL`

### JIRA API (Optional - FREE tier)
1. Go to [id.atlassian.com](https://id.atlassian.com)
2. Create API token
3. Add credentials to `.env`:
   - `JIRA_URL` (e.g., https://your-domain.atlassian.net)
   - `JIRA_EMAIL` (your Atlassian email)
   - `JIRA_API_TOKEN` (the token you created)

## 📁 Project Structure

```
Antigravity/
├── agents/
│   ├── base_agent.py          # Base class for all agents
│   ├── orchestrator.py        # Workflow coordinator
│   ├── log_reader_agent.py    # Log parser & classifier
│   └── ...                    # Other agents (incremental)
├── examples/
│   └── sample_logs.txt        # Sample logs for testing
├── utils/
│   └── __init__.py
├── app.py                     # Streamlit UI
├── config.py                  # Configuration management
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
└── README.md                 # This file
```

## 🧪 Testing

Try the system with sample logs:

```bash
# Run the app
streamlit run app.py

# Upload: examples/sample_logs.txt
# Or paste logs directly in the UI
```

## 📖 Usage

1. **Upload logs** via file upload or paste directly
2. **Click "Analyze Logs"** to start the workflow
3. **View results** including:
   - Error count and severity
   - Categorized issues
   - AI-generated analysis
   - Structured JSON output
4. **Export results** as JSON for further processing

## 🛠️ Development

The system is built incrementally:

- ✅ **Phase 1**: Core infrastructure, orchestrator, log reader
- 🔄 **Phase 2**: Remediation & cookbook agents *(in progress)*
- 📅 **Phase 3**: Slack & JIRA integration *(planned)*

## 📝 License

MIT License - feel free to use and modify!

## 🤝 Contributing

This is a hackathon project. Feel free to extend with additional agents or integrations!
