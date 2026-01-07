# AI Chatbot Backend with RAG Pipeline

A production-ready Django REST Framework backend for an intelligent chatbot featuring Retrieval-Augmented Generation (RAG), user authentication with JWT, persistent chat history, and automated background tasks.

## 🌟 Features

- **User Authentication**: Secure signup/login with JWT tokens
- **RAG Pipeline**: Combines document retrieval (FAISS) with AI generation (OpenAI GPT)
- **Chat History**: Persistent storage of conversations organized by sessions
- **Background Tasks**: Automated email verification and old chat cleanup
- **RESTful API**: Clean, well-documented endpoints
- **Admin Interface**: Django admin for content management

## 🏗️ Architecture

### Technology Stack

- **Framework**: Django 5.1 + Django REST Framework
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Vector Store**: FAISS for document embeddings
- **Embeddings**: Sentence-Transformers (`all-MiniLM-L6-v2`)
- **AI Model**: OpenAI GPT-3.5/4
- **Background Jobs**: APScheduler
- **CORS**: django-cors-headers

### Project Structure

```
RAG_chat/
├── apps/
│   ├── authentication/    # User signup, login, JWT
│   ├── chat/             # Chat sessions and messages
│   ├── rag/              # RAG pipeline and vector store
│   └── tasks/            # Background scheduler
├── backend/              # Django project settings
├── data/                 # Vector store data (auto-created)
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
└── manage.py            # Django management script
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip
- OpenAI API key (for full RAG functionality)

### Installation

1. **Clone the repository** (or navigate to the project directory)

```bash
cd RAG_chat
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure environment variables**

Copy `.env.example` to `.env` and update the values:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=your-openai-api-key-here
```

4. Run database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Index sample documents** (creates FAQ knowledge base)

```bash
python manage.py index_documents
```

6. **Create a superuser** (for admin access)

```bash
python manage.py createsuperuser
```

7. **Run the development server**

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## 📚 API Documentation

### Base URL

```
http://localhost:8000/api/
```

### Authentication Endpoints

#### 1. POST `/api/auth/signup/` - Register a new user

**Request:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response (201 Created):**
```json
{
  "message": "User registered successfully. Please check your email for verification.",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "email_verified": false
  },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

#### 2. POST `/api/auth/login/` - Log in

**Request:**
```json
{
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "email_verified": false
  },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

#### 3. GET `/api/auth/profile/` - Get current user profile

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "email_verified": false
}
```

#### 4. POST `/api/auth/token/refresh/` - Refresh access token

**Request:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Chat Endpoints

#### 5. GET `/api/chat-history/` - Retrieve all chat sessions

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "title": "What is RAG?",
    "message_count": 4,
    "last_message": {
      "role": "assistant",
      "content": "RAG stands for Retrieval-Augmented Generation...",
      "created_at": "2026-01-05T20:15:00Z"
    },
    "created_at": "2026-01-05T20:10:00Z",
    "updated_at": "2026-01-05T20:15:00Z"
  }
]
```

#### 6. GET `/api/chat-history/{session_id}/` - Get specific chat session

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "title": "What is RAG?",
  "message_count": 4,
  "messages": [
    {
      "id": 1,
      "role": "user",
      "content": "What is RAG?",
      "retrieved_documents": [],
      "created_at": "2026-01-05T20:10:00Z"
    },
    {
      "id": 2,
      "role": "assistant",
      "content": "RAG stands for Retrieval-Augmented Generation...",
      "retrieved_documents": [
        {
          "id": 1,
          "title": "What is RAG?",
          "content": "RAG stands for Retrieval-Augmented Generation...",
          "similarity_score": 0.92
        }
      ],
      "created_at": "2026-01-05T20:10:05Z"
    }
  ],
  "created_at": "2026-01-05T20:10:00Z",
  "updated_at": "2026-01-05T20:15:00Z"
}
```

#### 7. POST `/api/chat/` - Send a message to the chatbot

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request (New Session):**
```json
{
  "message": "How do I use this chatbot?"
}
```

**Request (Existing Session):**
```json
{
  "message": "Can you tell me more about the features?",
  "session_id": 1
}
```

**Response (200 OK):**
```json
{
  "session_id": 1,
  "user_message": {
    "id": 3,
    "role": "user",
    "content": "How do I use this chatbot?",
    "retrieved_documents": [],
    "created_at": "2026-01-05T20:20:00Z"
  },
  "assistant_message": {
    "id": 4,
    "role": "assistant",
    "content": "To use this chatbot: 1) First, sign up or log in...",
    "retrieved_documents": [
      {
        "id": 2,
        "title": "How to use this chatbot?",
        "content": "To use this chatbot: 1) First, sign up or log in...",
        "similarity_score": 0.89
      }
    ],
    "created_at": "2026-01-05T20:20:02Z"
  },
  "rag_metadata": {
    "documents_found": 1,
    "used_fallback": false
  }
}
```

#### 8. DELETE `/api/chat-history/{session_id}/` - Delete a chat session

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (204 No Content)**

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | Auto-generated |
| `DEBUG` | Debug mode | `True` |
| `OPENAI_API_KEY` | OpenAI API key | Required for RAG |
| `EMBEDDING_MODEL` | Model for embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| `TOP_K_DOCUMENTS` | Number of docs to retrieve | `3` |
| `EMAIL_BACKEND` | Email backend | `console` |

### Background Tasks

The system automatically runs these scheduled tasks:

- **Old Chat Cleanup**: Runs daily at 2:00 AM, deletes sessions older than 30 days
- **Email Verification**: Queued immediately after user signup

## 🧪 Testing

### Using Postman

Import the `POSTMAN_COLLECTION.json` file (see next section) to test all endpoints.

### Test Flow

1. **Signup** → Get access token
2. **Login** → Verify authentication
3. **Send Chat Message** → Test RAG pipeline
4. **View Chat History** → Verify persistence
5. **Query with no matching documents** → Test fallback response

### Test Cases for RAG Pipeline

1. **Query with existing document**: "What is RAG?"
   - ✅ Should return relevant document snippet + AI response
   - ✅ `documents_found` should be > 0
   - ✅ `used_fallback` should be `false`

2. **Query with no matching document**: "What's the weather today?"
   - ✅ Should return AI fallback response
   - ✅ `documents_found` should be 0
   - ✅ `used_fallback` should be `true`

3. **Latency check**:
   - ✅ Response should be under 5 seconds

## 📖 How It Works

### RAG Pipeline Integration

The RAG pipeline combines two key components:

1. **Document Retrieval (FAISS)**:
   - Documents are embedded using Sentence-Transformers
   - Stored in a FAISS vector index for fast similarity search
   - User queries are embedded and matched against the index
   - Top-k most relevant documents are retrieved

2. **Response Generation (OpenAI GPT)**:
   - Retrieved documents are formatted as context
   - Context + user query + chat history sent to GPT
   - GPT generates informed, context-aware responses
   - If no documents found, GPT provides general answer

### Database Model Structure

```python
# Authentication
User (Django built-in)
UserProfile → User (email verification)

# Chat
ChatSession → User (conversation container)
Message → ChatSession (individual messages)

# RAG
Document (knowledge base articles)
```

**Design Rationale**:
- Normalized structure for scalability
- JSON fields for flexible metadata storage
- Indexes on foreign keys for query performance
- Soft deletes kept simple (just deletion)

### JWT Authentication & Security

- **Password Security**: Django's built-in hashing (PBKDF2)
- **Token Lifetime**: Access tokens expire in 1 hour, refresh in 7 days
- **Token Rotation**: Refresh tokens rotate on use
- **CORS**: Configured for localhost development
- **Validation**: Email uniqueness, password strength enforced

### AI Response Generation Process

1. User sends message
2. Query embedded using Sentence-Transformers
3. FAISS searches vector store for top-3 similar documents
4. Documents formatted as context
5. Context + query + chat history sent to OpenAI
6. GPT generates contextual response
7. Response and retrieved docs saved to database

### Background Task Scheduling

Using APScheduler with BackgroundScheduler:

- **Scheduler starts** on Django app ready
- **Cron triggers** for scheduled jobs
- **One-off jobs** for immediate tasks (email verification)
- **Thread-safe** execution

## 🔌 External Services Integration

1. **OpenAI API**:
   - Set `OPENAI_API_KEY` in `.env`
   - Uses `gpt-3.5-turbo` model
   - Fallback to document-only responses if not configured

2. **Email (Optional)**:
   - Development: Console backend (prints to terminal)
   - Production: Configure SMTP settings in `.env`

3. **Database**:
   - Development: SQLite (zero configuration)
   - Production: PostgreSQL (set `DATABASE_URL`)

## 🚀 Future Enhancements

1. **Real-time Knowledge Base Updates**:
   - Webhook endpoint to add documents
   - Auto-reindex on document changes
   - Incremental index updates

2. **Multi-user Chat Sessions**:
   - WebSocket support for real-time chat
   - Shared session permissions
   - Collaborative Q&A

3. **Advanced RAG Features**:
   - Hybrid search (keyword + semantic)
   - Document ranking algorithms
   - Source attribution in responses

4. **Analytics**:
   - Query analytics dashboard
   - Popular topics tracking
   - Response quality metrics

## 📖 Technical Q&A

### 1. How did you integrate the RAG pipeline for the chatbot, and what role does document retrieval play in the response generation?

The RAG (Retrieval-Augmented Generation) pipeline integration follows a **two-stage architecture** that combines semantic search with AI generation:

**Stage 1: Document Retrieval**
- Documents from the knowledge base are converted into vector embeddings using **Sentence-Transformers** (`all-MiniLM-L6-v2` model)
- These embeddings are stored in a **FAISS (Facebook AI Similarity Search)** vector index for efficient similarity-based retrieval
- When a user sends a query, it's converted into an embedding vector using the same model
- FAISS performs cosine similarity search to find the top-k (default: 3) most relevant documents based on semantic similarity
- Each retrieved document includes metadata (title, content) and a similarity score

**Stage 2: Response Generation**
- Retrieved documents are formatted as context, including their titles and full content
- This context is combined with the user's query and recent conversation history (last 5 messages)
- The combined prompt is sent to the AI model (OpenAI GPT-3.5 or Google Gemini)
- The AI generates a contextually-aware response that references the retrieved documents
- If no relevant documents are found (similarity below threshold), the AI provides a general response

**Role of Document Retrieval:**
- **Grounding:** Prevents AI hallucinations by providing factual source material
- **Accuracy:** Ensures responses are based on actual knowledge base content
- **Transparency:** Users can see which documents were used (source attribution)
- **Flexibility:** Knowledge base can be updated without retraining the AI model
- **Hybrid Intelligence:** Combines the retrieval system's precision with AI's natural language generation

**Implementation Details:**
- Code location: `apps/rag/pipeline.py` - `RAGPipeline.generate_response()`
- Vector store: `apps/rag/vector_store.py` - FAISS index management
- Embedding model: Sentence-Transformers for 384-dimensional vectors
- Similarity metric: Cosine similarity for semantic matching

---

### 2. What database and model structure did you use for storing user and chat history, and why did you choose this approach?

**Database Choice: SQLite (Development) / PostgreSQL (Production-Ready)**

I chose SQLite for development due to:
- Zero configuration required
- File-based storage (simple deployment)
- Perfect for prototyping and testing
- Easy migration to PostgreSQL for production

**Database Model Structure:**

```
User (Django built-in)
├── UserProfile (1-to-1)
│   ├── email_verified: Boolean
│   ├── verification_token: String
│   └── created_at/updated_at: DateTime
│
└── ChatSession (1-to-many)
    ├── title: String
    ├── created_at/updated_at: DateTime
    └── Message (1-to-many)
        ├── role: Enum (user/assistant/system)
        ├── content: Text
        ├── retrieved_documents: JSON
        └── created_at: DateTime

Document (RAG Knowledge Base)
├── title: String
├── content: Text
├── metadata: JSON
├── embedding: JSON (optional)
└── is_active: Boolean
```

**Design Rationale:**

1. **Normalized Structure:** Each entity has a single responsibility
   - `ChatSession`: Groups related messages into conversations
   - `Message`: Stores individual messages with role-based typing
   - `UserProfile`: Extends User model without modifying Django's built-in User

2. **JSON Fields for Flexibility:**
   - `retrieved_documents`: Stores RAG context without separate tables
   - `metadata`: Allows flexible document categorization/tagging
   - Enables schema-less data for evolving requirements

3. **Timestamp Tracking:**
   - `created_at`: Track when sessions/messages were created
   - `updated_at`: Auto-updates on session modification (for sorting)
   - Enables time-based queries for cleanup tasks

4. **Foreign Key Relationships:**
   - Cascade deletion: Deleting a user removes their sessions and messages
   - Related names: Easy reverse lookups (`user.chat_sessions.all()`)
   - Indexed for query performance

5. **Ordering:**
   - ChatSessions ordered by `-updated_at` (most recent first)
   - Messages ordered by `created_at` (chronological conversation flow)

**Why This Approach:**
- **Scalability:** Can handle thousands of sessions and messages per user
- **Query Efficiency:** Indexed foreign keys ensure fast retrieval
- **Data Integrity:** Cascade deletes prevent orphaned records
- **Flexibility:** JSON fields adapt to changing requirements
- **Best Practices:** Follows Django ORM conventions

---

### 3. How did you implement user authentication using JWT? What security measures did you take for handling passwords and tokens?

**JWT Implementation:**

I used **djangorestframework-simplejwt** for stateless authentication:

**Token Flow:**
1. User signs up/logs in → Server generates access + refresh tokens
2. Client stores tokens (typically in secure storage)
3. Client includes access token in `Authorization: Bearer <token>` header
4. Server validates token on protected endpoints
5. When access token expires (1 hour), client uses refresh token to get a new one

**Configuration:**
```python
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),      # Short-lived
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),     # Long-lived
    'ROTATE_REFRESH_TOKENS': True,                   # Generate new refresh on use
    'BLACKLIST_AFTER_ROTATION': True,                # Invalidate old refresh tokens
    'AUTH_HEADER_TYPES': ('Bearer',),
}
```

**Security Measures Implemented:**

**1. Password Security:**
- **Hashing:** Django's built-in PBKDF2 algorithm with SHA256
  - Industry-standard key derivation function
  - 320,000 iterations (computationally expensive for attackers)
  - Random salt per password (prevents rainbow table attacks)
- **Validation:** Django's password validators enforce:
  - Minimum length (8 characters)
  - Not too similar to user attributes
  - Not in common password list
  - Not entirely numeric
- **Never stored in plain text:** Passwords are hashed before database storage

**2. Token Security:**
- **Short Access Token Lifetime:** 1 hour limits exposure if compromised
- **Token Rotation:** Refresh tokens rotate on use (old ones invalidated)
- **Blacklisting:** Rotated refresh tokens blacklisted to prevent reuse
- **Signature Verification:** Tokens signed with SECRET_KEY (prevents tampering)
- **Stateless Validation:** No database lookup needed for every request

**3. Authentication Flow Security:**
- **Email Uniqueness:** Enforced at database level
- **Username Uniqueness:** Django built-in validation
- **HTTPS Requirement (Production):** Tokens transmitted securely
- **CORS Configuration:** Restricts which origins can access the API
- **No Credentials in URLs:** Tokens only in headers (not query params)

**4. Additional Security Measures:**
- **Rate Limiting (Recommended for Production):** Prevent brute-force attacks
- **Email Verification:** Optional verification system implemented
- **Secure SECRET_KEY:** Environment variable, not hardcoded
- **DEBUG=False in Production:** Prevents sensitive info leakage

**Code Locations:**
- Authentication views: `apps/authentication/views.py`
- JWT configuration: `backend/settings.py`
- Password validators: Django built-in

---

### 4. How does the chatbot generate responses using the AI model (GPT-3) after retrieving documents?

**Response Generation Process:**

The chatbot supports two AI providers: **OpenAI GPT** and **Google Gemini** (configurable via environment variable).

**Step-by-Step Process:**

**1. Context Preparation:**
```python
# Retrieved documents formatted as context
context = """
Here are some relevant documents that might help answer the question:

Document 1: What is RAG?
RAG stands for Retrieval-Augmented Generation...

Document 2: How RAG works
The RAG pipeline combines retrieval with generation...
"""
```

**2. System Message Construction:**
```python
if has_documents:
    system_message = (
        "You are a helpful AI assistant. Use the provided documents to answer "
        "the user's question. If the documents don't contain relevant information, "
        "you can provide a general answer but mention that it's not based on "
        "the provided documents."
    )
else:
    system_message = (
        "You are a helpful AI assistant. No relevant documents were found for "
        "this query, so provide the best general answer you can based on your knowledge."
    )
```

**3. Conversation History Integration:**
```python
# Include last 5 messages for context
messages = [{"role": "system", "content": system_message}]

for msg in chat_history[-5:]:
    messages.append({
        "role": msg['role'],      # 'user' or 'assistant'
        "content": msg['content']
    })
```

**4. User Query with Context:**
```python
user_message = f"{context}\n\nQuestion: {query}"
messages.append({"role": "user", "content": user_message})
```

**5. AI Model Invocation (OpenAI Example):**
```python
response = openai.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=messages,
    temperature=0.7,      # Balance between creativity and consistency
    max_tokens=500        # Limit response length
)

ai_response = response.choices[0].message.content
```

**6. Error Handling:**
- **Quota/Rate Limits:** Provides clear error messages with solutions
- **Invalid API Key:** Guides user to check configuration
- **Fallback Mode:** If no API key, returns document content directly
- **Timeout Handling:** Graceful degradation on API failures

**Why This Works:**
- **Contextual Awareness:** AI sees both documents and conversation history
- **Source Grounding:** Explicit instruction to use provided documents
- **Transparency:** AI acknowledges when documents don't help
- **Conversation Continuity:** History maintains context across messages
- **Controlled Generation:** Temperature and max_tokens prevent runaway responses

**Alternative: Google Gemini:**
- Uses `gemini-pro` model
- Similar prompt engineering approach
- Free tier available (60 requests/minute)
- Configurable via `AI_PROVIDER=gemini` in `.env`

**Code Location:** `apps/rag/pipeline.py` - `_generate_with_openai()` and `_generate_with_gemini()`

---

### 5. How did you schedule and implement background tasks for cleaning up old chat history, and how often do these tasks run?

**Background Task Implementation:**

I used **APScheduler (Advanced Python Scheduler)** with Django integration for background job management.

**Architecture:**

**1. Scheduler Setup:**
```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

# Global scheduler instance
scheduler = BackgroundScheduler()
```

**2. Scheduled Jobs:**

**A. Old Chat Cleanup (Recurring):**
```python
def cleanup_old_chats():
    """Delete chat sessions older than 30 days"""
    cutoff_date = timezone.now() - timedelta(days=30)
    old_sessions = ChatSession.objects.filter(updated_at__lt=cutoff_date)
    count = old_sessions.count()
    
    if count > 0:
        old_sessions.delete()  # Cascade deletes messages too
        logger.info(f"Deleted {count} chat sessions older than 30 days")

# Schedule: Daily at 2:00 AM
scheduler.add_job(
    cleanup_old_chats,
    trigger=CronTrigger(hour=2, minute=0),
    id='cleanup_old_chats',
    name='Cleanup old chat sessions',
    replace_existing=True
)
```

**B. Email Verification (On-Demand):**
```python
def send_verification_email_task(user_id):
    """Send verification email to user"""
    user = User.objects.get(id=user_id)
    verification_url = f"http://localhost:8000/verify/{user.profile.verification_token}"
    
    send_mail(
        subject="Verify your email address",
        message=f"Click: {verification_url}",
        from_email='noreply@example.com',
        recipient_list=[user.email],
    )

def queue_verification_email(user_id):
    """Queue email immediately after signup"""
    scheduler.add_job(
        send_verification_email_task,
        args=[user_id],
        id=f'verify_email_{user_id}',
        replace_existing=True
    )
```

**3. Django Integration:**
```python
# apps/tasks/apps.py
class TasksConfig(AppConfig):
    def ready(self):
        """Start scheduler when Django starts"""
        from .scheduler import start_scheduler
        start_scheduler()
```

**Schedule Frequencies:**

| Task | Frequency | Trigger Type | Time |
|------|-----------|--------------|------|
| Old Chat Cleanup | Daily | Cron | 2:00 AM |
| Email Verification | Immediate | On-demand | After signup |

**Why This Approach:**

**Advantages:**
- **In-Process:** No external dependencies (Celery, Redis)
- **Simple Setup:** Works out of the box
- **Thread-Safe:** Background threads don't block Django
- **Persistent:** Survives Django restarts
- **Flexible:** Supports cron, interval, and one-off jobs

**Trade-offs:**
- **Single Server:** Not distributed (fine for small-to-medium apps)
- **Memory Resident:** Stops when Django stops
- **No Task Queue:** For production, consider Celery + RabbitMQ/Redis

**Production Recommendations:**
- Use **Celery** with **Redis/RabbitMQ** for distributed task queue
- Use **Celery Beat** for cron-like scheduling
- Enable task result backend for monitoring
- Implement retry logic with exponential backoff

**Code Location:** `apps/tasks/scheduler.py`

---

### 6. What testing strategies did you use to ensure the functionality of the chatbot, authentication, and background tasks?

**Testing Approach:**

I implemented a **multi-layered testing strategy** combining API testing, manual verification, and automated test cases.

**1. Postman Collection Testing:**

**Automated Test Suite:**
- Complete Postman collection with 11+ endpoints
- Pre-defined test cases for critical flows
- Environment variables for token management
- Response validation scripts

**Test Coverage:**
- **Authentication Flow:**
  - Signup with valid/invalid data
  - Login with correct/incorrect credentials
  - Token refresh mechanism
  - Profile retrieval with authorization
  
- **Chat Functionality:**
  - New session creation
  - Message sending with RAG response
  - Chat history retrieval
  - Session deletion
  
- **RAG Pipeline:**
  - Query with existing document (should find relevant docs)
  - Query with no matching document (should use fallback)
  - Latency check (response < 5 seconds)

**2. Manual Testing Strategy:**

**A. Authentication Testing:**
```
✓ User registration with email verification
✓ Duplicate email/username handling
✓ Password strength validation
✓ Login with email and password
✓ JWT token generation and validation
✓ Token expiration and refresh
✓ Unauthorized access prevention
```

**B. Chat Testing:**
```
✓ Create new chat session
✓ Send messages and receive AI responses
✓ Retrieve chat history
✓ Message persistence across sessions
✓ Document retrieval accuracy
✓ Conversation context maintenance
```

**C. Background Task Testing:**
```
✓ Email verification queued after signup (console output)
✓ Old chat cleanup (manual trigger)
✓ Scheduler startup on Django ready
✓ Job logging and error handling
```

**3. Unit Testing (Recommended for Production):**

**Framework:** Django TestCase with REST Framework's APIClient

**Example Test Structure:**
```python
# apps/authentication/tests.py
class AuthenticationTests(TestCase):
    def test_user_signup_success(self):
        """Test successful user registration"""
        response = self.client.post('/api/auth/signup/', {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'SecurePass123!',
            'password2': 'SecurePass123!'
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn('tokens', response.data)
    
    def test_duplicate_email_rejected(self):
        """Test duplicate email is rejected"""
        # Create first user...
        # Attempt duplicate...
        self.assertEqual(response.status_code, 400)

# apps/chat/tests.py
class ChatTests(TestCase):
    def test_send_message_creates_session(self):
        """Test message creates new session"""
        # Authenticate user...
        # Send message...
        self.assertEqual(ChatSession.objects.count(), 1)

# apps/rag/tests.py
class RAGPipelineTests(TestCase):
    def test_document_retrieval(self):
        """Test documents are retrieved correctly"""
        # Index test documents...
        # Search query...
        self.assertGreater(len(results), 0)
```

**Run tests:** `python manage.py test`

**4. Integration Testing:**

**End-to-End Flows:**
- Complete user journey: signup → login → chat → history
- RAG pipeline: query → retrieval → AI response → storage
- Background tasks: signup → email queued → sent

**5. Error Handling Testing:**

```
✓ Invalid credentials (401)
✓ Expired tokens (401)
✓ Missing authentication (401)
✓ Malformed requests (400)
✓ OpenAI API errors (quota, rate limit)
✓ Database errors (integrity, foreign key)
```

**6. Performance Testing:**

```
✓ Response latency < 5 seconds
✓ Multiple concurrent requests
✓ Large chat history retrieval
✓ Vector search performance
```

**Testing Tools Used:**
- **Postman:** API endpoint testing
- **Django Test Framework:** Unit/integration tests
- **Console Output:** Email verification logs
- **Django Admin:** Database inspection
- **Browser DevTools:** Network monitoring

**Test Documentation:**
- Postman collection: `POSTMAN_COLLECTION.json`
- Test cases documented in collection descriptions
- README includes test flow instructions

---

### 7. What external services (APIs, databases, search engines) did you integrate, and how did you set up and configure them?

**External Services Integration:**

**1. OpenAI API (Optional - Primary AI Provider)**

**Purpose:** Natural language response generation

**Setup:**
```bash
# 1. Create account at https://platform.openai.com/
# 2. Generate API key at https://platform.openai.com/api-keys
# 3. Add to .env file
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
AI_PROVIDER=openai
```

**Configuration:**
```python
# backend/settings.py
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# apps/rag/pipeline.py
import openai
openai.api_key = settings.OPENAI_API_KEY

response = openai.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=messages,
    temperature=0.7
)
```

**Pricing:** Pay-per-use (~$0.002 per 1K tokens)

---

**2. Google Gemini API (Alternative - Free Tier)**

**Purpose:** Free AI response generation alternative

**Setup:**
```bash
# 1. Get free API key at https://aistudio.google.com/app/apikey
# 2. Add to .env file
GEMINI_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx
AI_PROVIDER=gemini
```

**Configuration:**
```python
import google.generativeai as genai

genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

response = model.generate_content(prompt)
```

**Free Tier:** 60 requests/minute, perfect for development

---

**3. FAISS (Facebook AI Similarity Search)**

**Purpose:** Vector similarity search for document retrieval

**Setup:**
```bash
# Install via requirements.txt
pip install faiss-cpu  # CPU version
# OR
pip install faiss-gpu  # GPU version (if CUDA available)
```

**Configuration:**
```python
# apps/rag/vector_store.py
import faiss
import numpy as np

# Create FAISS index (L2 distance)
dimension = 384  # Embedding dimension
index = faiss.IndexFlatL2(dimension)

# Add document embeddings
index.add(embeddings_matrix)

# Search for similar documents
distances, indices = index.search(query_embedding, k=3)
```

**Storage:** Local file system (`./data/vector_store/`)

---

**4. Sentence-Transformers (Hugging Face)**

**Purpose:** Convert text to semantic embeddings

**Setup:**
```bash
pip install sentence-transformers
```

**Configuration:**
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

# Generate embeddings
embeddings = model.encode(["text1", "text2"])
# Output shape: (2, 384)
```

**Model:** `all-MiniLM-L6-v2` (22M parameters, 384 dimensions)

---

**5. SQLite / PostgreSQL Database**

**Development (SQLite):**
```python
# Default - no setup needed
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

**Production (PostgreSQL):**
```bash
# 1. Install PostgreSQL
# 2. Create database
createdb rag_chatbot

# 3. Update .env
DATABASE_URL=postgresql://user:password@localhost:5432/rag_chatbot

# 4. Install adapter
pip install psycopg2-binary

# 5. Update settings.py
import dj_database_url
DATABASES = {
    'default': dj_database_url.config(
        default='sqlite:///db.sqlite3'
    )
}
```

---

**6. Email Service (SMTP)**

**Development (Console Backend):**
```python
# Prints emails to console
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

**Production (Gmail SMTP Example):**
```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

---

**External Service Summary:**

| Service | Type | Cost | Setup Complexity | Required? |
|---------|------|------|------------------|-----------|
| OpenAI API | AI Generation | Paid | Easy | Optional |
| Google Gemini | AI Generation | Free | Easy | Optional |
| FAISS | Vector Search | Free | Medium | Yes |
| Sentence-Transformers | Embeddings | Free | Easy | Yes |
| SQLite | Database | Free | Zero | Yes (Dev) |
| PostgreSQL | Database | Free | Medium | Recommended (Prod) |
| SMTP Email | Notifications | Free/Paid | Easy | Optional |

**Configuration Files:**
- `.env` - API keys and secrets
- `.env.example` - Template with all variables
- `requirements.txt` - Python dependencies
- `backend/settings.py` - Django configuration

---

### 8. How would you expand this chatbot to support more advanced features, such as real-time knowledge base updates or multi-user chat sessions?

**Proposed Expansions:**

**1. Real-Time Knowledge Base Updates**

**Current Limitation:** Documents are indexed once; adding new docs requires manual re-indexing.

**Enhancement Plan:**

**A. Webhook Endpoint for Document Updates:**
```python
# apps/rag/views.py
class DocumentUpdateWebhook(APIView):
    """Receive document updates from external systems"""
    
    def post(self, request):
        # Validate webhook signature
        if not validate_webhook_signature(request):
            return Response(status=401)
        
        document_data = request.data
        
        # Add or update document
        doc, created = Document.objects.update_or_create(
            id=document_data['id'],
            defaults={
                'title': document_data['title'],
                'content': document_data['content'],
                'metadata': document_data.get('metadata', {})
            }
        )
        
        # Trigger incremental index update
        from apps.rag.vector_store import update_document_in_index
        update_document_in_index(doc)
        
        return Response({'status': 'indexed'}, status=200)
```

**B. Incremental FAISS Index Updates:**
```python
def update_document_in_index(document):
    """Add/update single document without full reindex"""
    # Generate embedding
    embedding = embedding_model.encode([document.content])
    
    # Remove old embedding if exists
    if document.id in index_mapping:
        old_index = index_mapping[document.id]
        index.remove_ids(np.array([old_index]))
    
    # Add new embedding
    new_index = index.add(embedding)
    index_mapping[document.id] = new_index
    
    # Save updated index
    save_index()
```

**C. Auto-Reindexing on Document Changes:**
```python
# apps/rag/models.py
from django.db.models.signals import post_save

@receiver(post_save, sender=Document)
def auto_index_document(sender, instance, created, **kwargs):
    """Auto-index when document is saved"""
    if instance.is_active:
        update_document_in_index(instance)
```

**D. Admin Interface for Document Management:**
- Upload CSV/JSON files with bulk documents
- Edit documents directly in Django admin
- Preview documents before publishing
- Version control for document changes

---

**2. Multi-User Chat Sessions (Collaborative Chatbot)**

**Current Limitation:** Each session belongs to one user.

**Enhancement Plan:**

**A. Shared Sessions with Permissions:**
```python
# apps/chat/models.py
class ChatSession(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_sessions')
    participants = models.ManyToManyField(User, through='SessionParticipant', related_name='shared_sessions')
    is_collaborative = models.BooleanField(default=False)
    
class SessionParticipant(models.Model):
    PERMISSIONS = [
        ('view', 'Can View'),
        ('chat', 'Can Chat'),
        ('admin', 'Can Manage'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE)
    permission_level = models.CharField(max_length=10, choices=PERMISSIONS)
    joined_at = models.DateTimeField(auto_now_add=True)
```

**B. WebSocket Support for Real-Time Updates:**
```python
# Install Django Channels
pip install channels channels-redis

# consumers.py
class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.session_id = self.scope['url_route']['kwargs']['session_id']
        self.room_group_name = f'chat_{self.session_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']
        
        # Get AI response
        response = await get_ai_response(message, self.session_id)
        
        # Broadcast to all participants
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': response,
                'user': self.scope['user'].username
            }
        )
```

**C. Session Invitations:**
```python
# apps/chat/views.py
class InviteToSessionAPI(APIView):
    """Invite users to shared chat session"""
    
    def post(self, request, session_id):
        session = ChatSession.objects.get(id=session_id, owner=request.user)
        invitee_email = request.data['email']
        permission = request.data.get('permission', 'chat')
        
        # Create invitation
        invitation = SessionInvitation.objects.create(
            session=session,
            invitee_email=invitee_email,
            permission_level=permission,
            token=str(uuid.uuid4())
        )
        
        # Send invitation email
        send_invitation_email(invitation)
        
        return Response({'status': 'invited'})
```

---

**3. Additional Advanced Features**

**A. Contextual Follow-up Questions:**
```python
def generate_follow_up_questions(response, retrieved_docs):
    """Suggest relevant follow-up questions based on response"""
    prompt = f"""
    Based on this conversation:
    User: {query}
    Assistant: {response}
    
    Suggest 3 relevant follow-up questions the user might ask.
    """
    
    suggestions = llm.generate(prompt)
    return suggestions
```

**B. Source Attribution UI:**
- Display which documents were used for each response
- Link to original document sources
- Highlight relevant excerpts

**C. Multi-Modal RAG:**
- Support images in knowledge base
- Use CLIP for image-text embeddings
- Answer questions about visual content

**D. Conversation Analytics:**
- Track popular queries
- Identify knowledge gaps
- Measure response quality (thumbs up/down)

**E. Custom AI Personalities:**
- Configure chatbot tone and style
- Domain-specific expertise (legal, medical, technical)
- Fine-tuned models for specific use cases

**F. Caching Layer:**
```python
from django.core.cache import cache

def get_ai_response_cached(query):
    cache_key = f"response:{hash(query)}"
    cached = cache.get(cache_key)
    
    if cached:
        return cached
    
    response = generate_response(query)
    cache.set(cache_key, response, timeout=3600)  # 1 hour
    return response
```

**Implementation Priority:**
1. **Phase 1:** Real-time document updates (webhook + incremental indexing)
2. **Phase 2:** Multi-user sessions (permissions + invitations)
3. **Phase 3:** WebSocket real-time chat
4. **Phase 4:** Analytics and source attribution
5. **Phase 5:** Multi-modal and advanced features

---

## 📝 Admin Interface

Access the Django admin at `http://localhost:8000/admin/`

Features:
- Manage users and profiles
- View/edit documents
- Monitor chat sessions
- Review messages

## 📄 License

This project is for educational and demonstration purposes.
