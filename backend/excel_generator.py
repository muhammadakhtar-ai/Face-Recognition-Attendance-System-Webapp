import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(name="Calibri", bold=True, size=14, color="1F3864")
SUBTITLE_FONT = Font(name="Calibri", size=10, color="595959")
SUMMARY_FONT = Font(name="Calibri", bold=True, size=11)
THIN_BORDER = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)
STATUS_FILLS = {
    "P": PatternFill("solid", fgColor="C6EFCE"),
    "A": PatternFill("solid", fgColor="FFC7CE"),
    "L": PatternFill("solid", fgColor="FFEB9C"),
    "—": PatternFill("solid", fgColor="F2F2F2"),
}


def _style_header_row(ws, row_idx, ncols):
    for col in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER


def _style_data_cell(cell, status=None):
    cell.font = Font(name="Calibri", size=11)
    cell.border = THIN_BORDER
    cell.alignment = Alignment(vertical="center")
    if status in STATUS_FILLS:
        cell.fill = STATUS_FILLS[status]


def _class_or_semester(r):
    """Combined Class / Semester display value for a student row."""
    if r.get("education_level") == "BS" and r.get("semester"):
        return f"Semester {r['semester']}"
    return r.get("class_name") or "—"


def generate_daily_excel(date_str, rows, summary):
    """rows: list of dicts with roll_number, name, father_name, gender, department,
    education_level, class_name, section, semester, status, check_in_time.
    status in PRESENT / ABSENT / LEAVE. Returns bytes of the .xlsx file."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Daily Report"

    headers = ["#", "Roll Number", "Name", "Father Name", "Gender", "Department", "Level", "Class / Semester", "Section", "Status", "Check-in Time", "Remarks"]
    widths = [5, 16, 26, 24, 10, 20, 16, 16, 10, 12, 14, 24]
    ncols = len(headers)
    last_col = get_column_letter(ncols)

    # Title block
    ws.merge_cells(f"A1:{last_col}1")
    ws["A1"] = f"Daily Attendance Report — {date_str}"
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 26

    ws.merge_cells(f"A2:{last_col}2")
    ws["A2"] = (
        f"Total Students: {summary['total_students']}   •   "
        f"Present: {summary['present']}   •   "
        f"Absent: {summary['absent']}   •   "
        f"Leave: {summary['leave']}"
    )
    ws["A2"].font = SUBTITLE_FONT
    ws.row_dimensions[2].height = 18

    # Header row (row 4)
    header_row = 4
    for col, h in enumerate(headers, start=1):
        ws.cell(row=header_row, column=col, value=h)
    _style_header_row(ws, header_row, ncols)
    ws.row_dimensions[header_row].height = 22

    # Data rows
    for i, r in enumerate(rows, start=1):
        row_idx = header_row + i
        status = r["status"]
        short = {"PRESENT": "P", "ABSENT": "A", "LEAVE": "L"}.get(status, "—")
        remarks = {"PRESENT": "", "ABSENT": "Absent", "LEAVE": "On Leave"}.get(status, "")
        values = [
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
        for col, val in enumerate(values, start=1):
            cell = ws.cell(row=row_idx, column=col, value=val)
            _style_data_cell(cell, status=short if col == 10 else None)
            if col in (1, 10, 11):
                cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[row_idx].height = 18

    # Summary row after data
    summary_row = header_row + len(rows) + 1
    ws.merge_cells(start_row=summary_row, start_column=1, end_row=summary_row, end_column=ncols)
    cell = ws.cell(
        row=summary_row,
        column=1,
        value=(
            f"Summary — Present: {summary['present']} | "
            f"Absent: {summary['absent']} | Leave: {summary['leave']} | "
            f"Total: {summary['total_students']}"
        ),
    )
    cell.font = SUMMARY_FONT
    cell.alignment = Alignment(horizontal="left", vertical="center")

    for col, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col)].width = w

    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A{header_row}:{last_col}{header_row + len(rows)}"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def generate_monthly_excel(month_label, days, rows, summary):
    """rows: list of dicts with roll_number, name, father_name, gender, department,
    education_level, class_name, section, semester, marks (list of 'P'/'A'/'L'/'—'),
    present, absent, leave, total_days. Returns bytes of the .xlsx file."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Monthly Register"

    n_days = len(days)
    # Columns: # | Roll | Name | Father | Gender | Dept | Level | Class/Sem | Section | D1..Dn | P | A | L | %
    headers = ["#", "Roll Number", "Name", "Father Name", "Gender", "Department", "Level", "Class / Semester", "Section"] + [str(d) for d in days] + ["P", "A", "L", "%"]
    widths = [5, 14, 26, 24, 10, 18, 16, 15, 10] + [4] * n_days + [5, 5, 5, 7]
    first_day_col = 10

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    ws.cell(row=1, column=1, value=f"Monthly Attendance Register — {month_label}").font = TITLE_FONT
    ws.row_dimensions[1].height = 26

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))
    ws.cell(
        row=2,
        column=1,
        value=(
            f"Working Days: {summary['working_days']}   •   "
            f"Total Students: {summary['total_students']}   •   "
            f"Legend: P = Present, A = Absent, L = Leave, — = Not enrolled / no record"
        ),
    ).font = SUBTITLE_FONT
    ws.row_dimensions[2].height = 18

    header_row = 4
    for col, h in enumerate(headers, start=1):
        ws.cell(row=header_row, column=col, value=h)
    _style_header_row(ws, header_row, len(headers))
    ws.row_dimensions[header_row].height = 22

    for i, r in enumerate(rows, start=1):
        row_idx = header_row + i
        values = [i, r["roll_number"], r["name"], r.get("father_name") or "—", r.get("gender") or "—", r["department"], r.get("education_level") or "—", _class_or_semester(r), r.get("section") or "—"] + list(r["marks"]) + [
            r["present"],
            r["absent"],
            r["leave"],
            r["percentage"],
        ]
        for col, val in enumerate(values, start=1):
            cell = ws.cell(row=row_idx, column=col, value=val)
            is_day_col = first_day_col <= col < first_day_col + n_days
            _style_data_cell(cell, status=val if is_day_col else None)
            if col in (1,) or is_day_col or col >= first_day_col + n_days:
                cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[row_idx].height = 18

    for col, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col)].width = w

    ws.freeze_panes = "J5"
    ws.auto_filter.ref = f"A{header_row}:{get_column_letter(len(headers))}{header_row + len(rows)}"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
