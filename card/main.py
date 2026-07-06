# =====================================================
# IMPORTS
# =====================================================
from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base, Session

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded

from fastapi.security import OAuth2PasswordRequestForm
from uuid import uuid4

from jose import jwt, JWTError
from datetime import datetime, timedelta
from dotenv import load_dotenv
from passlib.context import CryptContext

from .schemas import EmployeeSchema

from sqlalchemy import MetaData

from pydantic import BaseModel

metadata = MetaData()

import os, uuid, time, csv, io, logging

from sqlalchemy import (
    create_engine, Column, Integer, String, Boolean,
    ForeignKey, Table
)
from fastapi import Query

from sqlalchemy.orm import relationship, declarative_base

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .schemas import EmployeeCreate, EmployeeUpdate , EmployeeResponse

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import (
    Column, Integer, String, Boolean,
    ForeignKey, Table, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, Session
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta



# =====================================================
# LOAD ENV
# =====================================================
load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Credit Card Payment System RBAC")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./payment.db")
SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

# =====================================================
# APP INIT
# =====================================================
app = FastAPI(title=APP_NAME, version="1.0.0")

# =====================================================
# CORS CONFIGURATION
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # allow all origins (change in production)
    allow_credentials=True,
    allow_methods=["*"],          # GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],          # Authorization, Content-Type, etc.
)

# =====================================================
# LOGGER
# =====================================================
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("api-logger")

# =====================================================
# RATE LIMITING
# =====================================================
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

@app.exception_handler(RateLimitExceeded)
def rate_limit_handler(request: Request, exc):
    return JSONResponse(status_code=429, content={"success": False, "message": "Too many requests"})

# =====================================================
# DATABASE
# =====================================================
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


# =====================================================
# RBAC TABLES
# =====================================================
role_permissions = Table(
    "role_permissions",
    metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True),
    extend_existing=True  # <--- This allows redefining the table
)




# DATABASE URL
DATABASE_URL = "sqlite:///./rbac.db"

# ENGINE & SESSION
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# DEPENDENCY
def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =====================================================
# MODELS
# =====================================================


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)  # ADMIN / MANAGER / STAFF

class Permission(Base):
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)

    name = Column(String, unique=True)

    roles = relationship(
        "Role",
        secondary=role_permissions,
        back_populates="permissions"
    )

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    password = Column(String)
    is_active = Column(Boolean, default=True)
    role_id = Column(Integer, ForeignKey("roles.id"))

    role = relationship("Role")




class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    txn_id = Column(String, index=True)
    amount = Column(Float)
    category = Column(String)
    status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)


class Card(Base):
    __tablename__ = "cards"
    id = Column(Integer, primary_key=True)
    card_number = Column(String, unique=True)
    card_holder = Column(String)
    card_type = Column(String)
    limit_amount = Column(Float)
    status = Column(String, default="ACTIVE")
    owner = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String, nullable=False)
    department = Column(String, nullable=False)
    designation = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)


Base.metadata.create_all(bind=engine)


# =====================================================
# SCHEMAS
# =====================================================
class SignupSchema(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    password: str = Field(min_length=6)

class LoginSchema(BaseModel):
    username: str
    password: str

class TransactionSchema(BaseModel):
    amount: float = Field(gt=0)
    category: str = Field(min_length=3)


class CardCreate(BaseModel):
    card_holder: str = Field(min_length=3)
    card_type: str
    limit_amount: float = Field(gt=0)




# =====================================================
# UTIL
# =====================================================
def mask_card(num: str):
    return "XXXX-XXXX-XXXX-" + num[-4:]



# =====================================================
# ASSOCIATION TABLE (MUST BE ABOVE MODELS)
# =====================================================
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True),
)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
SECRET_KEY = "RBAC_SECRET_KEY_123"
ALGORITHM = "HS256"


# =====================================================
# AUTH HELPERS
# =====================================================
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user

def require_permission(permission_name: str):
    def checker(user: User = Depends(get_current_user)):
        user_permissions = [p.name for p in user.role.permissions]
        if permission_name not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied"
            )
        return user
    return checker



# =====================================================
# DEPENDENCIES
# =====================================================

# Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Secret and algorithm
SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

# Function to create JWT token
def create_token(data: dict):
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

# Function to get current logged-in user from token
bearer_scheme = HTTPBearer()

def get_current_user(token: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    try:
        return jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# Dependency to check admin access
def admin_required(user: dict = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access only"
        )
    return 




# =====================================================
# SECURITY
# =====================================================
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)



# =========================
# Get current user from JWT
# =========================
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload   # dict -> {"user": "...", "role": "..."}
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

# =========================
# Role Required Dependency
# =========================
def role_required(allowed_roles: list[str]):
    def dependency(user: dict = Depends(get_current_user)):
        if "role" not in user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Role not found in token"
            )

        if user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied"
            )

        return user

    return dependency



# =====================================================
# PERFORMANCE METRICS
# =====================================================
@app.middleware("http")
async def performance_logger(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = round(time.time() - start, 4)
    logger.info(f"{request.method} {request.url.path} | {duration}s")
    response.headers["X-Response-Time"] = str(duration)
    return response

# =====================================================
# CENTRAL ERROR HANDLER
# =====================================================
@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    logger.error(str(exc))
    return JSONResponse(status_code=500, content={"success": False, "message": "Internal server error"})

# =====================================================
# AUTH APIs
# =====================================================
@app.post("/signup")
def signup(data: SignupSchema, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(400, "User already exists")
    user = User(username=data.username, password=data.password)
    db.add(user)
    db.commit()
    return {"success": True, "message": "Signup successful"}



limiter = Limiter(key_func=get_remote_address)


@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    if not user or user.password != hash_password(form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    token = create_access_token({
        "user": user.username,
        "role": user.role
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }



# =====================================================
# INITIAL SETUP (RUN ONCE)
# =====================================================
@app.post("/setup")
def setup(db: Session = Depends(get_db)):
    if db.query(Role).first():
        return {"message": "RBAC already initialized"}

    # Permissions
    view_p = Permission(name="view_cards")
    create_p = Permission(name="create_cards")
    delete_p = Permission(name="delete_cards")

    # Roles
    admin_role = Role(
        name="ADMIN",
        permissions=[view_p, create_p, delete_p]
    )
    user_role = Role(
        name="USER",
        permissions=[view_p]
    )

    # Users
    admin = User(
        username="admin",
        password=hash_password("admin123"),
        role=admin_role
    )
    user = User(
        username="user",
        password=hash_password("user123"),
        role=user_role
    )

    db.add_all([admin_role, user_role, admin, user])
    db.commit()

    return {"message": "RBAC setup completed"}

# =====================================================
# PROTECTED APIs
# =====================================================
@app.get("/cards")
def view_cards(
    user: User = Depends(require_permission("view_cards"))
):
    return {"message": f"{user.username} can view cards"}

@app.post("/cards")
def create_card(
    user: User = Depends(require_permission("create_cards"))
):
    return {"message": "Card created"}

@app.delete("/cards/{card_id}")
def delete_card(
    card_id: int,
    user: User = Depends(require_permission("delete_cards"))
):
    return {"message": f"Card {card_id} deleted"}


# =====================================================
# ADMIN APIs
# =====================================================

@app.put("/admin/cards/{card_id}/block")
def block_card(
    card_id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(admin_required)
):
    """
    Block a card (ADMIN only)
    """
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    card.status = "BLOCKED"
    db.commit()

    return {
        "success": True,
        "message": "Card blocked successfully",
        "card_id": card.id,
        "status": card.status
    }


@app.put("/admin/cards/{card_id}/activate")
def activate_card(
    card_id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(admin_required)
):
    """
    Activate a blocked card (ADMIN only)
    """
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    card.status = "ACTIVE"
    db.commit()

    return {
        "success": True,
        "message": "Card activated successfully",
        "card_id": card.id,
        "status": card.status
    }



# =====================================================
# TRANSACTION APIs
# =====================================================
@app.post("/transaction")
def create_transaction(data: TransactionSchema, db: Session = Depends(get_db), user=Depends(get_current_user)):
    status_txn = "FAILED" if data.amount > 50000 else "SUCCESS"
    txn = Transaction(txn_id=uuid.uuid4().hex[:8], amount=data.amount, category=data.category, status=status_txn)
    db.add(txn)
    db.commit()
    return {"success": True, "transaction_id": txn.txn_id, "status": status_txn}

@app.get("/transactions")
def list_transactions(page: int = 1, size: int = 10, db: Session = Depends(get_db), user=Depends(get_current_user)):
    offset = (page - 1) * size
    txns = db.query(Transaction).offset(offset).limit(size).all()
    return {"page": page, "size": size, "data": [{"txn_id": t.txn_id, "amount": t.amount, "status": t.status} for t in txns]}

# =====================================================
# ADMIN APIs
# =====================================================
@app.get("/admin/dashboard")
def admin_dashboard(db: Session = Depends(get_db), admin=Depends(admin_required)):
    return {
        "users": db.query(User).count(),
        "transactions": db.query(Transaction).count(),
        "failed_transactions": db.query(Transaction).filter(Transaction.status == "FAILED").count(),
        "time": datetime.utcnow(),
    }

@app.get("/admin/transactions")
def admin_transactions(db: Session = Depends(get_db), admin=Depends(admin_required)):
    txns = db.query(Transaction).all()
    return [{"txn_id": t.txn_id, "amount": t.amount, "category": t.category, "status": t.status, "date": t.created_at} for t in txns]

@app.get("/admin/export/csv")
def export_csv(db: Session = Depends(get_db), admin=Depends(admin_required)):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Txn ID", "Amount", "Category", "Status", "Date"])
    for t in db.query(Transaction).all():
        writer.writerow([t.txn_id, t.amount, t.category, t.status, t.created_at])
    output.seek(0)
    return StreamingResponse(output, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=transactions.csv"})

# =====================================================
# ANALYTICS
# =====================================================
@app.get("/analytics")
def analytics(db: Session = Depends(get_db), user=Depends(get_current_user)):
    txns = db.query(Transaction).all()
    total = sum(t.amount for t in txns)
    return {"total_transactions": len(txns), "total_amount": total}



# =====================================================
# EMPLOYEE APIs (HRMS)
# =====================================================


# GET all employees
@app.get("/employees", response_model=list[EmployeeSchema])
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Employee).all()
    return employees

# 🔹 CREATE EMPLOYEE


@app.post("/employees/add", response_model=EmployeeSchema)
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db)):
    # check duplicate email or employee_id
    if db.query(Employee).filter(
        (Employee.email == data.email) | (Employee.employee_id == data.employee_id)
    ).first():
        raise HTTPException(status_code=400, detail="Employee already exists")

    # check role exists
    if data.role_id:
        role = db.query(Role).filter(Role.id == data.role_id).first()
        if not role:
            raise HTTPException(status_code=400, detail="Role not found")

    employee = Employee(**data.dict())
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee

# 🔹 UPDATE EMPLOYEE
@app.put(
    "/employees/{pk}/edit",
    dependencies=[Depends(role_required(["ADMIN", "MANAGER"]))]
)
def employee_update(
    pk: int,
    data: EmployeeUpdate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(Employee.id == pk).first()
    if not employee:
        raise HTTPException(404, "Employee not found")

    for key, value in data.dict().items():
        setattr(employee, key, value)

    db.commit()
    return {"success": True, "message": "Employee updated"}


# 🔹 DEACTIVATE EMPLOYEE
@app.put(
    "/employees/{pk}/deactivate",
    dependencies=[Depends(role_required(["ADMIN"]))]
)
def employee_deactivate(
    pk: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(Employee.id == pk).first()
    if not employee:
        raise HTTPException(404, "Employee not found")

    employee.is_active = False
    db.commit()

    return {"success": True, "message": "Employee deactivated"}




# =====================================================
# HEALTH CHECK
# =====================================================
@app.get("/health")
def health():
    return {"status": "UP", "database": "CONNECTED", "time": datetime.utcnow()}
