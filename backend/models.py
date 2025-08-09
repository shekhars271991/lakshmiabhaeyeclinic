from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Any
from datetime import datetime
from bson import ObjectId

# Custom ObjectId field that serializes properly
class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")

class Patient(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    patient_id: str
    name: str
    phone_number: str
    address: str
    registration_date: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class PatientCreate(BaseModel):
    name: str
    phone_number: str
    address: str

class PatientUpdate(BaseModel):
    name: Optional[str] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None

class Prescription(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    filename: str
    original_filename: str
    notes: Optional[str] = None
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class Consultation(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    patient_id: str
    consultation_date: datetime
    notes: Optional[str] = None
    prescriptions: List[Prescription] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class ConsultationCreate(BaseModel):
    notes: Optional[str] = None

class AdminLogin(BaseModel):
    password: str

class Appointment(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    appointment_id: str
    patient_id: Optional[str] = None  # None for temporary patients
    patient_name: str  # Always required
    patient_phone: Optional[str] = None  # For temporary patients
    is_temporary_patient: bool = False  # True if patient profile not created yet
    appointment_date: datetime
    appointment_time: str  # Format: "14:30" (24-hour format)
    duration_minutes: int = 30  # Default 30 minutes
    appointment_type: str = "consultation"  # consultation, follow-up, surgery, etc.
    status: str = "scheduled"  # scheduled, confirmed, completed, cancelled, no-show
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class AppointmentCreate(BaseModel):
    patient_id: Optional[str] = None  # None for temporary patients
    patient_name: str  # Always required
    patient_phone: Optional[str] = None  # Required for temporary patients
    is_temporary_patient: Optional[bool] = False
    appointment_date: datetime
    appointment_time: str
    duration_minutes: Optional[int] = 30
    appointment_type: Optional[str] = "consultation"
    notes: Optional[str] = None

class AppointmentUpdate(BaseModel):
    appointment_date: Optional[datetime] = None
    appointment_time: Optional[str] = None
    duration_minutes: Optional[int] = None
    appointment_type: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None 