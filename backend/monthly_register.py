"""
Monthly register data builder.

Shared by the Excel and PDF monthly-register downloads so both reports
always show the same numbers. Builds a per-student, per-day status grid
for one calendar month:

  - "P": present - a stored attendance record for that student on that
    date, with verification_source != "LEAVE"
  - "A": absent - no stored record for that student on that date
  - "L": on leave - a stored record with verification_source "LEAVE"
  - "—": holiday / no class - a date with no attendance records at all
    (no student was marked that day, so no class was held)

Only active students are listed, ordered by roll number. Per-student
totals count P / A / L over class days only (holidays excluded), and the
attendance percentage is present / class days.
"""

import calendar
from datetime import date

from database import get_db, attendance_col, students_col

LEAVE_SOURCE = "LEAVE"


def is_leave(record) -> bool:
    return bool(record) and record.get("verification_source") == LEAVE_SOURCE


def build_monthly_register(db, year: int, month: int):
    days_in_month = calendar.monthrange(year, month)[1]
    days = list(range(1, days_in_month + 1))

    students = list(students_col.find({"is_active": True}).sort("roll_number", 1))

    # All records for the month, grouped by (roll_number, day)
    month_start = date(year, month, 1).isoformat()
    month_end = date(year, month, days_in_month).isoformat()
    records = attendance_col.find(
        {
            "attendance_date": {"$gte": month_start, "$lte": month_end},
            "roll_number": {"$in": [s["roll_number"] for s in students]},
        }
    )
    by_student_day = {}
    class_days = set()
    for r in records:
        d = date.fromisoformat(r["attendance_date"])
        by_student_day[(r["roll_number"], d.day)] = r
        class_days.add(d.day)

    # Per-student rows
    rows = []
    totals = {"present": 0, "absent": 0, "leave": 0}
    for serial, s in enumerate(students, start=1):
        marks = {}
        present = absent = leave = 0
        for d in days:
            if d not in class_days:
                marks[d] = "—"
                continue
            rec = by_student_day.get((s["roll_number"], d))
            if rec is None:
                marks[d] = "A"
                absent += 1
            elif is_leave(rec):
                marks[d] = "L"
                leave += 1
            else:
                marks[d] = "P"
                present += 1
        class_day_count = len(class_days)
        pct = round((present / class_day_count) * 100, 1) if class_day_count else 0.0
        totals["present"] += present
        totals["absent"] += absent
        totals["leave"] += leave
        rows.append(
            {
                "serial": serial,
                "roll_number": s["roll_number"],
                "name": s["name"],
                "father_name": s.get("father_name", ""),
                "gender": s.get("gender", ""),
                "education_level": s.get("education_level", ""),
                "class_name": s.get("class_name", ""),
                "section": s.get("section", ""),
                "semester": s.get("semester"),
                "marks": marks,
                "totals": {
                    "present": present,
                    "absent": absent,
                    "leave": leave,
                    "percentage": pct,
                },
            }
        )

    day_totals = {
        d: sum(1 for row in rows if row["marks"].get(d) == "P") for d in days
    }
    totals["percentage"] = (
        round((totals["present"] / (totals["present"] + totals["absent"] + totals["leave"])) * 100, 1)
        if (totals["present"] + totals["absent"] + totals["leave"])
        else 0.0
    )

    return {
        "year": year,
        "month": month,
        "month_label": calendar.month_name[month],
        "days": days,
        "students": rows,
        "day_totals": day_totals,
        "totals": totals,
    }
