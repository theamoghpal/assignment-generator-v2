# Assignment Generator - Professional Version

A production-ready Flask web application that generates academic assignments with proper citations and references using OpenAI's GPT models.

## ✨ Features

- **AI-Powered Content Generation**: Creates comprehensive academic content
- **Automatic Citations**: Adds APA7 in-text citations throughout the text
- **Reference Management**: Fetches and validates academic references
- **Professional Formatting**: Generates properly formatted Word documents
- **Clean Architecture**: Service-based design for maintainability
- **Production Ready**: Deployed on Render, Railway, or any cloud platform

## 📁 Project Structure

```
assignment_generator_v2/
├── app.py                      # Main Flask application
├── services/                   # Business logic layer
│   ├── __init__.py
│   ├── content_service.py      # Content generation
│   ├── reference_service.py    # Reference fetching & validation
│   └── document_service.py     # Word document creation
├── static/                     # Frontend assets
│   ├── css/style.css
│   └── js/script.js
├── templates/                  # HTML templates
│   └── index.html
├── outputs/                    # Generated documents (auto-created)
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── Procfile                    # Deployment config
├── render.yaml                 # Render.com config
└── README.md                   # This file
```

## 🏗️ Architecture

### Service Layer Pattern

The application uses a **service-oriented architecture** for clean separation of concerns:

1. **Content Service** (`content_service.py`)
   - Generates article content from prompts
   - Adds APA7 in-text citations
   - Handles JSON parsing from OpenAI responses

2. **Reference Service** (`reference_service.py`)
   - Fetches academic references
   - Validates DOI links
   - Formats references in APA7 style

3. **Document Service** (`document_service.py`)
   - Creates professionally formatted Word documents
   - Handles formatting (headings, paragraphs, references)
   - Applies proper spacing and indentation

### Benefits of This Architecture

✅ **Separation of Concerns**: Each service has a single responsibility  
✅ **Testability**: Easy to write unit tests for each service  
✅ **Maintainability**: Changes to one service don't affect others  
✅ **Reusability**: Services can be used in other projects  
✅ **Scalability**: Easy to add new features or services  

## 🚀 Quick Start

### Local Development

1. **Clone/Download the project**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Create `.env` file**:
```bash
cp .env.example .env
```

4. **Add your OpenAI API key** to `.env`:
```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
OPENAI_MODEL=gpt-3.5-turbo
FLASK_ENV=development
```

5. **Run the application**:
```bash
python app.py
```

6. **Open browser**:
```
http://localhost:5000
```

## 📝 Usage

### Web Interface

1. Enter your assignment topic/question
2. Click "Generate Document"
3. Wait for AI to process (30-60 seconds)
4. Download your professionally formatted Word document

### API Endpoint

**POST** `/generate`

Request:
```json
{
  "prompt": "Write an essay on climate change",
  "word_count": 1000,
  "num_references": 5
}
```

Response:
```json
{
  "success": true,
  "filename": "assignment_20260215_123456_abc123.docx",
  "download_url": "/download/assignment_20260215_123456_abc123.docx",
  "stats": {
    "word_count": 1024,
    "num_references": 5
  }
}
```

## 🔧 Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | - | Your OpenAI API key |
| `OPENAI_MODEL` | No | `gpt-3.5-turbo` | Model to use |
| `FLASK_ENV` | No | `production` | Environment mode |
| `PORT` | No | `5000` | Server port |

### Supported Models

- `gpt-3.5-turbo` (Recommended for cost)
- `gpt-4` (Better quality, higher cost)
- `gpt-4-turbo` (Fast GPT-4)

## 💰 Cost Estimation

### GPT-3.5-Turbo (Recommended)

- Per assignment: **$0.01 - $0.03**
- 100 assignments: **$1 - $3**
- $10 credit: **~300-1000 assignments**

### GPT-4

- Per assignment: **$0.10 - $0.30**
- 100 assignments: **$10 - $30**
- $10 credit: **~30-100 assignments**

## 📦 Deployment

### Render.com (Recommended)

1. Create account at [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Render auto-detects settings from `render.yaml`
5. Add environment variable:
   - `OPENAI_API_KEY` = your key
6. Click "Create Web Service"
7. Wait 2-5 minutes for deployment

### Railway.app

1. Create account at [railway.app](https://railway.app)
2. "New Project" → "Deploy from GitHub"
3. Select your repository
4. Add environment variable: `OPENAI_API_KEY`
5. Auto-deploys in 1-2 minutes

### Manual Deployment

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variable
export OPENAI_API_KEY=your-key-here

# Run with gunicorn
gunicorn app:app
```

## 🧪 Testing

### Test API Key

```bash
python -c "from services.content_service import ContentService; cs = ContentService(); print('✅ API key works!')"
```

### Health Check

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2026-02-15T12:00:00",
  "api_key_configured": true,
  "model": "gpt-3.5-turbo"
}
```

## 🛡️ Security Best Practices

✅ API keys stored in environment variables (never in code)  
✅ File path validation to prevent directory traversal  
✅ Input validation for all user inputs  
✅ Automatic cleanup of old files  
✅ Request size limits (16MB max)  

## 🔍 Troubleshooting

### Error: "insufficient_quota"

**Problem**: No credits in OpenAI account  
**Solution**: Add credits at https://platform.openai.com/account/billing

### Error: "model_not_found"

**Problem**: API key doesn't have access to GPT-4  
**Solution**: Use `gpt-3.5-turbo` in `.env` or add GPT-4 access

### Error: "No module named 'services'"

**Problem**: Running from wrong directory  
**Solution**: `cd` into project root and run `python app.py`

### Document not generating

**Problem**: OpenAI API error or timeout  
**Solution**: Check logs, verify API key, check OpenAI status

## 📊 Performance Optimization

### Current Configuration

- ✅ Automatic file cleanup (1 hour)
- ✅ Efficient JSON parsing
- ✅ Single API call per service
- ✅ Minimal memory footprint

### Future Improvements

- [ ] Background task processing (Celery/Redis)
- [ ] Caching for common topics
- [ ] Rate limiting per user
- [ ] Database for user management
- [ ] Batch processing support

## 🚦 Monitoring

### Logs

```bash
# View application logs
tail -f app.log

# View Render logs
# Check Render dashboard → Logs tab
```

### Metrics to Track

- API request count
- Average response time
- Error rate
- OpenAI costs
- Active users

## 🤝 Contributing

Contributions welcome! Please follow these guidelines:

1. Use the service layer architecture
2. Write docstrings for all functions
3. Add type hints where applicable
4. Follow PEP 8 style guide
5. Test before submitting

## 📄 License

MIT License - feel free to use for personal or commercial projects.

## 🆘 Support

- Issues: Create a GitHub issue
- Questions: Check documentation first
- OpenAI: https://platform.openai.com/docs

## 🎯 Roadmap

- [ ] Add user authentication
- [ ] Payment integration (Stripe)
- [ ] Multiple document formats (PDF, Markdown)
- [ ] Template library
- [ ] Plagiarism checking
- [ ] Citation style options (MLA, Chicago)
- [ ] Collaborative editing
- [ ] Version history

---

**Built with ❤️ using Flask, OpenAI, and python-docx**
