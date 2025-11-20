# 🚀 CrewAI Psych Agent – FastAPI + Groq + PostgreSQL

Project backend for AI Psychologist Agent using:

- **FastAPI**
- **CrewAI (multi-agent)**
- **Groq API**
- **PostgreSQL**
- **psycopg (Postgres driver)**

Database stores:
- chat sessions
- messages
- agent replies

---

# 📦 1. Setup Virtual Environment (venv)

```bash
python3 -m venv venv
```

Activate venv:

### Mac / Linux
```bash
source venv/bin/activate
```

### Windows (PowerShell)
```powershell
venv\Scripts\activate
```

Verify:

```bash
which python
python --version
```

---

# 📄 2. Create `.env`

Create a `.env` file in project root:

```
user=YOUR_DB_USER
password=YOUR_DB_PASSWORD
host=YOUR_DB_HOST
port=5432
dbname=postgres

GROQ_API_KEY=YOUR_GROQ_KEY
GROQ_MODEL=llama-3.1-70b-versatile

OPENAI_API_KEY=dummy
```

❗ **Never commit `.env` to Git.**

---

# 📥 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

If required:

```bash
pip install psycopg[binary]
pip install python-dotenv
```

---

# 🧪 4. Test Database Connection

Run:

```bash
python test-db.py
```

Expected output:

```
Connection successful!
Current Time: ...
Connection closed.
```

---

# ▶️ 5. Run FastAPI App

```bash
uvicorn app:app --reload
```

Open in browser:

```
http://localhost:8000
http://localhost:8000/docs
```

---

# 🧩 6. Project Structure

```
crewAiPhsycologue/
│
├── app.py
├── db.py
├── crew_runner.py
├── test-db.py
├── requirements.txt
├── .env
└── venv/
```

---

# 💬 7. `/chat` API Example

POST `/chat`

```json
{
  "session_id": null,
  "user_id": "12345",
  "message": "Aku lagi stres"
}
```

Response:

```json
{
  "session_id": "uuid-generated",
  "reply": "Saya memahami perasaanmu..."
}
```

---

# 🛠 8. Daily Dev Routine

```bash
source venv/bin/activate
uvicorn app:app --reload
```

Stop:

```bash
deactivate
```

---

# 🎉 Enjoy building your AI Psych Agent!
