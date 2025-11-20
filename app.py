# app.py
import uvicorn
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db, Session as DbSession, Message, init_db
from schemas import ChatRequest, ChatResponse
from crew_runner import run_crew_session   # tetap async, tapi dipanggil dengan await via anyio

import anyio

app = FastAPI(title="Psych Health Crew (Groq + CrewAI)")


@app.on_event("startup")
def on_startup():
    # create tables once
    init_db()


@app.post("/chat", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
):
    # 1. Cari / buat session
    if payload.session_id:
        session = db.query(DbSession).filter(DbSession.id == payload.session_id).first()

        if not session:
            session = DbSession(id=payload.session_id, user_id=payload.user_id)
            db.add(session)
            db.commit()
            db.refresh(session)

        session_id = payload.session_id
    else:
        session = DbSession(user_id=payload.user_id)
        db.add(session)
        db.commit()
        db.refresh(session)
        session_id = session.id

    # 2. Simpan pesan user
    user_msg = Message(
        session_id=session_id,
        role="user",
        agent=None,
        content=payload.message,
    )
    db.add(user_msg)
    db.commit()

    # 3. Jalankan crew (async) → FastAPI sync call via anyio
    try:
        reply_text = anyio.run(
            run_crew_session,
            db,            # db session
            session_id,    # uuid session
            payload.message
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 4. Simpan reply
    assistant_msg = Message(
        session_id=session_id,
        role="assistant",
        agent="multi-agent-crew",
        content=reply_text,
    )
    db.add(assistant_msg)
    db.commit()

    return ChatResponse(
        session_id=session_id,
        reply=reply_text
    )


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)