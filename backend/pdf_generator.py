import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, A3, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)

HEADER_BG = colors.HexColor("#1F3864")
HEADER_TEXT = colors.white
TITLE_COLOR = colors.HexColor("#1F3864")
GRID_COLOR = colors.HexColor("#BFBFBF")
STATUS_BG = {
    "P": colors.HexColor("#C6EFCE"),
    "A": colors.HexColor("#FFC7CE"),
    "L": colors.HexColor("#FFEB9C"),
    "—": colors.HexColor("#F2F2F2"),
}

_styles = getSampleStyleSheet()
_title_style = ParagraphStyle("Title2", parent=_styles["Title"], fontSize=16, textColor=TITLE_COLOR, spaceAfter=4)
_subtitle_style = ParagraphStyle(
    "Subtitle2", parent=_styles["Normal"], fontSize=10, textColor=colors.HexColor("#595959"), spaceAfter=10
)


def _build_pdf(title, subtitle, headers, rows, col_widths, pagesize, cell_bg=None):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=pagesize,
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title=title,
    )
    elements = [Paragraph(title, _title_style), Paragraph(subtitle, _subtitle_style)]

    table_data = [[Paragraph(f"<b>{h}</b>", ParagraphStyle("h", parent=_styles["Normal"], textColor=HEADER_TEXT, fontSize=9)) for h in headers]]
    for r in rows:
        table_data.append([Paragraph(str(v), _styles["Normal"]) for v in r])

    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), HEADER_TEXT),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID_COLOR),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F7F7")]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if cell_bg:
        for (col, row), bg in cell_bg.items():
            style_cmds.append(("BACKGROUND", (col, row), (col, row), bg))
    table.setStyle(TableStyle(style_cmds))
    elements.append(table)
    doc.build(elements)
    return buffer.getvalue()


def _class_or_semester(r):
    """Combined Class / Semester display value for a student row."""
    if r.get("education_level") == "BS" and r.get("semester"):
        return f"Semester {r['semester']}"
    return r.get("class_name") or "—"


def generate_daily_pdf(date_str, rows, summary):
    """rows: list of dicts with roll_number, name, father_name, gender, department,
    education_level, class_name, section, semester, status, check_in_time.
    Returns bytes of the .pdf file."""
    headers = ["#", "Roll Number", "Name", "Father Name", "Gender", "Department", "Level", "Class / Semester", "Section", "Status", "Check-in Time", "Remarks"]
    table_rows = []
    cell_bg = {}
    for i, r in enumerate(rows, start=1):
        status = r["status"]
        short = {"PRESENT": "P", "ABSENT": "A", "LEAVE": "L"}.get(status, "—")
        remarks = {"PRESENT": "", "ABSENT": "Absent", "LEAVE": "On Leave"}.get(status, "")
        table_rows.append(
            [
                i,
                r["roll_number"],
                r["name"],
                r.get("father_name") or "—",
                r.get("gender") or "—",
                r["department"],
                r.get("education_level") or "—",
                _class_or_semester(r),
                r.get("section") or "—",
                short,
                r["check_in_time"] or "—",
                remarks,
            ]
        )
        cell_bg[(9, i)] = STATUS_BG[short]

    subtitle = (
        f"Date: {date_str} &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"Total Students: {summary['total_students']} &nbsp;&nbsp;•&nbsp;&nbsp; "
        f"Present: {summary['present']} &nbsp;&nbsp;•&nbsp;&nbsp; "
        f"Absent: {summary['absent']} &nbsp;&nbsp;•&nbsp;&nbsp; "
        f"Leave: {summary['leave']}"
    )
    return _build_pdf(
        title=f"Daily Attendance Report — {date_str}",
        subtitle=subtitle,
        headers=headers,
        rows=table_rows,
        col_widths=[10 * mm, 24 * mm, 38 * mm, 34 * mm, 14 * mm, 26 * mm, 22 * mm, 24 * mm, 13 * mm, 14 * mm, 22 * mm, 28 * mm],
        pagesize=landscape(A4),
        cell_bg=cell_bg,
    )


def generate_monthly_pdf(month_label, days, rows, summary):
    """rows: list of dicts with roll_number, name, father_name, gender, department,
    education_level, class_name, section, semester, marks (list of 'P'/'A'/'L'/'—'),
    present, absent, leave, total_days. Returns bytes of the .pdf file."""
    n_days = len(days)
    headers = ["#", "Roll Number", "Name", "Father Name", "Gender", "Department", "Level", "Class / Semester", "Section"] + [str(d) for d in days] + ["P", "A", "L", "%"]
    table_rows = []
    cell_bg = {}
    for i, r in enumerate(rows, start=1):
        table_rows.append(
            [i, r["roll_number"], r["name"], r.get("father_name") or "—", r.get("gender") or "—", r["department"], r.get("education_level") or "—", _class_or_semester(r), r.get("section") or "—"] + list(r["marks"]) + [
                r["present"],
                r["absent"],
                r["leave"],
                r["percentage"],
            ]
        )
        for j, mark in enumerate(r["marks"]):
            cell_bg[(9 + j, i)] = STATUS_BG[mark]

    subtitle = (
        f"Month: {month_label} &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"Working Days: {summary['working_days']} &nbsp;&nbsp;•&nbsp;&nbsp; "
        f"Total Students: {summary['total_students']} &nbsp;&nbsp;•&nbsp;&nbsp; "
        f"Legend: P = Present, A = Absent, L = Leave, — = Not enrolled / no record"
    )
    # Identity columns wider; day columns narrow.
    col_widths = [10 * mm, 22 * mm, 34 * mm, 30 * mm, 13 * mm, 24 * mm, 20 * mm, 22 * mm, 12 * mm] + [5.3 * mm] * n_days + [9 * mm, 9 * mm, 9 * mm, 11 * mm]
    return _build_pdf(
        title=f"Monthly Attendance Register — {month_label}",
        subtitle=subtitle,
        headers=headers,
        rows=table_rows,
        col_widths=col_widths,
        pagesize=landscape(A3),
        cell_bg=cell_bg,
    )
