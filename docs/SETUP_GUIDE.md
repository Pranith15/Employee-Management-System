# QuickEMS - Setup and Installation Guide

## Prerequisites
- **Python**: Version 3.10+
- **Node.js**: Version 18+ & npm
- **MySQL**: Version 8.0+

---

## 1. Database Setup
Log into MySQL and execute:
```sql
CREATE DATABASE IF NOT EXISTS ems_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

## 2. Backend Setup (Django REST Framework)
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Activate your virtual environment:
   ```bash
   # Windows PowerShell
   .\venv\Scripts\Activate.ps1
   # Linux / macOS
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables in `.env`:
   ```env
   SECRET_KEY=your-secure-django-secret-key
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost
   DB_NAME=ems_db
   DB_USER=root
   DB_PASSWORD=root
   DB_HOST=127.0.0.1
   DB_PORT=3306
   CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
   ```
5. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
6. Seed initial departments, demo users, and sample records:
   ```bash
   python manage.py seed_data
   ```
7. Start the API server:
   ```bash
   python manage.py runserver
   ```

---

## 3. Frontend Setup (React.js + Tailwind CSS)
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
4. Access the application at: `http://localhost:5173`

---

## 4. Test Accounts
- **Administrator**:
  - Email: `admin@example.com`
  - Password: `admin123`
- **Employee (John Doe - Sr Developer)**:
  - Email: `john@example.com`
  - Password: `employee123`
