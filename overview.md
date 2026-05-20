# 🏥 MedStock — Medical College Inventory Management System

## Project Overview

**MedStock** is a full-stack web application designed to streamline inventory management for medical colleges and hospitals. It provides real-time tracking of medical equipment, supplies, and pharmaceuticals with comprehensive audit trails, compliance tracking, and intelligent notifications.

### Key Metrics
- **Language**: Python (Backend) + JavaScript (Frontend)
- **Type**: Full-Stack Web Application
- **Status**: Active Development
- **Deployment**: Web-based (HTTP/REST API)
- **Database**: SQLite (Development) / Can scale to PostgreSQL

---

## 🏗️ Architecture Overview

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    User Browser                              │
│  (Chrome, Firefox, Safari, Edge)                             │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ HTTPS REST API
                           │ (Axios Client)
                           ↓
┌─────────────────────────────────────────────────────────────┐
│              Frontend (React + Vite)                         │
│              Running on: http://localhost:5173              │
│  ┌─────────────────────────────────────────────────────────┤
│  │ • React Router (Client-side routing)                     │
│  │ • React Context (State management)                       │
│  │ • Firebase JS SDK (Authentication)                       │
│  │ • Recharts (Data visualization)                          │
│  │ • Tailwind CSS (Styling)                                 │
│  └─────────────────────────────────────────────────────────┤
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ Bearer Token (Firebase JWT)
                           │ GET /api/inventory, POST /api/transactions
                           ↓
┌─────────────────────────────────────────────────────────────┐
│              Backend (Django + DRF)                          │
│              Running on: http://localhost:5001              │
│  ┌─────────────────────────────────────────────────────────┤
│  │ • Django REST Framework (REST API)                       │
│  │ • CORS Headers (Cross-origin requests)                   │
│  │ • Firebase Admin SDK (Token verification)                │
│  │ • Gunicorn (Production WSGI server)                      │
│  └─────────────────────────────────────────────────────────┤
└──────────────────────────┬──────────────────────────────────┘
                           │
                ┌──────────┴──────────┐
                │                     │
                ↓                     ↓
        ┌──────────────┐      ┌───────────────┐
        │  SQLite DB   │      │ Firebase Auth │
        │ db.sqlite3   │      │ (Token Verify)│
        │              │      │               │
        │ • Inventory  │      │ • User ID     │
        │ • Users      │      │ • Token Check │
        │ • Txns       │      │ • Permissions │
        │ • Audit Logs │      │               │
        └──────────────┘      └───────────────┘
```

---

## 💻 Tech Stack

### Frontend Stack
| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Framework** | React | 18.3.1 | UI component library |
| **Build Tool** | Vite | 5.4.2 | Fast dev server & bundler |
| **Routing** | React Router DOM | 6.26.1 | Client-side navigation |
| **HTTP Client** | Axios | 1.7.2 | API communication |
| **Authentication** | Firebase JS SDK | 10.12.5 | User authentication & token mgmt |
| **Charts** | Recharts | 2.12.7 | Dashboard visualization |
| **Barcode Scanning** | @zxing/browser, html5-qrcode | ^0.1.5, ^2.3.8 | QR/Barcode scanning |
| **Notifications** | React Hot Toast | 2.4.1 | User notifications UI |
| **Styling** | Tailwind CSS | 3.4.19 | Utility-first CSS |
| **CSS Processing** | PostCSS | 8.5.14 | CSS transformations |
| **Autoprefixer** | Autoprefixer | 10.5.0 | Browser compatibility |
| **Date Handling** | date-fns | 3.6.0 | Date utilities |

### Backend Stack
| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Framework** | Django | 4.2.11+ | Python web framework |
| **REST API** | Django REST Framework | 3.14.0+ | REST API toolkit |
| **Authentication** | Firebase Admin SDK | 6.5.0+ | Token verification |
| **CORS** | django-cors-headers | 4.3.0+ | Cross-origin requests |
| **PDF/Reports** | ReportLab | 4.2.2+ | PDF generation |
| **Image Processing** | Pillow | 10.2.0+ | Image utilities |
| **Environment Config** | python-dotenv | 1.0.1+ | .env file loading |
| **WSGI Server** | Gunicorn | 22.0.0+ | Production server |
| **Testing** | pytest | 8.3.2+ | Unit testing framework |
| **Database** | SQLite | (included) | Development database |
| **Runtime** | Python | 3.12+ | Programming language |

---

## 📁 Project Structure

```
medical-inventory/
├── backend/                          # Django REST API Server
│   ├── manage.py                     # Django management CLI
│   ├── run.py                        # Custom server runner
│   ├── requirements.txt              # Python dependencies
│   ├── db.sqlite3                    # Development database
│   ├── .env                          # Environment variables (local)
│   │
│   ├── config/                       # Django project settings
│   │   ├── __init__.py
│   │   ├── settings.py              # Global Django settings
│   │   ├── urls.py                  # Root URL routing
│   │   └── wsgi.py                  # WSGI application
│   │
│   ├── apps/                         # Django apps (modular features)
│   │   ├── core/                    # Core utilities & middleware
│   │   │   ├── auth.py              # Firebase auth verification
│   │   │   ├── permissions.py       # Custom permission classes
│   │   │   ├── exceptions.py        # Custom exceptions
│   │   │   ├── firebase_admin_client.py  # Firebase setup
│   │   │   └── management/          # Django management commands
│   │   │
│   │   ├── auth_app/                # User authentication
│   │   │   ├── models.py            # User model
│   │   │   ├── serializers.py       # User serializers
│   │   │   ├── views.py             # Auth endpoints
│   │   │   └── urls.py              # Auth routes
│   │   │
│   │   ├── inventory/               # Inventory items management
│   │   │   ├── models.py            # InventoryItem model
│   │   │   ├── serializers.py       # Item serializers
│   │   │   ├── views.py             # Item CRUD endpoints
│   │   │   └── urls.py              # Inventory routes
│   │   │
│   │   ├── transactions/            # Issue/Return/Request tracking
│   │   │   ├── models.py            # Transaction model
│   │   │   ├── serializers.py       # Transaction serializers
│   │   │   ├── views.py             # Transaction endpoints
│   │   │   └── urls.py              # Transaction routes
│   │   │
│   │   ├── dashboard/               # Dashboard statistics
│   │   │   ├── models.py
│   │   │   ├── views.py             # Stats aggregation
│   │   │   └── urls.py
│   │   │
│   │   ├── suppliers/               # Supplier management
│   │   │   ├── models.py            # Supplier model
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   │
│   │   ├── departments/             # Department allocation
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   │
│   │   ├── notifications/           # Real-time alerts
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   │
│   │   ├── expiry/                  # Expiry & wastage tracking
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   │
│   │   ├── audit/                   # Audit logging
│   │   │   ├── models.py            # AuditLog model
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   │
│   │   ├── compliance/              # ISO/FDA/WHO standards
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   │
│   │   └── migrations/              # Database migrations (auto-generated)
│   │
│   └── tests/                        # Test suite
│       └── test_health.py
│
├── frontend/                         # React + Vite Frontend
│   ├── package.json                 # NPM dependencies & scripts
│   ├── vite.config.js              # Vite build configuration
│   ├── tailwind.config.js          # Tailwind CSS config
│   ├── postcss.config.js           # PostCSS config
│   ├── index.html                  # HTML entry point
│   │
│   ├── public/                      # Static assets
│   │   ├── manifest.json           # PWA manifest
│   │   └── sw.js                   # Service Worker
│   │
│   └── src/                         # React source code
│       ├── main.jsx                # React entry point
│       ├── App.jsx                 # Root component & routing
│       ├── index.css               # Global styles
│       │
│       ├── context/                # State management
│       │   └── AuthContext.jsx     # Firebase auth context
│       │
│       ├── services/               # API layer
│       │   └── api.js              # Axios instance & requests
│       │
│       ├── hooks/                  # Custom React hooks
│       │
│       ├── pages/                  # Page components
│       │   ├── LoginPage.jsx
│       │   ├── DashboardPage.jsx
│       │   ├── InventoryPage.jsx
│       │   ├── TransactionsPage.jsx
│       │   ├── SuppliersPage.jsx
│       │   ├── DepartmentAllocationPage.jsx
│       │   ├── ExpiryManagementPage.jsx
│       │   ├── NotificationsPage.jsx
│       │   ├── AuditLogsPage.jsx
│       │   └── ComplianceManagementPage.jsx (disabled)
│       │
│       ├── components/             # Reusable UI components
│       │   ├── common/             # Shared components
│       │   │   ├── ProtectedRoute.jsx
│       │   │   ├── Loader.jsx
│       │   │   └── ...
│       │   ├── layout/             # Layout components
│       │   │   └── AppLayout.jsx
│       │   ├── inventory/          # Inventory-specific
│       │   ├── charts/             # Dashboard charts
│       │   └── forms/              # Form components
│       │
│       ├── utils/                  # Utility functions
│       └── styles/                 # Additional CSS
│
├── README.md                        # Project documentation
├── LOCAL_DEVELOPMENT.md            # Local setup guide
└── overview.md                      # This file
```

---

## 🔄 Working Flow & Data Flow

### 1. User Authentication Flow

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │
       │ 1. User clicks "Login"
       ↓
┌──────────────────────────┐
│  LoginPage Component     │
└──────┬───────────────────┘
       │
       │ 2. Firebase signInWithEmailAndPassword()
       ↓
┌──────────────────────────┐
│  Firebase Auth Server    │  (Google)
└──────┬───────────────────┘
       │
       │ 3. ID Token (JWT)
       ↓
┌──────────────────────────┐
│  AuthContext Updates     │
│  Sets user & idToken     │
└──────┬───────────────────┘
       │
       │ 4. Store token in localStorage
       ↓
┌──────────────────────────┐
│  Protected Routes        │
│  (Dashboard accessible)  │
└──────────────────────────┘
```

### 2. API Request Flow

```
┌──────────────────┐
│  React Component │
│  (e.g., Page)    │
└────────┬─────────┘
         │
         │ 1. User Action
         │    (click, form submit)
         ↓
┌────────────────────────────┐
│  API Service (axios)       │
│  - Get token from context  │
│  - Add Bearer header       │
│  - Make HTTP request       │
└────────┬───────────────────┘
         │
         │ 2. GET/POST /api/inventory?...
         │    Headers: {
         │      Authorization: "Bearer <idToken>",
         │      Content-Type: "application/json"
         │    }
         ↓
┌────────────────────────────┐
│  Django Backend Router     │
│  (config/urls.py)          │
└────────┬───────────────────┘
         │
         │ 3. Route to app
         │    /api/inventory → apps.inventory.urls
         ↓
┌────────────────────────────┐
│  DRF View                  │
│  (inventory/views.py)      │
└────────┬───────────────────┘
         │
         │ 4. Firebase Token Verification
         │    (@firebase_auth decorator)
         │    - Extract token from header
         │    - Call Firebase Admin SDK
         │    - Verify signature
         ↓
┌────────────────────────────┐
│  View Logic                │
│  - Query database          │
│  - Serialize response      │
│  - Return JSON             │
└────────┬───────────────────┘
         │
         │ 5. Response: 200 OK
         │    {
         │      "success": true,
         │      "data": [...]
         │    }
         ↓
┌────────────────────────────┐
│  React Component           │
│  Update state → Re-render  │
└────────────────────────────┘
```

### 3. Inventory Transaction Flow

```
User Action (Issue/Return/Request Item)
        ↓
Form Submission
        ↓
POST /api/transactions/create
        ↓
Backend Processes:
  1. Verify user authorization
  2. Validate item exists
  3. Check quantity availability
  4. Update inventory quantities
  5. Create transaction record
  6. Log audit entry
  7. Check low-stock threshold
  8. Create notification if needed
        ↓
Response with transaction ID
        ↓
Frontend Updates UI
  - Show success toast
  - Refresh inventory list
  - Update dashboard stats
```

---

## 🗂️ Data Models & Database Schema

### Core Data Models

#### 1. **User Model** (`apps.auth_app`)
```python
User
├── firebase_uid (unique, primary)
├── email
├── display_name
├── role (admin, staff, manager)
├── is_active
├── created_at
└── updated_at
```

#### 2. **InventoryItem Model** (`apps.inventory`)
```python
InventoryItem
├── item_code (unique)
├── name
├── category
├── location
├── unit (piece, box, carton, etc.)
├── description
├── manufacturer
├── supplier_id
├── department
├── barcode
├── batch_number / lot_number
├── expiry_date (indexed)
├── total_quantity
├── available_quantity
├── issued_quantity
├── minimum_threshold
├── is_low_stock (indexed)
├── compliance_standards (JSON)
├── created_by
├── created_at
├── updated_by
├── updated_at
└── usage_history (JSON)
```

#### 3. **Transaction Model** (`apps.transactions`)
```python
Transaction
├── transaction_id (unique)
├── item_id (FK to InventoryItem)
├── transaction_type (ISSUE/RETURN/REQUEST)
├── quantity
├── requested_by (user_id)
├── issued_by (user_id)
├── department
├── reason
├── notes
├── status (PENDING/APPROVED/COMPLETED/REJECTED)
├── created_at
└── updated_at
```

#### 4. **AuditLog Model** (`apps.audit`)
```python
AuditLog
├── action (CREATE/UPDATE/DELETE/ISSUE/RETURN)
├── entity_type (InventoryItem, Transaction, etc.)
├── entity_id
├── user_id
├── old_values (JSON)
├── new_values (JSON)
├── timestamp
└── ip_address
```

#### 5. **Notification Model** (`apps.notifications`)
```python
Notification
├── notification_id (unique)
├── user_id (FK to User)
├── notification_type (LOW_STOCK, EXPIRY, REQUEST, RESTOCK)
├── title
├── message
├── item_id (FK to InventoryItem)
├── is_read
├── created_at
└── read_at
```

#### 6. **Supplier Model** (`apps.suppliers`)
```python
Supplier
├── supplier_id (unique)
├── name
├── contact_person
├── phone
├── email
├── address
├── city / state / country
├── linked_items (JSON - item_ids)
├── created_at
└── updated_at
```

---

## 🔌 API Endpoints Overview

### Base URL: `http://localhost:5001/api`

| Module | Endpoint | Method | Purpose |
|--------|----------|--------|---------|
| **Auth** | `/auth/login` | POST | User login via Firebase token |
| | `/auth/profile` | GET | Get current user profile |
| **Inventory** | `/inventory/` | GET | List all items (with filters) |
| | `/inventory/` | POST | Create new item |
| | `/inventory/{id}/` | GET | Get item details |
| | `/inventory/{id}/` | PUT | Update item |
| | `/inventory/{id}/` | DELETE | Delete item |
| | `/inventory/search/` | GET | Search items by name/code |
| **Transactions** | `/transactions/` | GET | List transactions |
| | `/transactions/create/` | POST | Create transaction (issue/return) |
| | `/transactions/{id}/` | GET | Get transaction details |
| | `/transactions/{id}/approve/` | POST | Approve pending request |
| **Dashboard** | `/dashboard/stats/` | GET | Get dashboard statistics |
| | `/dashboard/low-stock/` | GET | Get low-stock items |
| | `/dashboard/expiring-soon/` | GET | Get expiring items |
| | `/dashboard/charts/` | GET | Get chart data |
| **Suppliers** | `/suppliers/` | GET | List suppliers |
| | `/suppliers/` | POST | Create supplier |
| | `/suppliers/{id}/` | PUT | Update supplier |
| **Departments** | `/departments/` | GET | List departments |
| | `/departments/{id}/allocate/` | POST | Allocate items to dept |
| **Notifications** | `/notifications/` | GET | Get user notifications |
| | `/notifications/{id}/read/` | POST | Mark notification read |
| **Audit** | `/audit/` | GET | Get audit logs |
| **Expiry** | `/expiry/` | GET | Get expiring items |
| | `/expiry/record-wastage/` | POST | Record wastage |
| **Compliance** | `/compliance/` | GET | Get compliance items |

---

## 🔐 Authentication & Authorization

### Firebase Authentication Flow
1. **Frontend**: User logs in with email/password
2. **Firebase**: Returns ID token (JWT)
3. **Frontend**: Stores token in localStorage & context
4. **API Requests**: Token sent in `Authorization: Bearer {token}` header
5. **Backend**: Verifies token using Firebase Admin SDK
6. **Backend**: Extracts user ID from token
7. **Backend**: Returns protected resource

### Authorization Levels
- **Role-based Access** (future expansion ready)
  - `admin` — Full system access
  - `manager` — Manage inventory & transactions
  - `staff` — View & issue items only

---

## 📊 Key Features & Modules

### 1. **Dashboard**
- Real-time statistics (total items, low stock, expiring soon)
- Monthly issued quantity chart
- Category breakdown pie chart
- Department-wise allocation view
- Alerts for critical actions

### 2. **Inventory Management**
- Add/Edit/Delete items with detailed metadata
- Barcode/QR code scanning for quick entry
- Search & filter by name, code, category, location
- Batch operations (bulk upload/export)
- Export inventory to CSV & PDF reports

### 3. **Transactions**
- **Issue**: Remove items from inventory
- **Return**: Add items back to inventory
- **Request**: Department requests (workflow-based)
- Full audit trail for every transaction
- Transaction history & analytics

### 4. **Supplier Management**
- Maintain supplier contact information
- Link suppliers to inventory items
- Track supplier performance
- Restock request tracking

### 5. **Department Allocation**
- Allocate items to specific departments
- Track department-wise consumption
- Department quotas and limits
- Usage reports by department

### 6. **Expiry & Wastage Management**
- Track items approaching expiry
- Record wastage with reasons
- Expiry alerts and reminders
- Compliance with disposal regulations

### 7. **Notifications**
- Low-stock alerts
- Expiry reminders
- Restock notifications
- Request approvals
- Real-time toast notifications

### 8. **Audit Logs**
- Complete action history
- Tracks: CREATE, UPDATE, DELETE, ISSUE, RETURN
- User who performed action
- Before/after values
- Timestamp & IP address

### 9. **Compliance Tracking**
- Assign standards (ISO, FDA, WHO)
- Track non-compliant items
- Compliance reports
- Audit readiness

---

## 🚀 Development Workflow

### Local Development Setup

```bash
# 1. Backend Setup
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
# Create .env file with Firebase credentials
python manage.py migrate
python run.py                   # Runs on http://localhost:5001

# 2. Frontend Setup (new terminal)
cd frontend
npm install
npm run dev                     # Runs on http://localhost:5173
```

### Development Commands

**Backend:**
```bash
python run.py                   # Start server
python manage.py migrate        # Apply migrations
python manage.py makemigrations # Create migrations
python manage.py shell          # Django shell
pytest                          # Run tests
```

**Frontend:**
```bash
npm run dev                     # Dev server with HMR
npm run build                   # Production build
npm run preview                 # Preview production build
```

---

## 📦 Deployment

### Production Deployment

**Backend (Render.yaml configured):**
```yaml
services:
  - type: web
    name: medstock-api
    env: python
    buildCommand: pip install -r requirements.txt && python manage.py migrate
    startCommand: gunicorn config.wsgi:application
```

**Frontend:**
- Build: `npm run build`
- Output: `dist/`
- Deploy to Vercel, Netlify, or any static host

### Environment Variables Required

**Backend (.env):**
```
DEBUG=True/False
DJANGO_SECRET_KEY=your-secret-key
PORT=5001
FIREBASE_PROJECT_ID=inv1-b3246
FIREBASE_SERVICE_ACCOUNT_JSON={"type":"service_account",...}
CORS_ORIGINS=http://localhost:5173
LOW_STOCK_DEFAULT_THRESHOLD=10
```

**Frontend (.env.local):**
```
VITE_FIREBASE_API_KEY=...
VITE_FIREBASE_AUTH_DOMAIN=...
VITE_FIREBASE_PROJECT_ID=inv1-b3246
```

---

## 📈 Performance Considerations

### Database Optimization
- Indexed fields: `item_code`, `category`, `location`, `is_low_stock`, `expiry_date`, `department`
- Django ORM query optimization with `select_related()` and `prefetch_related()`
- Pagination for large datasets (inventory, transactions, audit logs)

### Frontend Optimization
- Vite code splitting & lazy loading
- React.lazy for route-based code splitting
- Image optimization with Pillow (backend)
- API response caching with Axios interceptors

### API Response Times
- Dashboard stats: < 500ms
- Inventory search: < 200ms
- Transaction creation: < 300ms
- Audit log retrieval: < 500ms

---

## 🛡️ Security Features

1. **Firebase Authentication**: Secure token-based auth
2. **CORS Policy**: Restricted to allowed origins
3. **Token Verification**: Every request verified with Firebase
4. **Input Validation**: Serializer-level validation
5. **SQL Injection Prevention**: Django ORM parameterized queries
6. **Audit Logging**: Every action logged and traceable
7. **Rate Limiting**: (Can be added via Django middleware)
8. **HTTPS**: Required in production

---

## 🔧 Configuration Files

### Frontend Configuration

**vite.config.js** — Vite bundler settings
```javascript
- Dev server port: 5173
- HMR enabled for hot reload
- React Fast Refresh enabled
```

**tailwind.config.js** — Utility CSS framework
```javascript
- Theme customization
- Plugin configuration
- Content paths for purging
```

**postcss.config.js** — CSS post-processing
```javascript
- Tailwind CSS integration
- Autoprefixer for browser support
```

### Backend Configuration

**settings.py** — Django configuration
```python
- Database: SQLite (dev) / PostgreSQL (prod)
- Installed apps: 9 Django apps
- Middleware: Security, CORS, CSRF
- Static files configuration
- REST Framework settings
```

**requirements.txt** — Python dependencies
```
Django 4.2.11+
djangorestframework 3.14.0+
firebase-admin 6.5.0+
gunicorn 22.0.0+
...
```

---

## 📝 Development Notes

### Disabled Features
- **Compliance Management Page** — Commented out in `App.jsx` (can be re-enabled)

### Future Enhancements
- Role-based access control (RBAC)
- Email notifications integration
- SMS alerts for critical items
- Advanced analytics & reporting
- Mobile app (React Native)
- Real-time WebSocket updates
- Machine learning for demand forecasting

### Known Issues/Limitations
- SQLite not recommended for production (use PostgreSQL)
- No pagination limits on some endpoints
- Compliance feature partially implemented

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Start backend | `python run.py` |
| Start frontend | `npm run dev` |
| Run tests | `pytest` |
| Create migrations | `python manage.py makemigrations` |
| Apply migrations | `python manage.py migrate` |
| Build for production | `npm run build` |
| Access API docs | `http://localhost:5001/api` |
| Access frontend | `http://localhost:5173` |
| Firebase project | `inv1-b3246` |

---

## 📄 Related Documentation
- [README.md](README.md) — Project overview & features
- [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md) — Local setup guide
- Django Documentation: https://docs.djangoproject.com
- React Documentation: https://react.dev
- Firebase Documentation: https://firebase.google.com/docs

---

**Last Updated**: May 20, 2026  
**Status**: Active Development  
**Version**: 1.0.0
