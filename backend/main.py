from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.encoders import jsonable_encoder
from typing import List, Optional
import aiofiles
import os
import logging
import traceback
from datetime import datetime
from bson import ObjectId
import uuid
import json

from database import connect_to_mongo, close_mongo_connection, get_database
from models import Patient, PatientCreate, PatientUpdate, Consultation, ConsultationCreate, AdminLogin, Prescription, Appointment, AppointmentCreate, AppointmentUpdate, InventoryItem, InventoryItemCreate, InventoryItemUpdate
from auth import authenticate_admin, create_access_token, verify_token
from config import settings
from logging_config import setup_logging

# Custom JSON encoder for ObjectId
class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        if isinstance(o, datetime):
            return o.isoformat()
        return super().default(o)

app = FastAPI(title="Lakshmi Abha Eye Care API", description="API for eye clinic management")

# Setup logging
logger = setup_logging()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Mount uploads directory
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

security = HTTPBearer()

async def create_sample_data():
    """Create sample patients and inventory if database is empty"""
    db = get_database()
    
    # Check if we already have patients and inventory
    patient_count = await db.patients.count_documents({})
    inventory_count = await db.inventory.count_documents({})
    
    try:
        # Create patients if none exist
        if patient_count == 0:
            print("Creating sample patients...")
            sample_patients = [
                {
                    "patient_id": "P0001",
                    "name": "John Doe",
                    "phone_number": "+1-555-0101",
                    "address": "123 Main Street, Downtown, City 12345",
                    "registration_date": datetime(2024, 1, 15),
                    "created_at": datetime.utcnow()
                },
                {
                    "patient_id": "P0002",
                    "name": "Jane Smith",
                    "phone_number": "+1-555-0102",
                    "address": "456 Oak Avenue, Uptown, City 12345",
                    "registration_date": datetime(2024, 2, 10),
                    "created_at": datetime.utcnow()
                },
                {
                    "patient_id": "P0003",
                    "name": "Robert Johnson",
                    "phone_number": "+1-555-0103",
                    "address": "789 Pine Road, Midtown, City 12345",
                    "registration_date": datetime(2024, 3, 5),
                    "created_at": datetime.utcnow()
                },
                {
                    "patient_id": "P0004",
                    "name": "Emily Davis",
                    "phone_number": "+1-555-0104",
                    "address": "321 Elm Street, Eastside, City 12345",
                    "registration_date": datetime(2024, 3, 12),
                    "created_at": datetime.utcnow()
                }
            ]
            
            result = await db.patients.insert_many(sample_patients)
            print(f"✅ Created {len(result.inserted_ids)} sample patients")
            
            # Create a sample consultation for the first patient
            sample_consultation = {
                "patient_id": "P0001",
                "consultation_date": datetime(2024, 3, 15),
                "notes": "Routine eye examination. Visual acuity test performed. Slight myopia detected. Recommended regular follow-ups.",
                "prescriptions": [
                    {
                        "filename": "prescription_p0001_20240315.pdf",
                        "original_filename": "Eye_Prescription_John_Doe.pdf",
                        "notes": "Corrective lenses prescription for myopia",
                        "uploaded_at": datetime.utcnow()
                    }
                ],
                "created_at": datetime.utcnow()
            }
            
            await db.consultations.insert_one(sample_consultation)
            print("✅ Created sample consultation")

            # Create sample appointments
            sample_appointments = [
                {
                    "appointment_id": "APT0001",
                    "patient_id": "P0001",
                    "patient_name": "John Doe",
                    "appointment_date": datetime(2024, 3, 20, 10, 0),
                    "appointment_time": "10:00 AM",
                    "duration_minutes": 45,
                    "appointment_type": "Follow-up",
                    "status": "scheduled",
                    "notes": "Follow-up for myopia prescription",
                    "is_temporary_patient": False,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "appointment_id": "APT0002",
                    "patient_id": "P0002",
                    "patient_name": "Jane Smith",
                    "appointment_date": datetime(2024, 3, 22, 14, 30),
                    "appointment_time": "2:30 PM",
                    "duration_minutes": 30,
                    "appointment_type": "Consultation",
                    "status": "scheduled",
                    "notes": "Annual eye checkup",
                    "is_temporary_patient": False,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "appointment_id": "APT0003",
                    "patient_name": "Alex Wilson",
                    "patient_phone": "+1-555-0201",
                    "appointment_date": datetime(2024, 3, 25, 11, 0),
                    "appointment_time": "11:00 AM",
                    "duration_minutes": 30,
                    "appointment_type": "Consultation",
                    "status": "scheduled",
                    "notes": "New patient consultation",
                    "is_temporary_patient": True,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "appointment_id": "APT0004",
                    "patient_name": "Sarah Brown",
                    "patient_phone": "+1-555-0202",
                    "appointment_date": datetime(2024, 3, 27, 16, 0),
                    "appointment_time": "4:00 PM",
                    "duration_minutes": 45,
                    "appointment_type": "Emergency",
                    "status": "scheduled",
                    "notes": "Eye irritation complaint",
                    "is_temporary_patient": True,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "appointment_id": "APT0005",
                    "patient_id": "P0003",
                    "patient_name": "Robert Johnson",
                    "appointment_date": datetime(2024, 3, 28, 9, 30),
                    "appointment_time": "9:30 AM",
                    "duration_minutes": 60,
                    "appointment_type": "Surgery Consultation",
                    "status": "scheduled",
                    "notes": "Cataract surgery consultation",
                    "is_temporary_patient": False,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            ]
            
            await db.appointments.insert_many(sample_appointments)
            print("✅ Created sample appointments")
        else:
            print(f"Database already has {patient_count} patients. Skipping patient creation.")
        
        # Create inventory if none exist  
        if inventory_count == 0:
            print("Creating sample inventory...")
            sample_inventory = [
                {
                    "item_id": "INV0001",
                    "name": "Tropicamide Eye Drops",
                    "category": "medicine",
                    "brand": "Alcon",
                    "description": "Mydriatic eye drops for pupil dilation",
                    "quantity": 25,
                    "unit": "bottles",
                    "price": 120.0,
                    "cost_price": 85.0,
                    "supplier": "Medical Supplies Co.",
                    "batch_number": "TRP2024001",
                    "expiry_date": datetime(2025, 6, 15),
                    "minimum_stock": 10,
                    "location": "Medicine Cabinet A",
                    "status": "active",
                    "notes": "Keep refrigerated",
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "item_id": "INV0002",
                    "name": "Ray-Ban Aviator Frames",
                    "category": "frame",
                    "brand": "Ray-Ban",
                    "description": "Classic aviator style metal frames",
                    "quantity": 15,
                    "unit": "pieces",
                    "price": 8500.0,
                    "cost_price": 6000.0,
                    "supplier": "Luxottica India",
                    "batch_number": "RB3025-2024",
                    "expiry_date": None,
                    "minimum_stock": 5,
                    "location": "Frame Display Rack 1",
                    "status": "active",
                    "notes": "Popular model, reorder frequently",
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "item_id": "INV0003",
                    "name": "Anti-reflective Coating Lens",
                    "category": "lens",
                    "brand": "Zeiss",
                    "description": "Premium anti-reflective coating for lenses",
                    "quantity": 50,
                    "unit": "pairs",
                    "price": 2500.0,
                    "cost_price": 1800.0,
                    "supplier": "Zeiss India",
                    "batch_number": "AR2024Q1",
                    "expiry_date": None,
                    "minimum_stock": 20,
                    "location": "Lens Storage Room",
                    "status": "active",
                    "notes": "High demand coating",
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "item_id": "INV0004",
                    "name": "Ciprofloxacin Eye Drops",
                    "category": "medicine",
                    "brand": "Cipla",
                    "description": "Antibiotic eye drops for infection treatment",
                    "quantity": 8,
                    "unit": "bottles",
                    "price": 95.0,
                    "cost_price": 70.0,
                    "supplier": "Cipla Ltd",
                    "batch_number": "CIP2024B02",
                    "expiry_date": datetime(2025, 3, 20),
                    "minimum_stock": 12,
                    "location": "Medicine Cabinet B",
                    "status": "active",
                    "notes": "Low stock - reorder soon",
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "item_id": "INV0005",
                    "name": "Titanium Reading Frames",
                    "category": "frame",
                    "brand": "Titan",
                    "description": "Lightweight titanium frames for reading glasses",
                    "quantity": 30,
                    "unit": "pieces",
                    "price": 4500.0,
                    "cost_price": 3200.0,
                    "supplier": "Titan Eyeplus",
                    "batch_number": "TIT2024R01",
                    "expiry_date": None,
                    "minimum_stock": 10,
                    "location": "Frame Display Rack 2",
                    "status": "active",
                    "notes": "Bestseller model",
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "item_id": "INV0006",
                    "name": "Digital Eye Strain Relief Drops",
                    "category": "medicine",
                    "brand": "Refresh",
                    "description": "Lubricating drops for digital eye strain",
                    "quantity": 45,
                    "unit": "bottles",
                    "price": 180.0,
                    "cost_price": 125.0,
                    "supplier": "Allergan India",
                    "batch_number": "REF2024D01",
                    "expiry_date": datetime(2025, 8, 10),
                    "minimum_stock": 20,
                    "location": "Medicine Cabinet A",
                    "status": "active",
                    "notes": "High demand due to increased screen time",
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "item_id": "INV0007",
                    "name": "Auto Refractor Machine",
                    "category": "equipment",
                    "brand": "Topcon",
                    "description": "Automated refraction measurement device",
                    "quantity": 1,
                    "unit": "pieces",
                    "price": 850000.0,
                    "cost_price": 750000.0,
                    "supplier": "Topcon Medical Systems",
                    "batch_number": "TOP2024AR001",
                    "expiry_date": None,
                    "minimum_stock": 1,
                    "location": "Equipment Room",
                    "status": "active",
                    "notes": "Annual maintenance due in December",
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            ]
            
            await db.inventory.insert_many(sample_inventory)
            print("✅ Created sample inventory items")
        else:
            print(f"Database already has {inventory_count} inventory items. Skipping inventory creation.")
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")

@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()
    await create_sample_data()

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()

async def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = verify_token(token)
    if not payload or payload.get("type") != "admin":
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    return payload

# Auth routes
@app.post("/api/auth/login")
async def login(admin_login: AdminLogin):
    if not authenticate_admin(admin_login.password):
        raise HTTPException(status_code=401, detail="Invalid password")
    
    access_token = create_access_token(data={"type": "admin"})
    return {"access_token": access_token, "token_type": "bearer"}

# Patient routes
@app.get("/api/patients")
async def get_patients(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    _: dict = Depends(get_current_admin)
):
    db = get_database()
    skip = (page - 1) * limit
    
    # Build search filter
    filter_query = {}
    if search:
        filter_query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"phone_number": {"$regex": search, "$options": "i"}},
            {"patient_id": {"$regex": search, "$options": "i"}}
        ]
    
    # Get total count
    total = await db.patients.count_documents(filter_query)
    
    # Get patients
    cursor = db.patients.find(filter_query).sort("registration_date", -1).skip(skip).limit(limit)
    patients = await cursor.to_list(length=limit)
    
    # Convert ObjectIds to strings
    for patient in patients:
        if "_id" in patient:
            patient["_id"] = str(patient["_id"])
    
    return {
        "patients": patients,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit
    }

@app.get("/api/patients/{patient_id}")
async def get_patient(patient_id: str, _: dict = Depends(get_current_admin)):
    db = get_database()
    patient = await db.patients.find_one({"patient_id": patient_id})
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Convert ObjectId to string
    if "_id" in patient:
        patient["_id"] = str(patient["_id"])
    
    return patient

@app.post("/api/patients")
async def create_patient(patient_data: PatientCreate, _: dict = Depends(get_current_admin)):
    db = get_database()
    
    # Generate next patient ID
    last_patient = await db.patients.find_one(sort=[("patient_id", -1)])
    if last_patient:
        last_id = int(last_patient["patient_id"][1:])  # Remove 'P' prefix
        next_id = f"P{last_id + 1:04d}"
    else:
        next_id = "P0001"
    
    patient = Patient(
        patient_id=next_id,
        name=patient_data.name,
        phone_number=patient_data.phone_number,
        address=patient_data.address,
        registration_date=datetime.utcnow()
    )
    
    patient_dict = patient.model_dump(by_alias=True, exclude={"id"})
    result = await db.patients.insert_one(patient_dict)
    
    # Return the created patient with string ID
    created_patient = await db.patients.find_one({"_id": result.inserted_id})
    if "_id" in created_patient:
        created_patient["_id"] = str(created_patient["_id"])
    
    return created_patient

@app.put("/api/patients/{patient_id}")
async def update_patient(
    patient_id: str, 
    patient_data: PatientUpdate, 
    _: dict = Depends(get_current_admin)
):
    db = get_database()
    
    update_data = {k: v for k, v in patient_data.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.patients.update_one(
        {"patient_id": patient_id}, 
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    updated_patient = await db.patients.find_one({"patient_id": patient_id})
    return updated_patient

@app.delete("/api/patients/{patient_id}")
async def delete_patient(patient_id: str, _: dict = Depends(get_current_admin)):
    db = get_database()
    
    # Also delete consultations for this patient
    await db.consultations.delete_many({"patient_id": patient_id})
    
    result = await db.patients.delete_one({"patient_id": patient_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    return {"message": "Patient deleted successfully"}

# Consultation routes
@app.get("/api/patients/{patient_id}/consultations")
async def get_consultations(patient_id: str, _: dict = Depends(get_current_admin)):
    try:
        logger.info(f"Fetching consultations for patient: {patient_id}")
        db = get_database()
        
        # Verify patient exists
        patient = await db.patients.find_one({"patient_id": patient_id})
        if not patient:
            logger.error(f"Patient {patient_id} not found")
            raise HTTPException(status_code=404, detail="Patient not found")
        
        cursor = db.consultations.find({"patient_id": patient_id}).sort("consultation_date", -1)
        consultations = await cursor.to_list(length=None)
        
        # Convert ObjectIds to strings
        for consultation in consultations:
            if "_id" in consultation:
                consultation["_id"] = str(consultation["_id"])
            # Also convert ObjectIds in prescriptions if they exist
            if "prescriptions" in consultation:
                for prescription in consultation["prescriptions"]:
                    if "_id" in prescription:
                        prescription["_id"] = str(prescription["_id"])
        
        logger.info(f"Returning {len(consultations)} consultations for patient {patient_id}")
        return consultations
        
    except Exception as e:
        logger.error(f"Error fetching consultations: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch consultations: {str(e)}")

@app.post("/api/patients/{patient_id}/consultations")
async def create_consultation(
    patient_id: str,
    consultation_data: ConsultationCreate,
    _: dict = Depends(get_current_admin)
):
    try:
        logger.info(f"Creating consultation for patient: {patient_id}")
        logger.info(f"Consultation data: {consultation_data}")
        
        db = get_database()
        
        # Verify patient exists
        logger.info(f"Checking if patient {patient_id} exists")
        patient = await db.patients.find_one({"patient_id": patient_id})
        if not patient:
            logger.error(f"Patient {patient_id} not found")
            raise HTTPException(status_code=404, detail="Patient not found")
        
        logger.info(f"Patient found: {patient.get('name', 'Unknown')}")
        
        # Create consultation
        consultation = Consultation(
            patient_id=patient_id,
            consultation_date=datetime.utcnow(),
            notes=consultation_data.notes
        )
        
        logger.info(f"Created consultation object: {consultation}")
        
        # Convert to dict for insertion
        consultation_dict = consultation.model_dump(by_alias=True, exclude={"id"})
        logger.info(f"Consultation dict for insertion: {consultation_dict}")
        
        # Insert into database
        result = await db.consultations.insert_one(consultation_dict)
        logger.info(f"Inserted consultation with ID: {result.inserted_id}")
        
        # Fetch the created consultation with ObjectId converted to string
        created_consultation = await db.consultations.find_one({"_id": result.inserted_id})
        logger.info(f"Fetched created consultation: {created_consultation}")
        
        if "_id" in created_consultation:
            created_consultation["_id"] = str(created_consultation["_id"])
        
        logger.info(f"Returning consultation: {created_consultation}")
        return created_consultation
        
    except Exception as e:
        logger.error(f"Error creating consultation: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to create consultation: {str(e)}")

@app.post("/api/consultations/{consultation_id}/prescriptions")
async def add_prescription(
    consultation_id: str,
    file: UploadFile = File(...),
    notes: Optional[str] = Form(None),
    _: dict = Depends(get_current_admin)
):
    db = get_database()
    
    # Verify consultation exists
    consultation = await db.consultations.find_one({"_id": ObjectId(consultation_id)})
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = f"uploads/{unique_filename}"
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    # Create prescription
    prescription = Prescription(
        filename=unique_filename,
        original_filename=file.filename,
        notes=notes
    )
    
    # Add prescription to consultation
    await db.consultations.update_one(
        {"_id": ObjectId(consultation_id)},
        {"$push": {"prescriptions": prescription.model_dump(by_alias=True, exclude={"id"})}}
    )
    
    return prescription

@app.get("/api/consultations/{consultation_id}")
async def get_consultation(consultation_id: str, _: dict = Depends(get_current_admin)):
    try:
        logger.info(f"Fetching consultation: {consultation_id}")
        db = get_database()
        
        consultation = await db.consultations.find_one({"_id": ObjectId(consultation_id)})
        if not consultation:
            logger.error(f"Consultation {consultation_id} not found")
            raise HTTPException(status_code=404, detail="Consultation not found")
        
        # Convert ObjectIds to strings
        if "_id" in consultation:
            consultation["_id"] = str(consultation["_id"])
        if "prescriptions" in consultation:
            for prescription in consultation["prescriptions"]:
                if "_id" in prescription:
                    prescription["_id"] = str(prescription["_id"])
        
        logger.info(f"Returning consultation: {consultation_id}")
        return consultation
        
    except Exception as e:
        logger.error(f"Error fetching consultation: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch consultation: {str(e)}")

# Appointment endpoints
@app.get("/api/appointments")
async def get_appointments(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    _: dict = Depends(get_current_admin)
):
    try:
        logger.info(f"Fetching appointments: page={page}, limit={limit}, status={status}")
        db = get_database()
        
        skip = (page - 1) * limit
        filter_query = {}
        
        if status:
            filter_query["status"] = status
            
        if date_from:
            filter_query["appointment_date"] = {"$gte": datetime.fromisoformat(date_from)}
            
        if date_to:
            if "appointment_date" not in filter_query:
                filter_query["appointment_date"] = {}
            filter_query["appointment_date"]["$lte"] = datetime.fromisoformat(date_to)
        
        cursor = db.appointments.find(filter_query).sort("appointment_date", 1).skip(skip).limit(limit)
        appointments = await cursor.to_list(length=None)
        
        # Convert ObjectIds to strings
        for appointment in appointments:
            if "_id" in appointment:
                appointment["_id"] = str(appointment["_id"])
        
        total = await db.appointments.count_documents(filter_query)
        
        logger.info(f"Returning {len(appointments)} appointments")
        return {
            "appointments": appointments,
            "total": total,
            "page": page,
            "pages": (total + limit - 1) // limit
        }
        
    except Exception as e:
        logger.error(f"Error fetching appointments: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch appointments: {str(e)}")

@app.post("/api/appointments")
async def create_appointment(appointment_data: AppointmentCreate, _: dict = Depends(get_current_admin)):
    try:
        logger.info(f"Creating appointment: {appointment_data}")
        db = get_database()
        
        # Handle both registered and temporary patients
        patient_name = appointment_data.patient_name
        patient_id = appointment_data.patient_id
        is_temporary = appointment_data.is_temporary_patient or False
        
        if not is_temporary and patient_id:
            # Verify registered patient exists
            patient = await db.patients.find_one({"patient_id": patient_id})
            if not patient:
                raise HTTPException(status_code=404, detail="Patient not found")
            patient_name = patient["name"]
        elif is_temporary:
            # For temporary patients, require phone number
            if not appointment_data.patient_phone:
                raise HTTPException(status_code=400, detail="Phone number required for temporary patients")
            patient_id = None  # No patient ID for temporary patients
        else:
            raise HTTPException(status_code=400, detail="Either patient_id or temporary patient details required")
        
        # Generate appointment ID
        appointment_count = await db.appointments.count_documents({})
        appointment_id = f"A{appointment_count + 1:04d}"
        
        # Create appointment
        appointment = Appointment(
            appointment_id=appointment_id,
            patient_id=patient_id,
            patient_name=patient_name,
            patient_phone=appointment_data.patient_phone if is_temporary else None,
            is_temporary_patient=is_temporary,
            appointment_date=appointment_data.appointment_date,
            appointment_time=appointment_data.appointment_time,
            duration_minutes=appointment_data.duration_minutes or 30,
            appointment_type=appointment_data.appointment_type or "consultation",
            status="scheduled",
            notes=appointment_data.notes
        )
        
        # Convert to dict for insertion
        appointment_dict = appointment.model_dump(by_alias=True, exclude={"id"})
        
        # Insert into database
        result = await db.appointments.insert_one(appointment_dict)
        
        # Fetch the created appointment
        created_appointment = await db.appointments.find_one({"_id": result.inserted_id})
        if "_id" in created_appointment:
            created_appointment["_id"] = str(created_appointment["_id"])
        
        logger.info(f"Created appointment: {appointment_id}")
        return created_appointment
        
    except Exception as e:
        logger.error(f"Error creating appointment: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to create appointment: {str(e)}")

@app.get("/api/appointments/{appointment_id}")
async def get_appointment(appointment_id: str, _: dict = Depends(get_current_admin)):
    try:
        db = get_database()
        appointment = await db.appointments.find_one({"appointment_id": appointment_id})
        
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        if "_id" in appointment:
            appointment["_id"] = str(appointment["_id"])
        
        return appointment
        
    except Exception as e:
        logger.error(f"Error fetching appointment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch appointment: {str(e)}")

@app.put("/api/appointments/{appointment_id}")
async def update_appointment(
    appointment_id: str,
    appointment_data: AppointmentUpdate,
    _: dict = Depends(get_current_admin)
):
    try:
        logger.info(f"Updating appointment: {appointment_id}")
        db = get_database()
        
        # Check if appointment exists
        existing_appointment = await db.appointments.find_one({"appointment_id": appointment_id})
        if not existing_appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        # Update appointment
        update_data = appointment_data.model_dump(exclude_unset=True)
        if update_data:
            update_data["updated_at"] = datetime.utcnow()
            await db.appointments.update_one(
                {"appointment_id": appointment_id},
                {"$set": update_data}
            )
        
        # Fetch updated appointment
        updated_appointment = await db.appointments.find_one({"appointment_id": appointment_id})
        if "_id" in updated_appointment:
            updated_appointment["_id"] = str(updated_appointment["_id"])
        
        logger.info(f"Updated appointment: {appointment_id}")
        return updated_appointment
        
    except Exception as e:
        logger.error(f"Error updating appointment: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to update appointment: {str(e)}")

@app.delete("/api/appointments/{appointment_id}")
async def delete_appointment(appointment_id: str, _: dict = Depends(get_current_admin)):
    try:
        logger.info(f"Deleting appointment: {appointment_id}")
        db = get_database()
        
        result = await db.appointments.delete_one({"appointment_id": appointment_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        logger.info(f"Deleted appointment: {appointment_id}")
        return {"message": "Appointment deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting appointment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete appointment: {str(e)}")

@app.get("/api/patients/{patient_id}/appointments")
async def get_patient_appointments(patient_id: str, _: dict = Depends(get_current_admin)):
    try:
        logger.info(f"Fetching appointments for patient: {patient_id}")
        db = get_database()
        
        # Verify patient exists
        patient = await db.patients.find_one({"patient_id": patient_id})
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        cursor = db.appointments.find({"patient_id": patient_id}).sort("appointment_date", -1)
        appointments = await cursor.to_list(length=None)
        
        # Convert ObjectIds to strings
        for appointment in appointments:
            if "_id" in appointment:
                appointment["_id"] = str(appointment["_id"])
        
        logger.info(f"Returning {len(appointments)} appointments for patient {patient_id}")
        return appointments
        
    except Exception as e:
        logger.error(f"Error fetching patient appointments: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch patient appointments: {str(e)}")

@app.post("/api/appointments/{appointment_id}/create-patient")
async def create_patient_from_appointment(
    appointment_id: str,
    patient_data: PatientCreate,
    _: dict = Depends(get_current_admin)
):
    try:
        logger.info(f"Creating patient profile from appointment: {appointment_id}")
        db = get_database()
        
        # Find the appointment
        appointment = await db.appointments.find_one({"appointment_id": appointment_id})
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        if not appointment.get("is_temporary_patient", False):
            raise HTTPException(status_code=400, detail="Appointment is not for a temporary patient")
        
        # Generate patient ID
        patient_count = await db.patients.count_documents({})
        patient_id = f"P{patient_count + 1:04d}"
        
        # Create patient
        patient = Patient(
            patient_id=patient_id,
            name=patient_data.name or appointment["patient_name"],
            phone_number=patient_data.phone_number or appointment.get("patient_phone", ""),
            address=patient_data.address,
            registration_date=datetime.utcnow()
        )
        
        # Insert patient
        patient_dict = patient.model_dump(by_alias=True, exclude={"id"})
        result = await db.patients.insert_one(patient_dict)
        
        # Update appointment to link to new patient
        await db.appointments.update_one(
            {"appointment_id": appointment_id},
            {
                "$set": {
                    "patient_id": patient_id,
                    "is_temporary_patient": False,
                    "updated_at": datetime.utcnow()
                },
                "$unset": {
                    "patient_phone": ""
                }
            }
        )
        
        # Fetch the created patient
        created_patient = await db.patients.find_one({"_id": result.inserted_id})
        if "_id" in created_patient:
            created_patient["_id"] = str(created_patient["_id"])
        
        logger.info(f"Created patient profile: {patient_id} from appointment: {appointment_id}")
        return created_patient
        
    except Exception as e:
        logger.error(f"Error creating patient from appointment: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to create patient: {str(e)}")

# Inventory endpoints
@app.get("/api/inventory")
async def get_inventory_items(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    status: Optional[str] = None,
    low_stock: Optional[bool] = None,
    _: dict = Depends(get_current_admin)
):
    try:
        logger.info(f"Fetching inventory items: page={page}, limit={limit}, category={category}")
        db = get_database()
        
        skip = (page - 1) * limit
        filter_query = {}
        
        if category:
            filter_query["category"] = category
        
        if status:
            filter_query["status"] = status
        
        if search:
            filter_query["$or"] = [
                {"name": {"$regex": search, "$options": "i"}},
                {"brand": {"$regex": search, "$options": "i"}},
                {"item_id": {"$regex": search, "$options": "i"}},
                {"supplier": {"$regex": search, "$options": "i"}}
            ]
        
        if low_stock:
            filter_query["$expr"] = {"$lte": ["$quantity", "$minimum_stock"]}
        
        cursor = db.inventory.find(filter_query).sort("name", 1).skip(skip).limit(limit)
        items = await cursor.to_list(length=None)
        
        # Convert ObjectIds to strings
        for item in items:
            if "_id" in item:
                item["_id"] = str(item["_id"])
        
        total = await db.inventory.count_documents(filter_query)
        
        logger.info(f"Returning {len(items)} inventory items")
        return {
            "items": items,
            "total": total,
            "page": page,
            "pages": (total + limit - 1) // limit
        }
        
    except Exception as e:
        logger.error(f"Error fetching inventory items: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch inventory items: {str(e)}")

@app.post("/api/inventory")
async def create_inventory_item(item_data: InventoryItemCreate, _: dict = Depends(get_current_admin)):
    try:
        logger.info(f"Creating inventory item: {item_data}")
        db = get_database()
        
        # Generate item ID
        item_count = await db.inventory.count_documents({})
        item_id = f"INV{item_count + 1:04d}"
        
        # Create inventory item
        item = InventoryItem(
            item_id=item_id,
            name=item_data.name,
            category=item_data.category,
            brand=item_data.brand,
            description=item_data.description,
            quantity=item_data.quantity,
            unit=item_data.unit or "pieces",
            price=item_data.price or 0.0,
            cost_price=item_data.cost_price,
            supplier=item_data.supplier,
            batch_number=item_data.batch_number,
            expiry_date=item_data.expiry_date,
            minimum_stock=item_data.minimum_stock or 10,
            location=item_data.location,
            notes=item_data.notes
        )
        
        # Convert to dict for insertion
        item_dict = item.model_dump(by_alias=True, exclude={"id"})
        
        # Insert into database
        result = await db.inventory.insert_one(item_dict)
        
        # Fetch the created item
        created_item = await db.inventory.find_one({"_id": result.inserted_id})
        if "_id" in created_item:
            created_item["_id"] = str(created_item["_id"])
        
        logger.info(f"Created inventory item: {item_id}")
        return created_item
        
    except Exception as e:
        logger.error(f"Error creating inventory item: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to create inventory item: {str(e)}")

@app.get("/api/inventory/{item_id}")
async def get_inventory_item(item_id: str, _: dict = Depends(get_current_admin)):
    try:
        db = get_database()
        item = await db.inventory.find_one({"item_id": item_id})
        
        if not item:
            raise HTTPException(status_code=404, detail="Inventory item not found")
        
        if "_id" in item:
            item["_id"] = str(item["_id"])
        
        return item
        
    except Exception as e:
        logger.error(f"Error fetching inventory item: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch inventory item: {str(e)}")

@app.put("/api/inventory/{item_id}")
async def update_inventory_item(
    item_id: str,
    item_data: InventoryItemUpdate,
    _: dict = Depends(get_current_admin)
):
    try:
        logger.info(f"Updating inventory item: {item_id}")
        db = get_database()
        
        # Check if item exists
        existing_item = await db.inventory.find_one({"item_id": item_id})
        if not existing_item:
            raise HTTPException(status_code=404, detail="Inventory item not found")
        
        # Update item
        update_data = item_data.model_dump(exclude_unset=True)
        if update_data:
            update_data["updated_at"] = datetime.utcnow()
            await db.inventory.update_one(
                {"item_id": item_id},
                {"$set": update_data}
            )
        
        # Fetch updated item
        updated_item = await db.inventory.find_one({"item_id": item_id})
        if "_id" in updated_item:
            updated_item["_id"] = str(updated_item["_id"])
        
        logger.info(f"Updated inventory item: {item_id}")
        return updated_item
        
    except Exception as e:
        logger.error(f"Error updating inventory item: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to update inventory item: {str(e)}")

@app.delete("/api/inventory/{item_id}")
async def delete_inventory_item(item_id: str, _: dict = Depends(get_current_admin)):
    try:
        logger.info(f"Deleting inventory item: {item_id}")
        db = get_database()
        
        result = await db.inventory.delete_one({"item_id": item_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Inventory item not found")
        
        logger.info(f"Deleted inventory item: {item_id}")
        return {"message": "Inventory item deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting inventory item: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete inventory item: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Lakshmi Abha EMR API - Electronic Medical Records System"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 