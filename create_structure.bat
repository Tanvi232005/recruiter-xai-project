@echo off
REM === Resume Scanner MVP Project Structure Creator ===

REM Create main project folder
mkdir resume-scanner-mvp
cd resume-scanner-mvp

REM --- Backend ---
mkdir backend
cd backend

REM Core backend files
type nul > app.py
type nul > config.py
type nul > models.py
type nul > database.py

REM Auth module
mkdir auth
cd auth
type nul > __init__.py
type nul > routes.py
type nul > utils.py
cd ..

REM Routes module
mkdir routes
cd routes
type nul > __init__.py
type nul > recruiter_routes.py
type nul > student_routes.py
type nul > college_routes.py
cd ..

REM Services module
mkdir services
cd services
type nul > resume_parser.py
type nul > matcher.py
type nul > notification.py
cd ..

REM Static & Templates
mkdir static
mkdir templates

cd ..

REM --- Frontend ---
mkdir frontend
cd frontend
type nul > index.html
type nul > login.html
type nul > recruiter_dashboard.html
type nul > college_dashboard.html
type nul > student_dashboard.html

mkdir css
cd css
type nul > style.css
cd ..

mkdir js
cd js
type nul > app.js
cd ..
cd ..

REM --- Migrations ---
mkdir migrations

REM --- Tests ---
mkdir tests
cd tests
type nul > test_auth.py
type nul > test_resume_parser.py
type nul > test_routes.py
cd ..

REM --- Root files ---
type nul > requirements.txt
type nul > README.md
type nul > .env

echo.
echo === Project structure created successfully! ===
pause
