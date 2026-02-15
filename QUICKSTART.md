# 🚀 QUICK START GUIDE

Get your assignment generator running in 5 minutes!

## Prerequisites

- Python 3.11+ installed
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- OpenAI account with credits ([Add credits](https://platform.openai.com/account/billing))

## Local Setup (3 Steps)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file:
```bash
cp .env.example .env
```

Edit `.env`:
```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
OPENAI_MODEL=gpt-3.5-turbo
FLASK_ENV=development
```

### 3. Run Application

```bash
python app.py
```

Open: http://localhost:5000

## Deploy to Render.com (5 Steps)

### 1. Create GitHub Repository

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR-USERNAME/assignment-generator.git
git push -u origin main
```

### 2. Sign Up for Render

Go to https://render.com and create free account

### 3. Create Web Service

- Click "New +" → "Web Service"
- Connect GitHub repository
- Name: `assignment-generator`
- Everything else auto-detected from `render.yaml`

### 4. Add Environment Variable

- Go to "Environment" tab
- Add variable:
  - Key: `OPENAI_API_KEY`
  - Value: `sk-proj-your-key-here`

### 5. Deploy

- Click "Create Web Service"
- Wait 2-5 minutes
- Your app is live! 🎉

## Test Your Deployment

Visit: `https://your-app-name.onrender.com/health`

Should return:
```json
{
  "status": "healthy",
  "api_key_configured": true,
  "model": "gpt-3.5-turbo"
}
```

## Common Issues

### "insufficient_quota" error
→ Add credits to OpenAI account: https://platform.openai.com/account/billing

### "Import Error: No module named services"
→ Make sure you're in project root directory

### Port already in use
→ Change PORT in .env or kill process: `lsof -ti:5000 | xargs kill`

## What You Built

✅ Full-stack web application  
✅ AI-powered content generation  
✅ Professional document creation  
✅ Deployed to the cloud  

## Next Steps

1. **Customize**: Edit `static/css/style.css` for branding
2. **Add Features**: Implement user authentication
3. **Monetize**: Add payment system (Stripe)
4. **Scale**: Add rate limiting and caching

---

**Need help?** Check README.md for detailed documentation!
