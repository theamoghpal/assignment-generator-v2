# 🏗️ Architecture & Design Principles

## Overview

This project follows **professional software engineering practices** with a clean, maintainable architecture.

## Design Principles Applied

### 1. **Separation of Concerns (SoC)**

Each component has a single, well-defined responsibility:

- **Flask App** (`app.py`): Routes, request handling, response formatting
- **Services**: Business logic (content, references, documents)
- **Templates**: Presentation layer (HTML/CSS/JS)

**Why?** Changes to one layer don't affect others. Easier to debug and test.

### 2. **Service Layer Pattern**

Business logic is encapsulated in service classes:

```
app.py (Controller)
   ↓
services/ (Business Logic)
   ├── ContentService
   ├── ReferenceService
   └── DocumentService
```

**Benefits:**
- ✅ Reusable across different interfaces (web, API, CLI)
- ✅ Easy to test independently
- ✅ Can swap implementations without changing app code

### 3. **Dependency Injection**

Services receive their dependencies through constructor:

```python
content_service = ContentService(
    api_key=OPENAI_API_KEY,
    model=OPENAI_MODEL
)
```

**Why?** Easy to:
- Mock for testing
- Change configurations
- Switch implementations

### 4. **Single Responsibility Principle (SRP)**

Each service does ONE thing well:

- `ContentService`: Generate content ✅
- `ReferenceService`: Fetch references ✅
- `DocumentService`: Create Word docs ✅

**Not:** One service doing all three ❌

### 5. **DRY (Don't Repeat Yourself)**

Common functionality extracted to helpers:

```python
# Used in multiple services
@staticmethod
def extract_json(text: str) -> dict:
    # JSON extraction logic here
```

### 6. **Error Handling**

Graceful degradation with proper error messages:

```python
try:
    references = reference_service.get_references(...)
except Exception as e:
    # Continue without references instead of crashing
    references = []
```

### 7. **Configuration Management**

All configuration in environment variables:

```python
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-3.5-turbo')
```

**Why?** Same code works in dev, staging, production.

## Code Organization

### Directory Structure

```
assignment_generator_v2/
├── app.py                 # Entry point, routes
├── services/              # Business logic
│   ├── __init__.py        # Package initialization
│   ├── content_service.py # Content generation
│   ├── reference_service.py # Reference management
│   └── document_service.py  # Document creation
├── static/                # Frontend assets
├── templates/             # HTML templates
└── outputs/               # Generated files
```

### Service Structure

Each service follows this pattern:

```python
class ServiceName:
    """Docstring explaining purpose"""
    
    def __init__(self, dependencies):
        """Initialize with dependencies"""
        pass
    
    @staticmethod
    def helper_method():
        """Static helpers for pure functions"""
        pass
    
    def public_method(self):
        """Public API methods"""
        pass
```

## Data Flow

### Request Processing

```
User Request
    ↓
Flask Route (app.py)
    ↓
Input Validation
    ↓
Service Layer
    ├── ContentService.generate_content()
    ├── ReferenceService.get_references()
    ├── ContentService.add_citations()
    └── DocumentService.create_document()
    ↓
Response
    ↓
User Downloads File
```

### Error Handling Flow

```
Service Method
    ↓
Try Block (API call)
    ↓
Exception? → Catch → Log → Return graceful error
    ↓
Success? → Continue → Return result
```

## Performance Optimizations

### 1. **Lazy Initialization**

Services only created when app starts, not per request:

```python
# App startup
content_service = ContentService(...)

# Per request (reuses same instance)
@app.route('/generate')
def generate():
    content = content_service.generate_content(...)
```

### 2. **Automatic Cleanup**

Old files removed automatically:

```python
def cleanup_old_files(folder, max_age_hours=1):
    # Removes files older than 1 hour
```

### 3. **Efficient JSON Parsing**

Extracts JSON without loading entire response:

```python
match = re.search(r"\{.*\}", text, flags=re.DOTALL)
```

### 4. **Path Validation**

Prevents security issues with minimal overhead:

```python
if not file_path.resolve().parent == OUTPUT_FOLDER.resolve():
    return error
```

## Testing Strategy

### Unit Tests (Recommended)

Test each service independently:

```python
def test_content_service():
    service = ContentService(api_key="test-key")
    result = service.generate_content("test topic", 100)
    assert "article" in result
    assert "summary_150_words" in result
```

### Integration Tests

Test full workflow:

```python
def test_full_generation():
    response = client.post('/generate', json={
        'prompt': 'test',
        'word_count': 500
    })
    assert response.status_code == 200
```

## Scalability Considerations

### Current Limits

- ✅ Single server, synchronous processing
- ✅ Good for: 10-100 requests/day
- ⚠️  Not ideal for: >1000 requests/day

### Future Scaling Options

1. **Background Tasks** (Celery + Redis)
   ```python
   @celery.task
   def generate_async(prompt):
       # Process in background
   ```

2. **Caching** (Redis)
   ```python
   cached = redis.get(f"content:{hash(prompt)}")
   if cached:
       return cached
   ```

3. **Load Balancing** (Multiple instances)
   ```
   Nginx → [App1, App2, App3]
   ```

4. **Database** (PostgreSQL)
   - Store user accounts
   - Track generation history
   - Analytics

## Security Best Practices

### ✅ Implemented

- Environment variables for secrets
- Input validation
- Path traversal prevention
- Request size limits
- CORS headers (can be added)

### 🔜 Future Enhancements

- Rate limiting per IP/user
- User authentication (JWT)
- API key management
- Audit logging
- HTTPS enforcement

## Code Quality Standards

### Type Hints

```python
def generate_content(
    self,
    question: str,
    word_count: int = 1000
) -> Dict[str, str]:
```

### Docstrings

```python
"""
Generate article content with summary

Args:
    question: The topic/question
    word_count: Target word count

Returns:
    dict with 'article' and 'summary_150_words'
"""
```

### Naming Conventions

- Classes: `PascalCase`
- Functions/methods: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Private methods: `_leading_underscore`

## Comparison: Before vs After

### Before (test.py approach)

```python
# Everything in one file
# No error handling
# Hard to test
# Difficult to reuse
```

### After (This Architecture)

```python
# Organized into services
# Proper error handling
# Easy to test each component
# Reusable service classes
# Production-ready
```

## Extending the System

### Adding a New Feature

**Example: Add PDF export**

1. Create `services/pdf_service.py`:
   ```python
   class PDFService:
       def create_pdf(self, content, output_path):
           # PDF creation logic
   ```

2. Update `app.py`:
   ```python
   pdf_service = PDFService()
   
   @app.route('/generate-pdf')
   def generate_pdf():
       pdf_service.create_pdf(...)
   ```

3. No changes to existing services! ✅

## Monitoring & Debugging

### Health Check Endpoint

```bash
curl http://localhost:5000/health
```

Returns system status for monitoring tools.

### Logging

```python
import logging

logging.info(f"Generated document: {filename}")
logging.error(f"Error: {str(e)}")
```

### Metrics to Track

- Request count
- Average response time
- Error rate
- API costs
- User activity

## Conclusion

This architecture provides:

✅ **Clean Code**: Easy to read and understand  
✅ **Maintainable**: Changes isolated to specific services  
✅ **Testable**: Each component can be tested independently  
✅ **Scalable**: Can handle growth with proper infrastructure  
✅ **Professional**: Industry-standard patterns and practices  

---

**Questions?** Check README.md or create an issue!
