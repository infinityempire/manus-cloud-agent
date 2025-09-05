# 🤖 Manus Cloud Agent (Free Edition)

Autonomous cloud agent that responds in Telegram, runs GitLab Pipelines, downloads artifacts, and publishes GitHub Releases. Uses free AI (Groq/LLaMA3) instead of paid OpenAI.

## ✨ Features

- 🤖 **Free AI Chat** - Powered by Groq/LLaMA3
- 🚀 **GitLab CI/CD** - Trigger and monitor pipelines
- 📦 **Artifact Management** - Download build artifacts
- 🎯 **GitHub Releases** - Automated release publishing
- 🔒 **Admin Controls** - Restricted build/release commands
- 🌍 **Hebrew Support** - Native Hebrew interface

## 📋 Commands

| Command | Description | Admin Only |
|---------|-------------|------------|
| `/start` | Show help and available commands | ❌ |
| `/ask <text>` | Chat with AI (Groq/LLaMA3) | ❌ |
| `/build` | Trigger GitLab pipeline + wait for completion | ✅ |
| `/release` | Upload latest artifact to GitHub Release | ✅ |
| `/status` | Show system status and environment | ❌ |

## 🔧 Environment Variables

### Required
```bash
# Telegram Bot
TELEGRAM_TOKEN=your_telegram_bot_token

# Groq AI (Free)
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.1-8b-instant

# GitLab
GITLAB_HOST=https://gitlab.com
GITLAB_PROJECT_ID=your_project_id
GITLAB_BRANCH=main
GITLAB_TOKEN=your_gitlab_token

# GitHub
GITHUB_OWNER=your_github_username
GITHUB_REPO=your_repo_name
GITHUB_TOKEN=your_github_token
```

### Optional
```bash
# Admin restriction (if not set, all users can use build/release)
ADMIN_USER_ID=your_telegram_user_id
```

## 🚀 Deployment

### Railway / Render / Fly.io

1. **Fork this repository**
2. **Connect to your cloud platform**
3. **Set environment variables**
4. **Deploy as Worker** (not HTTP service)
5. **Check logs for "Bot started"**

### Docker

```bash
# Build
docker build -t manus-cloud-agent .

# Run
docker run -d \
  -e TELEGRAM_TOKEN=your_token \
  -e GROQ_API_KEY=your_key \
  -e GITLAB_TOKEN=your_token \
  -e GITLAB_PROJECT_ID=your_id \
  -e GITHUB_OWNER=your_username \
  -e GITHUB_REPO=your_repo \
  -e GITHUB_TOKEN=your_token \
  manus-cloud-agent
```

## 🔑 Setup Guide

### 1. Get Groq API Key (Free)
1. Visit https://console.groq.com
2. Sign up for free account
3. Create API key
4. Set `GROQ_API_KEY`

### 2. Create Telegram Bot
1. Message @BotFather on Telegram
2. Use `/newbot` command
3. Get token and set `TELEGRAM_TOKEN`
4. Get your user ID and set `ADMIN_USER_ID`

### 3. GitLab Configuration
1. Create Personal Access Token with `api` scope
2. Set `GITLAB_TOKEN`
3. Get project ID from project settings
4. Set `GITLAB_PROJECT_ID`

### 4. GitHub Configuration
1. Create Personal Access Token with `repo` scope
2. Set `GITHUB_TOKEN`, `GITHUB_OWNER`, `GITHUB_REPO`

## 🔄 Workflow

1. **User sends `/build`**
2. **Bot triggers GitLab pipeline**
3. **Waits for completion (~10 minutes)**
4. **Downloads artifacts (APK/ZIP)**
5. **User sends `/release`**
6. **Bot creates GitHub Release**
7. **Uploads artifact as asset**
8. **Returns download URL**

## 🛠️ Customization

### Change GitLab Job Name
Edit `gitlab_client.py`:
```python
# Change this line in get_latest_successful_artifacts()
job_name: str = "your_job_name"  # Default: "build_debug_apk"
```

### Change AI Model
Set environment variable:
```bash
GROQ_MODEL=llama-3.1-70b-versatile  # More powerful model
```

### Update Dependencies
Edit `requirements.txt` and rebuild.

## 🔒 Security

- ✅ No API keys stored in code
- ✅ Admin-only build/release commands
- ✅ Environment-based configuration
- ✅ Secure token handling

## 📊 Monitoring

Use `/status` command to check:
- Environment variables status
- Latest artifact info
- Last release URL
- GitHub release status

## 🐛 Troubleshooting

### Bot not responding
- Check `TELEGRAM_TOKEN`
- Verify bot is running in logs

### Build fails
- Check `GITLAB_TOKEN` permissions
- Verify `GITLAB_PROJECT_ID`
- Check GitLab pipeline logs

### Release fails
- Check `GITHUB_TOKEN` permissions
- Verify repository exists
- Ensure artifact was downloaded

### AI not working
- Check `GROQ_API_KEY`
- Verify Groq account status
- Try different model

## 📝 License

MIT License - Feel free to modify and distribute.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Submit pull request

---

**Made with ❤️ for the Manus community**

