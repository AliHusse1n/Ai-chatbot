from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .database import Base, engine
from .dependencies import get_db, get_current_user
from . import models, schemas, auth
from .ai_service import generate_reply
from .rate_limit import check_rate_limit

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Customer Support Chatbot API")

@app.get("/")
def root():
    return {"message": "AI Customer Support Chatbot API is running"}

@app.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.email == user.email)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists")

    return auth.register_user(db, user.username, user.email, user.password)

@app.post("/login", response_model=schemas.Token)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    token = auth.login_for_access_token(db, payload.username, payload.password)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return {"access_token": token, "token_type": "bearer"}

@app.post("/sessions", response_model=schemas.SessionOut)
def create_session(
    payload: schemas.SessionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    session = models.ChatSession(title=payload.title or "New Chat", owner_id=current_user.id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

@app.get("/sessions", response_model=list[schemas.SessionOut])
def list_sessions(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return (
        db.query(models.ChatSession)
        .filter(models.ChatSession.owner_id == current_user.id)
        .order_by(models.ChatSession.created_at.desc())
        .all()
    )

@app.post("/chat/{session_id}", response_model=schemas.ChatResponse)
def chat(
    session_id: int,
    payload: schemas.ChatRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if not check_rate_limit(current_user.id):
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Try again later.")

    session = (
        db.query(models.ChatSession)
        .filter(
            models.ChatSession.id == session_id,
            models.ChatSession.owner_id == current_user.id
        )
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    user_message = models.Message(role="user", content=payload.message, session_id=session.id)
    db.add(user_message)
    db.commit()

    history = (
        db.query(models.Message)
        .filter(models.Message.session_id == session.id)
        .order_by(models.Message.created_at.asc())
        .all()
    )
    conversation_messages = [{"role": m.role, "content": m.content} for m in history]

    assistant_reply = generate_reply(conversation_messages)

    assistant_message = models.Message(
        role="assistant",
        content=assistant_reply,
        session_id=session.id,
    )
    db.add(assistant_message)
    db.commit()

    return {
        "session_id": session.id,
        "user_message": payload.message,
        "assistant_message": assistant_reply,
    }

@app.get("/chat/{session_id}/messages", response_model=list[schemas.MessageOut])
def get_messages(
    session_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    session = (
        db.query(models.ChatSession)
        .filter(
            models.ChatSession.id == session_id,
            models.ChatSession.owner_id == current_user.id
        )
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return (
        db.query(models.Message)
        .filter(models.Message.session_id == session.id)
        .order_by(models.Message.created_at.asc())
        .all()
    )

@app.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    session = (
        db.query(models.ChatSession)
        .filter(
            models.ChatSession.id == session_id,
            models.ChatSession.owner_id == current_user.id
        )
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    db.delete(session)
    db.commit()
    return {"message": f"Session {session_id} deleted"}
