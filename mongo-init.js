// MongoDB initialization script for Lakshmi Abha Eye Care

// Switch to the application database
db = db.getSiblingDB('lakshmi_abha_clinic');

// Create collections
db.createCollection('patients');
db.createCollection('consultations');

// Create indexes for better performance
db.patients.createIndex({ "patient_id": 1 }, { unique: true });
db.patients.createIndex({ "name": 1 });
db.patients.createIndex({ "phone_number": 1 });
db.patients.createIndex({ "registration_date": -1 });

db.consultations.createIndex({ "patient_id": 1 });
db.consultations.createIndex({ "consultation_date": -1 });

print('Database initialized successfully!'); 