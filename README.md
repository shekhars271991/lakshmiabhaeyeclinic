# Lakshmi Abha Eye Care Wellness Center

A full-stack web application for an eye clinic featuring patient management, consultation tracking, and prescription management.

## 🏥 About

This application is designed for **Lakshmi Abha Eye Care Wellness Center**, highlighting **Dr. Prajjwal Kumar** with his 15 years of experience and specialization in retina care.

## 🛠️ Technology Stack

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Lucide React** - Beautiful icons
- **React Hot Toast** - Notifications

### Backend
- **FastAPI** - Modern, fast Python web framework
- **MongoDB** - Document-based NoSQL database
- **Motor** - Async MongoDB driver
- **Pydantic** - Data validation using Python type annotations
- **JWT** - Authentication tokens

### Infrastructure
- **Docker** - MongoDB containerization
- **Docker Compose** - Multi-container orchestration

## 🎨 Theme Colors

- **Primary Orange**: `#FF7F00`
- **Secondary Blue**: `#0066CC`

## ✨ Features

### Public Website
- 🏠 **Homepage** - Clinic introduction and doctor profile
- 👨‍⚕️ **Doctor Profile** - Dr. Prajjwal Kumar's experience and specialization
- 🔐 **Admin Access** - Password-protected admin panel

### Admin Panel
- 📊 **Dashboard** - Overview with statistics and quick actions
- 👥 **Patient Directory** - Complete patient management system
  - 📝 Add new patients with auto-generated IDs (P0001, P0002, etc.)
  - 🔍 Search patients by name, phone, or patient ID
  - ✏️ Edit patient information
  - 👁️ View detailed patient profiles
  - 🗑️ Delete patients (with confirmation)
  - 📄 Pagination for large datasets

### Consultation Management
- 📋 **Consultation Records** - Track patient visits
- 💊 **Prescription Management** - Upload and manage prescription files
- 📁 **File Attachments** - Support for images, PDFs, and documents
- 📝 **Notes System** - Add consultation and prescription notes

## 🚀 Quick Start

### Prerequisites

- **Node.js** (v18 or higher)
- **Python** (v3.8 or higher)
- **Docker & Docker Compose**

### Installation & Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd lakshmiabhaclinic
   ```

2. **Run the application**
   ```bash
   ./run.sh
   ```

   The script will automatically:
   - Check prerequisites
   - Install frontend and backend dependencies
   - Start MongoDB via Docker
   - Launch the backend API
   - Launch the frontend application

3. **Access the application**
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/docs

### Admin Access
- **Password**: `admin123`
- Access via the "Admin" button on the homepage

## 📁 Project Structure

```
lakshmiabhaclinic/
├── backend/                 # FastAPI backend
│   ├── main.py             # Main application file
│   ├── models.py           # Pydantic models
│   ├── database.py         # MongoDB connection
│   ├── auth.py             # Authentication utilities
│   ├── config.py           # Configuration settings
│   ├── requirements.txt    # Python dependencies
│   └── uploads/            # Prescription file storage
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/            # App Router pages
│   │   ├── components/     # Reusable components
│   │   └── lib/            # Utilities and API client
│   ├── package.json        # Node.js dependencies
│   └── tailwind.config.ts  # Tailwind configuration
├── docker-compose.yml      # MongoDB Docker setup
├── mongo-init.js          # MongoDB initialization
├── run.sh                 # Main run script
└── README.md              # This file
```

## 🔧 Manual Setup (Alternative)

If you prefer to run components individually:

### 1. MongoDB Setup
```bash
docker-compose up -d mongodb
```

### 2. Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
echo "MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=lakshmi_abha_clinic
SECRET_KEY=your-secret-key-change-in-production
ADMIN_PASSWORD=admin123
CORS_ORIGINS=http://localhost:3000" > .env

# Run the backend
python main.py
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 📝 API Endpoints

### Authentication
- `POST /api/auth/login` - Admin login

### Patients
- `GET /api/patients` - List patients (with pagination and search)
- `POST /api/patients` - Create new patient
- `GET /api/patients/{patient_id}` - Get patient details
- `PUT /api/patients/{patient_id}` - Update patient
- `DELETE /api/patients/{patient_id}` - Delete patient

### Consultations
- `GET /api/patients/{patient_id}/consultations` - List patient consultations
- `POST /api/patients/{patient_id}/consultations` - Create consultation
- `POST /api/consultations/{consultation_id}/prescriptions` - Add prescription file

### Public
- `GET /api/clinic-info` - Get clinic information

## 🔒 Security Features

- JWT-based authentication
- Password-protected admin access
- CORS protection
- Input validation with Pydantic
- File upload restrictions

## 📊 Sample Data

The application includes sample patients for testing:
- **John Doe** (P0001)
- **Jane Smith** (P0002)

## 🛑 Stopping the Application

Press `Ctrl+C` in the terminal where `run.sh` is running. The script will automatically:
- Stop the backend and frontend servers
- Keep MongoDB running (can be stopped with `docker-compose down`)

## 🔄 Environment Variables

### Backend (.env)
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=lakshmi_abha_clinic
SECRET_KEY=your-secret-key-change-in-production
ADMIN_PASSWORD=admin123
CORS_ORIGINS=http://localhost:3000
```

### Frontend
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📱 Responsive Design

The application is fully responsive and works on:
- 💻 Desktop
- 📱 Mobile devices
- 📱 Tablets

## 🧪 Development

### Backend Development
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development
```bash
cd frontend
npm run dev
```

## 📋 TODO / Future Enhancements

- [ ] Email notifications for appointments
- [ ] Patient appointment scheduling
- [ ] Reports and analytics
- [ ] Backup and restore functionality
- [ ] Multi-language support
- [ ] Integration with external systems

## 👨‍⚕️ About Dr. Prajjwal Kumar

Dr. Prajjwal Kumar is a leading eye care specialist with 15 years of experience in retina care and comprehensive eye treatments. He specializes in advanced retinal procedures and has helped thousands of patients maintain and improve their vision.

## 🤝 Support

For technical support or questions about the application, please refer to the API documentation at `http://localhost:8000/docs` when the application is running.

---

**© 2024 Lakshmi Abha Eye Care Wellness Center. All rights reserved.** 