# 📚 Library AI Agent

> An AI-powered academic library assistant built with **Python Flask** and **IBM Watsonx.ai (Granite models)** — helping Indian engineering students discover books, build study plans, and maximize library resources.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Chat Assistant** | Natural language chat with IBM Granite — ask anything about books, studies, or the library |
| 🔍 **Smart Book Search** | Filter by subject, course, semester, difficulty, and availability |
| 📋 **Personalized Recommendations** | AI suggests books based on your course, semester, and interests |
| 👤 **Student Profile** | Save your course, semester, branch, and study goals for tailored advice |
| 📜 **Reading History** | Tracks books you've viewed across your session |
| 📌 **Book Reservation/Waitlist** | Reserve available books or join the waitlist |
| 📊 **Library Dashboard** | Visual stats — availability, categories, top subjects |
| 🗺️ **AI Study Roadmaps** | Generate week-by-week study plans for any subject |
| 📄 **AI Book Summaries** | One-click AI-generated summaries for any book |
| 🌙 **Dark Mode** | Polished light/dark theme with persistent preference |

---

## 🗂️ Project Structure

```
library_agent/
├── app.py                        # Flask app factory & entry point
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
│
├── modules/
│   ├── agent_instructions.py     # ⭐ EDITABLE agent personality & rules
│   ├── watsonx_client.py         # IBM Watsonx.ai integration
│   ├── library_data.py           # Book catalogue manager
│   └── student_profile.py       # Session-based profile & history
│
├── routes/
│   ├── main.py                   # Page routes (/, /chat, /dashboard, /profile, /search)
│   ├── books.py                  # Book catalogue routes
│   └── api.py                    # JSON API endpoints
│
├── templates/
│   ├── base.html                 # Base layout with navbar, dark mode
│   ├── index.html                # Landing page with hero & features
│   ├── chat.html                 # AI Chat interface
│   ├── dashboard.html            # Library dashboard
│   ├── profile.html              # Student profile editor
│   ├── search.html               # Advanced book search
│   ├── books.html                # Book catalogue grid
│   └── book_detail.html          # Individual book page
│
├── static/
│   ├── css/style.css             # Full custom CSS with dark mode
│   └── js/
│       ├── app.js                # Global JS (dark mode, toasts, profile)
│       ├── chat.js               # Chat interface logic
│       └── search.js             # Search & filter logic
│
└── data/
    └── library_books.json        # 20 sample books (easily expandable)
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.11+
- IBM Cloud account with Watsonx.ai access
- IBM Cloud API Key and Project ID

### 2. Clone & Set Up

```bash
# Navigate into the project folder
cd library_agent

# Create a virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy the example env file
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
IBM_API_KEY=your_ibm_cloud_api_key
IBM_PROJECT_ID=your_watsonx_project_id
IBM_URL=https://us-south.ml.cloud.ibm.com
MODEL_ID=ibm/granite-8b-code-instruct

FLASK_SECRET_KEY=your-random-secret-key-here
FLASK_DEBUG=True
```

### 4. Run the Application

```bash
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🔑 Getting IBM Watsonx.ai Credentials

1. Sign up at [IBM Cloud](https://cloud.ibm.com/)
2. Create a **Watsonx.ai** service instance
3. Navigate to **Manage → Access (IAM) → API Keys** → Create an API key
4. Open Watsonx.ai, create a **Project**, copy the Project ID from project settings
5. The default URL for US South region: `https://us-south.ml.cloud.ibm.com`

---

## ⚙️ Customizing the AI Agent

The **entire AI personality** is controlled from one file:

```
modules/agent_instructions.py
```

You can customize:

| Section | What to change |
|---|---|
| `AGENT_NAME` | Change the agent's name (default: "Grantham") |
| `AGENT_PERSONALITY` | Tone, friendliness, communication style |
| `ACADEMIC_CONTEXT` | University affiliations, exam focus |
| `RECOMMENDATION_STRATEGY` | How books are recommended |
| `AGENT_CAPABILITIES` | What the agent can do |
| `LIBRARY_POLICIES` | Hours, fine rates, borrowing limits |
| `TONE_GUIDELINES` | Language style, emoji usage |
| `SAFETY_RULES` | What topics to avoid |

---

## 📚 Adding More Books

Edit `data/library_books.json`. Each book entry follows this schema:

```json
{
  "id": "B021",
  "title": "Your Book Title",
  "authors": ["Author Name"],
  "isbn": "978-XXXXXXXXXX",
  "edition": "1st",
  "publisher": "Publisher Name",
  "year": 2024,
  "subjects": ["Subject 1", "Subject 2"],
  "courses": ["B.Tech CSE", "MCA"],
  "semesters": [5, 6],
  "difficulty": "Intermediate",
  "category": "Textbook",
  "available_copies": 3,
  "total_copies": 5,
  "location": "CS Section, Shelf X1",
  "rating": 4.5,
  "description": "Brief description of the book.",
  "tags": ["tag1", "tag2"],
  "reserved_by": []
}
```

**Categories**: `Textbook`, `Professional`, `Self-learning`, `Career`, `Reference`

**Difficulty**: `Beginner`, `Intermediate`, `Advanced`

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/chat` | Send a message to the AI |
| `POST` | `/api/chat/clear` | Clear conversation history |
| `GET`  | `/api/chat/history` | Get conversation history |
| `GET`  | `/api/books/search` | Search books with filters |
| `POST` | `/api/books/<id>/reserve` | Reserve a book / join waitlist |
| `POST` | `/api/books/<id>/cancel` | Cancel reservation |
| `POST` | `/api/books/<id>/summary` | Get AI-generated book summary |
| `GET`  | `/api/profile` | Get student profile |
| `POST` | `/api/profile` | Save student profile |
| `GET`  | `/api/history` | Get reading history |
| `GET`  | `/api/reservations` | Get current reservations |
| `POST` | `/api/roadmap` | Generate AI study roadmap |

---

## 🚢 Deployment

### Option A: Gunicorn (Production Linux)

```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 2 "app:create_app()"
```

### Option B: Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:create_app()"]
```

```bash
docker build -t library-ai-agent .
docker run -p 5000:5000 --env-file .env library-ai-agent
```

### Option C: IBM Code Engine / Cloud Foundry

1. Push your code (without `.env`) to a Git repo
2. Set environment variables in the platform dashboard
3. Deploy using the platform's Python/Flask runtime

### Environment Variables for Production

```env
FLASK_ENV=production
FLASK_DEBUG=False
FLASK_SECRET_KEY=<long-random-string>  # use: python -c "import secrets; print(secrets.token_hex(32))"
IBM_API_KEY=<your-key>
IBM_PROJECT_ID=<your-project-id>
IBM_URL=https://us-south.ml.cloud.ibm.com
MODEL_ID=ibm/granite-8b-code-instruct
```

---

## 🛠️ Troubleshooting

| Issue | Solution |
|---|---|
| `IBM_API_KEY not set` | Ensure `.env` file is in the `library_agent/` directory |
| `AuthenticationError` | Verify API key is valid and has Watsonx.ai access |
| `ProjectNotFound` | Double-check `IBM_PROJECT_ID` from your Watsonx project settings |
| AI not responding | Check `IBM_URL` matches your region (us-south / eu-de / etc.) |
| Books not loading | Verify `data/library_books.json` exists and is valid JSON |

---

## 📖 Tech Stack

- **Backend**: Python 3.11, Flask 3.x
- **AI Model**: IBM Watsonx.ai, Granite 3.3 8B Instruct
- **Frontend**: Bootstrap 5.3, Vanilla JS (ES6+), Marked.js
- **Data**: JSON flat-file (easily replaceable with SQLite/PostgreSQL)
- **Auth**: Flask sessions (server-side)

---

## 📄 License

MIT — feel free to adapt for your institution.

---

*Built for AICTE Library AI Agent Project | Powered by IBM Watsonx.ai*
