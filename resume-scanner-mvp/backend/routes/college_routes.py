from flask import Blueprint, request, jsonify
from database import db
from models import CollegeReport, ReportRequest, StudentCollegeMap
from services.notification import notify_user
from auth.utils import require_role

college_bp = Blueprint("college", __name__)

@college_bp.route("/requests", methods=["GET"])
@require_role(["college_admin"]) 
def list_requests():
    # In a real app, map college_admin user->college; for MVP, list all pending
    pending = ReportRequest.query.filter_by(status="pending").order_by(ReportRequest.created_at.desc()).all()
    return jsonify([{ "id": r.id, "student_id": r.student_id, "recruiter_id": r.recruiter_id, "college_id": r.college_id, "created_at": r.created_at.isoformat() } for r in pending])

@college_bp.route("/requests/<int:request_id>/report", methods=["POST"])
@require_role(["college_admin"]) 
def submit_report(request_id):
    data = request.json
    req = ReportRequest.query.get(request_id)
    if not req or req.status != "pending":
        return jsonify({"error": "Invalid request"}), 400
    report = CollegeReport(student_id=req.student_id, college_id=req.college_id, request_id=req.id, report_text=data.get("report"))
    db.session.add(report)
    req.status = "fulfilled"
    from datetime import datetime as _dt
    req.fulfilled_at = _dt.utcnow()
    db.session.commit()

    # notify recruiter (simplified - lookup email by user id if available)
    # For MVP we skip email lookup and rely on print notification
    notify_user("recruiter@example.com", f"College submitted report for request #{req.id}")

    return jsonify({"message": "Report submitted", "report_id": report.id})

@college_bp.route("/map_student", methods=["POST"])
@require_role(["college_admin"]) 
def map_student_to_college():
    data = request.json or {}
    student_id = data.get("student_id")
    college_id = data.get("college_id")
    if not student_id or not college_id:
        return jsonify({"error": "student_id and college_id are required"}), 400
    existing = StudentCollegeMap.query.filter_by(student_id=student_id).first()
    if existing:
        existing.college_id = college_id
    else:
        db.session.add(StudentCollegeMap(student_id=student_id, college_id=college_id))
    db.session.commit()
    return jsonify({"message": "Student mapped to college"})
