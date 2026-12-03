from calendar import monthrange
from datetime import date


def build_monthly_register(year, month, students, attendance_by_date):
    """Build the monthly register grid.

    students: list of dicts with roll_number, name, department, created_at (date or ISO string).
    attendance_by_date: dict mapping 'YYYY-MM-DD' -> {roll_number: record dict}
        where record has verification_source and check_in_time.
    Returns (days, rows, summary) where days is the list of day numbers in the month,
    rows is a list of per-student dicts, and summary has working_days / total_students.
    """
    _, num_days = monthrange(year, month)
    days = list(range(1, num_days + 1))

    # A student only appears from their enrollment date onwards.
    # (Students enrolled mid-month show '—' before their enrollment date.)
    rows = []
    for student in students:
        created = student.get("created_at")
        if isinstance(created, str):
            created_date = date.fromisoformat(created[:10])
        elif isinstance(created, date):
            created_date = created
        else:
            created_date = None

        marks = []
        present = absent = leave = 0
        for day in days:
            day_date = date(year, month, day)
            if created_date and day_date < created_date:
                marks.append("—")
                continue
            day_key = day_date.isoformat()
            record = attendance_by_date.get(day_key, {}).get(student["roll_number"])
            if record:
                if record["verification_source"] == "LEAVE":
                    marks.append("L")
                    leave += 1
                else:
                    marks.append("P")
                    present += 1
            else:
                marks.append("A")
                absent += 1

        total_days = present + absent + leave
        percentage = round((present / total_days) * 100, 1) if total_days else 0.0
        rows.append(
            {
                "roll_number": student["roll_number"],
                "name": student["name"],
                "father_name": student.get("father_name", ""),
                "gender": student.get("gender", ""),
                "department": student["department"],
                "education_level": student.get("education_level", ""),
                "class_name": student.get("class_name", ""),
                "section": student.get("section", ""),
                "semester": student.get("semester"),
                "marks": marks,
                "present": present,
                "absent": absent,
                "leave": leave,
                "total_days": total_days,
                "percentage": percentage,
            }
        )

    summary = {
        "working_days": num_days,
        "total_students": len(rows),
    }
    return days, rows, summary
