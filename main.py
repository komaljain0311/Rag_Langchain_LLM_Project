import os
import shutil
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import bcrypt

import database
import models
import ai_engine
from pydantic import BaseModel

# Create DB tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="AI Web Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Dependency for DB
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic models for API
class AuthRequest(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    query: str
    username: str

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.post("/register")
def register(req: AuthRequest, db: Session = Depends(get_db)):
    # Check if user exists
    user = db.query(models.User).filter(models.User.username == req.username).first()
    if user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Hash password
    hashed = bcrypt.hashpw(req.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    new_user = models.User(username=req.username, password_hash=hashed)
    db.add(new_user)
    db.commit()
    return {"message": "User registered successfully"}

@app.post("/login")
def login(req: AuthRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == req.username).first()
    if not user or not bcrypt.checkpw(req.password.encode('utf-8'), user.password_hash.encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Log login
    log_entry = models.LoginLog(username=req.username)
    db.add(log_entry)
    db.commit()
    
    return {"message": "Login successful", "username": req.username}

@app.post("/upload")
def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    file_path = f"temp_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Process PDF with AI Engine
    chunks = ai_engine.process_pdf(file_path)
    
    os.remove(file_path)
    return {"message": f"Successfully processed {file.filename} into {chunks} chunks"}

@app.post("/chat")
def chat(req: ChatRequest):
    # Pass query to AI Engine
    answer = ai_engine.ask_question(req.query)
    return {"answer": answer}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
