from flask import Blueprint, request, jsonify
from database import db
from models import Student, CollegeReport
from services.resume_parser import parse_resume
from auth.utils import require_role
from models import Job
from services.matcher import calculate_match

student_bp = Blueprint("student", __name__)

@student_bp.route("/upload_resume", methods=["POST"])
@require_role(["student"]) 
def upload_resume():
    data = request.json
    parsed = parse_resume(data["resume_text"])
    user_id = request.user["user_id"]
    student = Student(user_id=user_id, resume_text=data["resume_text"], match_score=0)
    db.session.add(student)
    db.session.commit()
    return jsonify({"message": "Resume uploaded", "parsed": parsed})

@student_bp.route("/profile", methods=["GET"])
@require_role(["student"]) 
def get_profile():
    user_id = request.user["user_id"]
    s = Student.query.filter_by(user_id=user_id).first()
    if not s:
        return jsonify({"error": "Student profile not found"}), 404
    reports = CollegeReport.query.filter_by(student_id=s.id).order_by(CollegeReport.uploaded_at.desc()).all()
    return jsonify({
        "student_id": s.id,
        "resume_text": s.resume_text,
        "match_score": s.match_score,
        "college_reports": [{
            "id": r.id,
            "uploaded_at": r.uploaded_at.isoformat(),
            "report_text": r.report_text
        } for r in reports]
    })

@student_bp.route("/jobs/<int:job_id>/match", methods=["GET"])
@require_role(["student"]) 
def get_match_for_job(job_id):
    user_id = request.user["user_id"]
    s = Student.query.filter_by(user_id=user_id).first()
    job = Job.query.get(job_id)
    if not s or not job:
        return jsonify({"error": "Student or job not found"}), 404
    resume_data = {"skills": [t.lower() for t in (s.resume_text or "").split()]}
    explanation = calculate_match(resume_data, job.description or "")
    # Optionally update stored score for quick display
    s.match_score = explanation.get("score", 0)
    db.session.commit()
    return jsonify(explanation)
