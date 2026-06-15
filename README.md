# AI Health Assistant Service

A FastAPI microservice for an AI-powered Health Assistant focusing on women's health, menopause, cognitive health, lifestyle tracking, and symptom monitoring.

## Features

- **Groq LLM Integration**: Uses `llama-3.3-70b-versatile` via LangChain.
- **Supabase PostgreSQL**: Persistent conversational memory using SQLAlchemy 2.0 async and Alembic.
- **Safety Layer**: Pre-LLM heuristic checking for medical emergencies.
- **SSE Streaming**: Supports real-time token streaming.
- **Service-to-Service Security**: API key validation for backend communication.

## Setup Instructions

1. **Clone and Install**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Environment Configuration**
   Copy `.env.example` to `.env` and fill in:
   - `GROQ_API_KEY`: Your Groq API key.
   - `DATABASE_URL`: Supabase connection string (use transaction mode, port 6543, and `postgresql+asyncpg://` schema).
   - `SERVICE_API_KEY`: Secret key for Spring Boot to authenticate.

3. **Database Migrations**
   Generate the initial migration and apply it to Supabase:
   ```bash
   alembic revision --autogenerate -m "Initial chat tables"
   alembic upgrade head
   ```

4. **Run the Server Locally**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Run with Docker**
   ```bash
   docker-compose up --build
   ```

## API Documentation

Once running, view the interactive Swagger docs at `http://localhost:8000/docs`.

### Integrations

Check the `integrations/` folder for examples on how to consume this service from a Kotlin Spring Boot backend and a React frontend.
