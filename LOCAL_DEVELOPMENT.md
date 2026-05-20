# Local Development Setup

Run the Medical College Inventory Management System locally on your machine.

---

## Architecture

```
┌─────────────────────────────────────┐
│   Frontend (React + Vite)           │
│   http://localhost:5173             │
└──────────────┬──────────────────────┘
               │
               │ HTTP REST API
               │ (axios with Bearer token)
               ↓
┌─────────────────────────────────────┐
│   Backend (Django + DRF)            │
│   http://localhost:5001/api         │
└──────────────┬──────────────────────┘
               │
               ├─→ SQLite Database
               │   db.sqlite3
               │
               └─→ Firebase Auth
                   (ID token verification)
```

---

## Prerequisites

### System Requirements
- **Python 3.8+** (for Django backend)
- **Node.js 16+** (for React frontend)
- **npm/yarn** (package manager)

### Firebase Project
- Project ID: `inv1-b3246`
- Credentials already in `.env` files

---

## Step 1: Setup Backend (Django)

### 1. Navigate to backend
```bash
cd backend
```

### 2. Create virtual environment
```bash
python -m venv venv
```

### 3. Activate virtual environment
**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Setup environment variables
Create `.env` file (template: `.env.example`):
```bash
# Django Configuration
DEBUG=True
DJANGO_SECRET_KEY=your-secret-key-here
PORT=5001

# Firebase Configuration
FIREBASE_PROJECT_ID=inv1-b3246
FIREBASE_SERVICE_ACCOUNT_JSON={"type":"service_account",...}

# CORS Configuration
CORS_ORIGINS=http://localhost:5173

# Application Settings
LOW_STOCK_DEFAULT_THRESHOLD=10
```

### 6. Run backend
```bash
python run.py
```

**Expected output:**
```
Starting Medical College Inventory API
Debug: True
Listening on 0.0.0.0:5001
Starting development server at http://127.0.0.1:5001/
```

---

## Step 2: Setup Frontend (React)

### 1. Open new terminal, navigate to frontend
```bash
cd frontend
```

### 2. Install dependencies
```bash
npm install
```

### 3. Setup environment variables
Create `.env` file (template: `.env.example`):
```bash
# Backend API Configuration
VITE_API_BASE_URL=http://localhost:5001/api

# Firebase Configuration
VITE_FIREBASE_API_KEY=AIzaSyBCY0hawV5s7N7kUG6RkVYO1Tns5RR4lzc
VITE_FIREBASE_AUTH_DOMAIN=inv1-b3246.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=inv1-b3246
VITE_FIREBASE_STORAGE_BUCKET=inv1-b3246.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=324812490223
VITE_FIREBASE_APP_ID=1:324812490223:web:6f2a01d75d1f13f724a21a
```

### 4. Run frontend
```bash
npm run dev
```

**Expected output:**
```
VITE v5.4.2 ready in 123 ms

➜ Local:   http://localhost:5173/
```

---

## Step 3: Access the Application

### Frontend
Open browser and go to:
```
http://localhost:5173
```

### Backend API
```
http://localhost:5001/api
```

### Health Check
```bash
curl http://localhost:5001/health
```

---

## Development Workflow

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate (Windows)
python run.py
# Runs on http://localhost:5001
```

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
# Runs on http://localhost:5173
```

Both servers support hot-reload:
- **Backend**: Restart on Python file changes
- **Frontend**: Auto-refresh on React file changes

---

## Testing the Application

### 1. Test Backend Health
```bash
curl http://localhost:5001/health
```

### 2. Test Frontend Access
```
http://localhost:5173
```

### 3. Test API Call
```bash
# Get current user (requires Firebase ID token)
curl -H "Authorization: Bearer YOUR_ID_TOKEN" \
  http://localhost:5001/api/auth/me
```

---

## Database

### SQLite
- Location: `backend/db.sqlite3`
- Auto-created on first run
- No server needed

### Database Commands
```bash
cd backend
python manage.py shell           # Django shell
python manage.py migrate         # Apply migrations
python manage.py createsuperuser # Create admin user
```

---

## Troubleshooting

### Issue: Backend won't start
**Error:** `Port 5001 already in use`
```bash
# Find process using port 5001
lsof -i :5001  # macOS/Linux
netstat -ano | findstr :5001  # Windows

# Kill process or change PORT in .env
```

### Issue: Frontend won't start
**Error:** `npm: command not found`
```bash
# Install Node.js from https://nodejs.org/
node --version  # Verify installation
npm install     # Try again
```

### Issue: Firebase auth failing
**Error:** `Invalid ID token`
```
1. Check Firebase credentials in .env files
2. Verify FIREBASE_PROJECT_ID matches
3. Get new credentials from Firebase Console
```

### Issue: API calls failing with CORS error
**Error:** `Access to XMLHttpRequest blocked by CORS`
```
1. Ensure backend is running on port 5001
2. Check CORS_ORIGINS in backend/.env includes http://localhost:5173
3. Restart backend after changing .env
```

### Issue: Database locked
**Error:** `database is locked`
```bash
cd backend
rm db.sqlite3  # Delete database
python manage.py migrate --run-syncdb  # Recreate
```

---

## File Structure

```
project-root/
├── frontend/                # React + Vite
│   ├── .env                 # Local env vars (localhost)
│   ├── .env.example         # Template
│   ├── package.json         # Dependencies
│   ├── vite.config.js       # Build config
│   ├── src/                 # React source code
│   └── public/              # Static files
│
└── backend/                 # Django REST API
    ├── .env                 # Local env vars
    ├── .env.example         # Template
    ├── manage.py            # Django CLI
    ├── run.py               # Dev server
    ├── requirements.txt     # Python dependencies
    ├── db.sqlite3           # Database (auto-created)
    ├── config/              # Django settings
    └── apps/                # Feature apps
```

---

## Environment Variables

### Backend (.env)
```bash
DEBUG=True                          # Development mode
DJANGO_SECRET_KEY=secret-key        # Change in production
PORT=5001                           # Backend port
FIREBASE_PROJECT_ID=inv1-b3246      # Firebase project
FIREBASE_SERVICE_ACCOUNT_JSON={}    # Firebase service account
CORS_ORIGINS=http://localhost:5173  # Frontend URL
LOW_STOCK_DEFAULT_THRESHOLD=10      # App setting
```

### Frontend (.env)
```bash
VITE_API_BASE_URL=http://localhost:5001/api
VITE_FIREBASE_API_KEY=...
VITE_FIREBASE_AUTH_DOMAIN=inv1-b3246.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=inv1-b3246
VITE_FIREBASE_STORAGE_BUCKET=inv1-b3246.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=...
VITE_FIREBASE_APP_ID=...
```

---

## Useful Commands

### Backend
```bash
# Start development server
python run.py

# Django management
python manage.py migrate
python manage.py shell
python manage.py createsuperuser

# Run tests
pytest

# Format code
black .
```

### Frontend
```bash
# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Install dependencies
npm install

# Update dependencies
npm update
```

---

## Production Deployment (Future)

When ready to deploy:

**Backend:**
- Deploy to Render.com or similar
- Update `CORS_ORIGINS` with production frontend URL
- Use production-grade database (PostgreSQL)
- Set `DEBUG=False`

**Frontend:**
- Deploy to Firebase Hosting, Vercel, or similar
- Update `VITE_API_BASE_URL` with production backend URL
- Run `npm run build` and deploy `dist/` folder

---

## Quick Start (One-liner)

**Terminal 1:**
```bash
cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt && python run.py
```

**Terminal 2:**
```bash
cd frontend && npm install && npm run dev
```

Then open: `http://localhost:5173`

---

## Summary

✅ Backend running: `http://localhost:5001`  
✅ Frontend running: `http://localhost:5173`  
✅ Database: SQLite (`backend/db.sqlite3`)  
✅ Auth: Firebase (local testing)

**Development is ready!** 🚀
