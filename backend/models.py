from bson import ObjectId
from datetime import datetime

def to_object_id(value: str):
    return ObjectId(value)

def serialize_student(doc):
    return {
        "id": str(doc["_id"]),
        "roll_number": doc.get("roll_number"),
        "name": doc.get("name"),
        "email": doc.get("email"),
        "department": doc.get("department"),
        "father_name": doc.get("father_name", ""),
        "gender": doc.get("gender", ""),
        "education_level": doc.get("education_level", ""),
        "class_name": doc.get("class_name", ""),
        "section": doc.get("section", ""),
        "semester": doc.get("semester"),
        "is_active": doc.get("is_active", True),
        "photo_count": doc.get("photo_count", 0),
        "created_at": doc.get("created_at").isoformat() if doc.get("created_at") else None,
    }

def serialize_attendance(doc):
    return {
        "id": str(doc["_id"]),
        "student_id": str(doc["student_id"]),
        "roll_number": doc.get("roll_number"),
        "name": doc.get("name"),
        "date": doc.get("date"),
        "status": doc.get("status"),
        "confidence": doc.get("confidence"),
        "marked_at": doc.get("marked_at").isoformat() if doc.get("marked_at") else None,
    }

def serialize_model_version(doc):
    return {
        "id": str(doc["_id"]),
        "version": doc.get("version"),
        "trained_at": doc.get("trained_at").isoformat() if doc.get("trained_at") else None,
        "students_trained": doc.get("students_trained"),
        "accuracy": doc.get("accuracy"),
    }

def serialize_log(doc):
    return {
        "id": str(doc["_id"]),
        "timestamp": doc.get("timestamp").isoformat() if doc.get("timestamp") else None,
        "action": doc.get("action"),
        "details": doc.get("details"),
        "actor": doc.get("actor"),
    }
