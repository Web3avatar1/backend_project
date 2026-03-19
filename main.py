from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from passlib.context import CryptContext

app = FastAPI()

# Database
DATABASE_URL = "sqlite:///./todo.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    password = Column(String)

class Todo(Base):
    __tablename__ = "todos"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    completed = Column(Boolean, default=False)
    owner_id = Column(Integer)

Base.metadata.create_all(bind=engine)

# DB connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# SIGNUP
@app.post("/signup")
def signup(username: str, password: str, db: Session = Depends(get_db)):
    hashed = pwd_context.hash(password)
    user = User(username=username, password=hashed)
    db.add(user)
    db.commit()
    return {"message": "User created"}

# LOGIN
@app.post("/login")
def login(username: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user or not pwd_context.verify(password, user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    return {"message": "Login successful", "user_id": user.id}

# CREATE TODO
@app.post("/todos")
def create_todo(title: str, user_id: int, db: Session = Depends(get_db)):
    todo = Todo(title=title, owner_id=user_id)
    db.add(todo)
    db.commit()
    return {"message": "Todo created"}

# GET TODOS
@app.get("/todos")
def get_todos(user_id: int, db: Session = Depends(get_db)):
    return db.query(Todo).filter(Todo.owner_id == user_id).all()

# UPDATE TODO
@app.put("/todos/{id}")
def update_todo(id: int, title: str, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == id).first()
    todo.title = title
    db.commit()
    return {"message": "Updated"}

# DELETE TODO
@app.delete("/todos/{id}")
def delete_todo(id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == id).first()
    db.delete(todo)
    db.commit()
    return {"message": "Deleted"}