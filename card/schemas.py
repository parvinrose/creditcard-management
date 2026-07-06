# ===========================================================
# schemas.py  → Request/Response Validation (Pydantic)
# ===========================================================

from pydantic import BaseModel, Field, EmailStr


class PaymentRequest(BaseModel):
    transaction_id: str = Field(..., min_length=5)
    amount: float = Field(..., gt=0)


class PaymentResponse(BaseModel):
    transaction_id: str
    amount: float
    status: str


# ---------- Base response schema ----------
class EmployeeSchema(BaseModel):
    id: int
    employee_id: str
    full_name: str
    email: EmailStr
    phone: str | None = None
    department: str | None = None
    designation: str | None = None
    is_active: bool

    model_config = {
        "from_attributes": True   # enables ORM mode for SQLAlchemy
    }


# ---------- Create schema (request body) ----------
class EmployeeCreate(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    department: str
    designation: str
    is_active: bool = True


class EmployeeResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    department: str
    designation: str
    is_active: bool

    # This is **mandatory** for FastAPI to read SQLAlchemy objects
    model_config = {
        "from_attributes": True
    }


# ---------- Output schema ----------
class EmployeeOut(EmployeeSchema):
    pass

class EmployeeUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    department: str | None = None
    designation: str | None = None
    is_active: bool | None = None


class EmployeeSchema(BaseModel):
    id: int
    employee_id: str
    full_name: str
    email: EmailStr
    phone: str | None
    department: str | None
    designation: str | None
    is_active: bool

    class Config:
        orm_mode = True


    
