from flask import Blueprint, request, jsonify
from database import db
from models import Job, Student, CollegeReport, ReportRequest, StudentCollegeMap, College, User
from services.matcher import calculate_match
from services.notification import notify_user
from auth.utils import require_role

recruiter_bp = Blueprint("recruiter", __name__)

@recruiter_bp.route("/jobs", methods=["POST"])
@require_role(["recruiter"]) 
def create_job():
    data = request.json
    recruiter_id = request.user["user_id"]
    job = Job(recruiter_id=recruiter_id, title=data["title"], description=data["description"])
    db.session.add(job)
    db.session.commit()
    return jsonify({"message": "Job created"}), 201

@recruiter_bp.route("/jobs", methods=["GET"])
@require_role(["recruiter"]) 
def list_jobs():
    recruiter_id = request.user["user_id"]
    jobs = Job.query.filter_by(recruiter_id=recruiter_id).all()
    return jsonify([{ "id": j.id, "title": j.title, "description": j.description } for j in jobs])

@recruiter_bp.route("/jobs/<int:job_id>", methods=["PUT"])
@require_role(["recruiter"]) 
def update_job(job_id):
    recruiter_id = request.user["user_id"]
    job = Job.query.get(job_id)
    if not job or job.recruiter_id != recruiter_id:
        return jsonify({"error": "Not found"}), 404
    data = request.json or {}
    if "title" in data: job.title = data["title"]
    if "description" in data: job.description = data["description"]
    db.session.commit()
    return jsonify({"message": "Job updated"})

@recruiter_bp.route("/jobs/<int:job_id>", methods=["DELETE"])
@require_role(["recruiter"]) 
def delete_job(job_id):
    recruiter_id = request.user["user_id"]
    job = Job.query.get(job_id)
    if not job or job.recruiter_id != recruiter_id:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(job)
    db.session.commit()
    return jsonify({"message": "Job deleted"})

@recruiter_bp.route("/jobs/<int:job_id>/candidates", methods=["GET"])
@require_role(["recruiter"]) 
def list_candidates(job_id):
    # Simple baseline: return all students with naive score against this job
    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    students = Student.query.all()
    result = []
    for s in students:
        resume_data = {"skills": [t.lower() for t in (s.resume_text or "").split()]}
        explanation = calculate_match(resume_data, job.description or "")
        result.append({
            "student_id": s.id,
            "match_score": explanation.get("score", 0),
            "matched_keywords": explanation.get("matched_keywords", []),
        })
    # Sort by score desc
    result.sort(key=lambda x: x["match_score"], reverse=True)
    return jsonify(result)

@recruiter_bp.route("/students/<int:student_id>/request_report", methods=["POST"])
@require_role(["recruiter"]) 
def request_report(student_id):
    recruiter_id = request.user["user_id"]
    mapping = StudentCollegeMap.query.filter_by(student_id=student_id).first()
    if not mapping:
        return jsonify({"error": "Student is not linked to a college"}), 400
    college = College.query.get(mapping.college_id)
    if not college:
        return jsonify({"error": "College not found"}), 404

    req = ReportRequest(student_id=student_id, recruiter_id=recruiter_id, college_id=college.id, status="pending")
    db.session.add(req)
    db.session.commit()

    # notify college admin (simplified: by college email)
    if college.email:
        notify_user(college.email, f"New report request (#{req.id}) for student {student_id}")

    return jsonify({"message": "Report request created", "request_id": req.id})

@recruiter_bp.route("/requests", methods=["GET"])
@require_role(["recruiter"]) 
def list_requests():
    recruiter_id = request.user["user_id"]
    reqs = ReportRequest.query.filter_by(recruiter_id=recruiter_id).order_by(ReportRequest.created_at.desc()).all()
    return jsonify([{ "id": r.id, "student_id": r.student_id, "college_id": r.college_id, "status": r.status, "created_at": r.created_at.isoformat(), "fulfilled_at": r.fulfilled_at.isoformat() if r.fulfilled_at else None } for r in reqs])

@recruiter_bp.route("/students/<int:student_id>/reports", methods=["GET"])
@require_role(["recruiter"]) 
def list_student_reports(student_id):
    reports = CollegeReport.query.filter_by(student_id=student_id).order_by(CollegeReport.uploaded_at.desc()).all()
    return jsonify([{ "id": c.id, "request_id": c.request_id, "uploaded_at": c.uploaded_at.isoformat(), "report_text": c.report_text } for c in reports])

@recruiter_bp.route("/jobs/<int:job_id>/students/<int:student_id>/match_explanation", methods=["GET"])
@require_role(["recruiter"]) 
def match_explanation(job_id, student_id):
    job = Job.query.get(job_id)
    student = Student.query.get(student_id)
    if not job or not student:
        return jsonify({"error": "Job or student not found"}), 404
    # For MVP, re-parse resume minimally to build a skills list from text
    resume_data = {"skills": [s.lower() for s in student.resume_text.split()]} if student.resume_text else {"skills": []}
    explanation = calculate_match(resume_data, job.description or "")
    return jsonify(explanation)

