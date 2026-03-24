# Intelligent Hybrid RAG-Based Interview Chatbot

## Project Overview

This is a production-grade, **Intelligent Hybrid RAG-Based Interview Chatbot** designed as a **Video Game Character Designer Interviewer**. The system combines Retrieval-Augmented Generation (RAG) with a multi-agent architecture to provide comprehensive, context-aware responses during game design interviews.

### Key Features

- **🔐 Face Authentication**: Secure login using InsightFace for real-time facial recognition
- **🧠 Hybrid RAG System**: Retrieves from both vector databases (Pinecone) and relational databases (PostgreSQL)
- **🤖 Multi-Agent Architecture**: Three specialized agents (Creative, Analytical, Practical) that operate in parallel
- **⚡ Performance Optimized**: Response time < 5 seconds per query through token optimization
- **🎨 Professional Frontend**: Streamlit-based interface for intuitive user interaction
- **📚 Document Management**: Upload and automatically index PDFs and documents
- **💾 Conversation Persistence**: Complete chat history with RAG context tracking

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Streamlit Frontend                           │
│              (Authentication, Chat, Documents)                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/REST
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              Django REST Framework Backend                        │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐  ┌────────────┐  ┌──────────────┐              │
│  │   Auth App  │  │ Chatbot    │  │ Knowledge    │              │
│  │  (Face Auth)│  │ (Messaging)│  │ (Docs, QA)   │              │
│  └─────────────┘  └────────────┘  └──────────────┘              │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Services Layer                              │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  • Face Auth Service (InsightFace)                       │   │
│  │  • Document Service (PDF Processing)                     │   │
│  │  • RAG Service (Vector + Relational Retrieval)          │   │
│  │  • Agent Orchestrator (Multi-Agent Coordination)        │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
└───────────────┬──────────────────────────┬──────────────────────┘
                │                          │
                ▼                          ▼
    ┌───────────────────┐      ┌──────────────────────┐
    │  PostgreSQL       │      │  Pinecone            │
    │  (Relational DB)  │      │  (Vector DB)         │
    │                   │      │                      │
    │  • Users          │      │  • Document          │
    │  • Conversations  │      │    Embeddings        │
    │  • Questions      │      │                      │
    │  • Archetypes     │      │                      │
    └───────────────────┘      └──────────────────────┘
```

---

## Technology Stack

### Backend
- **Framework**: Django 4.2 with Django REST Framework
- **Database**: PostgreSQL 12+
- **Vector DB**: Pinecone (Free Tier)
- **Face Recognition**: InsightFace (buffalo_l model)
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **LLM**: HuggingFace open-source models (Mistral 7B)

### Frontend
- **Framework**: Streamlit 1.28+
- **HTTP Client**: Requests

### Infrastructure
- **Python**: 3.9+
- **Virtual Environment**: venv / conda
- **Package Manager**: pip

---

## Project Structure

```
setoo/
├── backend/
│   ├── config/              # Django configuration
│   │   ├── settings.py      # Main settings
│   │   ├── urls.py          # URL routing
│   │   ├── wsgi.py          # WSGI application
│   │   └── asgi.py          # ASGI application
│   │
│   ├── apps/
│   │   ├── auth/            # Face authentication app
│   │   │   ├── models.py    # FaceEncoding, AuthSession
│   │   │   ├── views.py     # Authentication endpoints
│   │   │   └── serializers.py
│   │   │
│   │   ├── chatbot/         # Conversation management
│   │   │   ├── models.py    # Conversation, Message, RAGContext
│   │   │   ├── views.py     # Chat endpoints
│   │   │   └── serializers.py
│   │   │
│   │   └── knowledge/       # Knowledge management
│   │       ├── models.py    # Document, Question, Archetype
│   │       ├── views.py     # Knowledge endpoints
│   │       └── serializers.py
│   │
│   ├── services/            # Business logic layer
│   │   ├── face_auth_service.py     # Face recognition
│   │   ├── document_service.py      # PDF processing
│   │   ├── rag_service.py           # RAG retrieval
│   │   └── agent_orchestrator.py    # Multi-agent coordination
│   │
│   ├── middleware/          # Custom middleware
│   │   └── auth_middleware.py       # Session validation
│   │
│   ├── utils/               # Utilities
│   │   └── helpers.py       # Token, prompt, monitoring utilities
│   │
│   └── manage.py            # Django management
│
├── frontend/
│   ├── app.py               # Main Streamlit app
│   │
│   ├── pages/
│   │   ├── auth.py          # Login/Register page
│   │   └── dashboard.py     # Chat, Documents, Knowledge
│   │
│   ├── utils/
│   │   └── api_client.py    # Backend API client
│   │
│   └── .streamlit/
│       └── config.toml      # Streamlit configuration
│
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
├── README.md               # This file
├── docs/
│   ├── SETUP.md           # Setup instructions
│   ├── API.md             # API documentation
│   ├── ARCHITECTURE.md    # Detailed architecture
│   └── DEPLOYMENT.md      # Deployment guide
└── scripts/
    ├── init_db.py         # Database initialization
    └── load_sample_data.py # Load sample knowledge
```

---

## Setup Instructions

### 1. Prerequisites

- Python 3.9 or higher
- PostgreSQL 12 or higher
- Git

### 2. Clone and Setup

```bash
# Clone repository
git clone <repo_url>
cd setoo

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# Required:
# - SECRET_KEY: Generate with: python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
# - DB_* : PostgreSQL credentials
# - PINECONE_API_KEY: From https://www.pinecone.io/
# - HF_MODEL_NAME: HuggingFace model to use
```

### 4. Database Setup

```bash
# Navigate to backend
cd backend

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data (optional)
python manage.py loaddata initial_data
```

### 5. Run Backend

```bash
# In backend directory
python manage.py runserver
# API will be available at http://localhost:8000/api/
```

### 6. Run Frontend

```bash
# In frontend directory (new terminal/tmux window)
cd ../frontend
streamlit run app.py
# UI will be available at http://localhost:8501/
```

---

## API Documentation

### Authentication Endpoints

#### Register User with Face
```
POST /api/auth/auth/register/
Content-Type: application/json

{
  "username": "designer_user",
  "email": "designer@example.com",
  "image_data": "<base64_encoded_image>",
  "first_name": "John",
  "last_name": "Doe"
}

Response:
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "designer_user",
    "email": "designer@example.com",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

#### Authenticate with Face
```
POST /api/auth/auth/authenticate_face/
Content-Type: application/json

{
  "image_data": "<base64_encoded_image>"
}

Response:
{
  "message": "Authentication successful",
  "token": "<auth_token>",
  "user": {...},
  "expires_at": "2024-03-29T10:00:00Z"
}
```

### Chat Endpoints

#### Create Conversation
```
POST /api/chatbot/conversations/create_conversation/
Authorization: Bearer <token>

{
  "title": "Character Design Interview"
}

Response:
{
  "id": 1,
  "title": "Character Design Interview",
  "started_at": "2023-03-22T10:00:00Z",
  "updated_at": "2023-03-22T10:00:00Z",
  "is_active": true,
  "messages": [],
  "message_count": 0
}
```

#### Send Message
```
POST /api/chatbot/conversations/<id>/send_message/
Authorization: Bearer <token>

{
  "content": "How do I design a compelling game character?"
}

Response:
{
  "user_message": {...},
  "assistant_message": {...},
  "agent_responses": [...],
  "response_time": 2.34,
  "rag_context": {...}
}
```

### Knowledge Endpoints

#### Get Interview Questions
```
GET /api/knowledge/questions/?type=design_principle&difficulty=medium
Authorization: Bearer <token>

Response:
[ {
  "id": 1,
  "question_text": "Describe your character design philosophy...",
  "question_type": "design_principle",
  "difficulty": "medium",
  "suggested_answer": "...",
  "keywords": ["character", "design", "philosophy"]
} ]
```

#### Upload Document
```
POST /api/knowledge/documents/
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: <PDF file>
title: "Game Design Guide"
document_type: "pdf"

Response:
{
  "id": 1,
  "title": "Game Design Guide",
  "document_type": "pdf",
  "is_processed": false,
  "is_indexed": false,
  "created_at": "2023-03-22T10:00:00Z"
}
```

---

## Performance Characteristics

### Response Time Targets
- **Retrieval**: < 1.5 seconds (Pinecone + PostgreSQL)
- **Agent Generation**: < 2.5 seconds (parallel execution)
- **Evaluation**: < 0.5 seconds
- **Total E2E**: < 5 seconds ✅

### Token Optimization
- **Context Truncation**: Limits vectors/records to top-3
- **Prompt Compression**: Conversation history limited to 5-10 messages
- **Estimated Tokens**: ~150-300 tokens per query response
- **Cost**: ~$0.001-0.003 per query (HuggingFace API)

---

## Key Features Deep Dive

### 1. Face Authentication
Uses InsightFace (buffalo_l model) for robust facial recognition:
- **Euclidean Distance Threshold**: 0.6 (configurable)
- **Encoding Dimension**: 512
- **Registration**: Single image enrollment
- **Authentication**: Real-time face matching against stored encodings

### 2. Hybrid RAG
- **Vector Retrieval**: Semantic search via Pinecone
- **Relational Retrieval**: Structured queries (Questions, Archetypes)
- **Context Merging**: Intelligent combination of both sources
- **Token-Optimized**: Top-K limiting (K=5 for both sources)

### 3. Multi-Agent System
Three parallel agents with specialized perspectives:

**Creative Agent**
- Focuses on narrative and character personality
- Encourages creative problem-solving
- Confidence: 0.85

**Analytical Agent**
- Covers mechanics, balance, and data-driven design
- Provides structured technical responses
- Confidence: 0.80

**Practical Agent**
- Addresses production, resources, and implementation
- Provides pragmatic guidance
- Confidence: 0.78

**Evaluator**
- Combines agent responses
- Selects or merges best perspectives
- Ensures coherent, comprehensive response

---

## Security Considerations

### Authentication
- ✅ Face encoding stored with hashing
- ✅ Session tokens with expiration (7 days)
- ✅ CORS configured for frontend
- ✅ Token validation middleware

### Data Protection
- ✅ Environment variables for secrets
- ✅ Database credentials not in code
- ✅ HTTPS recommended for production
- ✅ Input validation on all endpoints

### Privacy
- ✅ Face encodings for authentication only
- ✅ User data isolated per account
- ✅ Document ownership enforced
- ✅ Conversation privacy by default

---

## Scalability Considerations

### Database Optimization
- ✅ Proper indexing on conversation, user, document queries
- ✅ Connection pooling configured
- ✅ Document chunks for efficient retrieval

### Vector Database
- ✅ Pinecone free tier: up to 1GB vectors
- ✅ Batch indexing for documents
- ✅ Metadata filtering support

### Caching
- Consider Redis for:
  - Recently accessed documents
  - User embedding vectors
  - Frequently asked questions

### Load Balancing
- Frontend: Multiple Streamlit instances behind load balancer
- Backend: Django + Gunicorn/uWSGI with multiple workers
- Database: Connection pooling, read replicas for scaling

---

## Troubleshooting

### Face Recognition Issues
```
Error: "No face detected in image"
→ Ensure good lighting, frontal face orientation
→ Try different angles or images
→ Check image quality and resolution
```

### Connection Issues
```
Error: "Cannot connect to backend"
→ Verify Django server is running: python manage.py runserver
→ Check CORS configuration in settings.py
→ Verify API_URL in frontend config
```

### Database Issues
```
Error: "Database connection refused"
→ Ensure PostgreSQL is running
→ Verify connection credentials in .env
→ Check database exists: createdb chatbot_db
```

### Pinecone Issues
```
Error: "Pinecone initialization failed"
→ Verify API key and environment in .env
→ Check index exists or will be auto-created
→ Confirm dimension matches embedding model (384 for all-MiniLM-L6-v2)
```

---

## Production Deployment

### Docker
```dockerfile
# Dockerfile for backend
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
```

### Environment Variables (Production)
```
DEBUG=False
SECRET_KEY=<generate_new_key>
ALLOWED_HOSTS=yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_HOST=prod-db-server
DB_PORT=5432
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

### Recommendations
- Use managed PostgreSQL (AWS RDS, Azure Database, etc.)
- Use managed vector DB (Pinecone free scales, or self-hosted Milvus)
- Deploy Django with Gunicorn + Nginx
- Deploy Streamlit with Docker + app.run (Enterprise)
- Setup monitoring (Sentry, DataDog)
- Configure logging and error tracking

---

## Contributing

Contributions are welcome! Please follow:
1. PEP 8 code style
2. Type hints for functions
3. Comprehensive docstrings
4. Unit tests for new features
5. Update documentation

---

## License

This project is provided as-is for Educational and Interview purposes.

---

## Contact & Support

For issues, questions, or suggestions, please create an issue or contact the development team.

---

## Changelog

### Version 1.0.0
- Initial release with core features
- Face authentication system
- Hybrid RAG implementation
- Multi-agent architecture
- Production-grade codebase
