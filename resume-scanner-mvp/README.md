# Resume Scanner MVP

## Features
- JWT auth (roles: recruiter, student, college_admin)
- Resume upload and parsing (simple)
- Explainable matching (matched/missing keywords, contributions)
- Recruiter ↔ College report requests and submissions
- Notifications (console print for MVP)

## Run locally
1) Create virtualenv and install deps
```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
```
2) Run backend
```bash
set FLASK_APP=backend/app.py
set FLASK_ENV=development
flask run --app backend/app:create_app --debug
```
By default the frontend static files are served at `/`.

## API quickstart
- Signup: POST /auth/signup { name,email,password,role }
- Login: POST /auth/login { email,password } → token
- Student:
  - POST /student/upload_resume (Bearer) { resume_text }
  - GET /student/profile (Bearer)
  - GET /student/jobs/{job_id}/match (Bearer)
- Recruiter:
  - POST /recruiter/jobs (Bearer) { title, description }
  - POST /recruiter/students/{student_id}/request_report (Bearer)
  - GET /recruiter/requests (Bearer)
  - GET /recruiter/students/{student_id}/reports (Bearer)
  - GET /recruiter/jobs/{job_id}/students/{student_id}/match_explanation (Bearer)
- College:
  - GET /college/requests (Bearer)
  - POST /college/requests/{request_id}/report (Bearer) { report }

## Seeding (optional)
Use `/auth/signup` to create users with roles, then login to obtain a token.
For recruiter-college mapping, insert a `StudentCollegeMap` row linking a `Student` to a `College`.

