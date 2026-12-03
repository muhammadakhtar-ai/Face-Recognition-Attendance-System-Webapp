"""
Excel generator for attendance exports.

Single shared workbook for the Attendance History download:
  - Title band: "VISORA • MONTHLY ATTENDANCE REGISTER"
  - Header row: Serial Number, Name, Father Name, Gender, Roll Number, Date,
    Level, Class / Semester, Section, Present, Absent, Leave
  - One row per student-day, with a per-day status cell (P / A / L / —), and P / A / L / % totals
    in a footer row, exactly as shown in the original monthly register.
"""

import io
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from monthly_register import build_monthly_register, is_leave

THEME = {
    "navy": "FF0F2A44",
    "navy_light": "FF1B3A5C",
    "teal": "FF0E7C7B",
    "gold": "FFF2C14E",
    "ink": "FF1A2027",
    "muted": "FF5B6B7A",
    "line": "FFD9DEE5",
    "row_alt": "FFF2F6FA",
    "white": "FFFFFFFF",
}

thin = Side(style="thin", color=THEME["line"])
thin_border = Border(left=thin, right=thin, top=thin, bottom=thin)


def _style_header_row(ws, row, ncols, fill_color=THEME["navy"]):
    for col in range(1, ncols + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = Font(name="Calibri", size=10, bold=True, color=THEME["white"])
        cell.fill = PatternFill("solid", fgColor=fill_color)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border


def _style_title_block(ws, title, subtitle, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    title_cell = ws.cell(row=1, column=1, value=title)
    title_cell.font = Font(name="Calibri", size=16, bold=True, color=THEME["white"])
    title_cell.fill = PatternFill("solid", fgColor=THEME["navy"])
    title_cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 34

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    sub_cell = ws.cell(row=2, column=1, value=subtitle)
    sub_cell.font = Font(name="Calibri", size=10, color="FFD7E3F0")
    sub_cell.fill = PatternFill("solid", fgColor=THEME["navy"])
    sub_cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[2].height = 20


def _class_or_semester(row):
    """Combined Class / Semester display value for a student row."""
    if row.get("education_level") == "BS" and row.get("semester"):
        return f"Semester {row['semester']}"
    return row.get("class_name") or "—"


def build_attendance_excel(rows):
    """rows: list of dicts with keys serial, name, father_name, gender,
    roll_number, date, education_level, class_name, section, semester,
    present, absent, leave (as built by _build_export_rows in main.py)."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = "1:3"
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    headers = ["Serial Number", "Name", "Father Name", "Gender", "Roll Number", "Date", "Level", "Class / Semester", "Section", "Present", "Absent", "Leave"]
    ncols = len(headers)
    _style_title_block(
        ws,
        "VISORA • MONTHLY ATTENDANCE REGISTER",
        "Attendance History  •  Visora AI Face Attendance Platform",
        ncols,
    )

    for col, h in enumerate(headers, start=1):
        ws.cell(row=3, column=col, value=h)
    _style_header_row(ws, 3, ncols)
    ws.row_dimensions[3].height = 22

    widths = [14, 30, 26, 10, 16, 14, 16, 16, 10, 12, 12, 12]
    for col, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col)].width = w

    for r, row in enumerate(rows, start=4):
        values = [
            row.get("serial", row.get("serial_number")),
            row["name"],
            row.get("father_name") or "—",
            row.get("gender") or "—",
            row["roll_number"],
            row["date"],
            row.get("education_level") or "—",
            _class_or_semester(row),
            row.get("section") or "—",
            row["present"],
            row["absent"],
            row["leave"],
        ]
        for col, val in enumerate(values, start=1):
            ws.cell(row=r, column=col, value=val)
        for col in range(1, ncols + 1):
            cell = ws.cell(row=r, column=col)
            cell.font = Font(name="Calibri", size=10, color=THEME["ink"])
            cell.border = thin_border
            cell.alignment = Alignment(
                horizontal="left" if col in (2, 3) else "center", vertical="center"
            )
            if r % 2 == 0:
                cell.fill = PatternFill("solid", fgColor=THEME["row_alt"])
        ws.row_dimensions[r].height = 18

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def build_monthly_register_excel(data):
    """Monthly register workbook: one row per student, one column per day,
    a per-day status cell (P / A / L / —), and P / A / L / % totals.
    `data` is the dict returned by build_monthly_register()."""
    students = data["students"]
    days = data["days"]
    month_label = data["month_label"]
    year = data["year"]
    month = data["month"]

    wb = Workbook()
    ws = wb.active
    ws.title = "Monthly Register"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = "1:4"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.freeze_panes = "I5"

    # Columns: S.No | Roll No | Student Name | Father Name | Gender | Level |
    # Class / Semester | Section | 1..N days | P | A | L | %
    n_fixed = 8
    ncols = n_fixed + len(days) + 4
    first_day_col = n_fixed + 1
    _style_title_block(
        ws,
        "VISORA • MONTHLY ATTENDANCE REGISTER",
        f"{month_label} {year}  •  Visora AI Face Attendance Platform",
        ncols,
    )

    # Row 3: grouped day header ("Days of the Month")
    ws.merge_cells(start_row=3, start_column=first_day_col, end_row=3, end_column=n_fixed + len(days))
    group = ws.cell(row=3, column=first_day_col, value="Days of the Month")
    group.font = Font(name="Calibri", size=10, bold=True, color=THEME["white"])
    group.fill = PatternFill("solid", fgColor=THEME["teal"])
    group.alignment = Alignment(horizontal="center", vertical="center")
    group.border = thin_border
    for col in range(1, ncols + 1):
        cell = ws.cell(row=3, column=col)
        if col < first_day_col or col > n_fixed + len(days):
            cell.fill = PatternFill("solid", fgColor=THEME["teal"])
        cell.border = thin_border
    ws.row_dimensions[3].height = 20

    # Row 4: column headers
    headers = ["S.No", "Roll No", "Student Name", "Father Name", "Gender", "Level", "Class / Semester", "Section"] + [str(d) for d in days] + ["P", "A", "L", "%"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=4, column=col, value=h)
    _style_header_row(ws, 4, ncols)
    ws.row_dimensions[4].height = 22

    # Column widths
    ws.column_dimensions["A"].width = 7
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 30
    ws.column_dimensions["D"].width = 26
    ws.column_dimensions["E"].width = 10
    ws.column_dimensions["F"].width = 16
    ws.column_dimensions["G"].width = 15
    ws.column_dimensions["H"].width = 10
    for idx, d in enumerate(days, start=first_day_col):
        ws.column_dimensions[get_column_letter(idx)].width = 4.5
    for idx, letter in enumerate(["P", "A", "L", "%"], start=first_day_col + len(days)):
        ws.column_dimensions[get_column_letter(idx)].width = 7

    status_fill = {
        "P": PatternFill("solid", fgColor="FFD9EDD9"),
        "A": PatternFill("solid", fgColor="FFFADBD8"),
        "L": PatternFill("solid", fgColor="FFFDEBD0"),
        "—": PatternFill("solid", fgColor="FFEDEFF2"),
    }
    status_font = {
        "P": Font(name="Calibri", size=10, bold=True, color="FF1E7A34"),
        "A": Font(name="Calibri", size=10, bold=True, color="FFB42318"),
        "L": Font(name="Calibri", size=10, bold=True, color="FF9A6A00"),
        "—": Font(name="Calibri", size=10, color=THEME["muted"]),
    }

    for r, stu in enumerate(students, start=5):
        identity = [
            stu["serial"],
            stu["roll_number"],
            stu["name"],
            stu.get("father_name") or "—",
            stu.get("gender") or "—",
            stu.get("education_level") or "—",
            _class_or_semester(stu),
            stu.get("section") or "—",
        ]
        for col, val in enumerate(identity, start=1):
            ws.cell(row=r, column=col, value=val)
        for col in range(1, n_fixed + 1):
            cell = ws.cell(row=r, column=col)
            cell.font = Font(name="Calibri", size=10, color=THEME["ink"])
            cell.border = thin_border
            cell.alignment = Alignment(
                horizontal="left" if col in (3, 4) else "center", vertical="center"
            )
            if r % 2 == 0:
                cell.fill = PatternFill("solid", fgColor=THEME["row_alt"])
        for idx, d in enumerate(days, start=first_day_col):
            mark = stu["marks"].get(d, "—")
            cell = ws.cell(row=r, column=idx, value=mark)
            cell.font = status_font[mark]
            cell.fill = status_fill[mark]
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")
        totals = stu["totals"]
        for offset, key in enumerate(["present", "absent", "leave", "percentage"]):
            cell = ws.cell(row=r, column=first_day_col + len(days) + offset, value=totals[key])
            cell.font = Font(name="Calibri", size=10, bold=True, color=THEME["ink"])
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")
            if r % 2 == 0:
                cell.fill = PatternFill("solid", fgColor=THEME["row_alt"])
        ws.row_dimensions[r].height = 18

    # Footer row: totals across all students
    footer_row = 5 + len(students)
    ws.merge_cells(
        start_row=footer_row, start_column=2, end_row=footer_row, end_column=n_fixed
    )
    total_label = ws.cell(row=footer_row, column=2, value="TOTAL")
    total_label.font = Font(name="Calibri", size=10, bold=True, color=THEME["white"])
    total_label.fill = PatternFill("solid", fgColor=THEME["navy"])
    total_label.alignment = Alignment(horizontal="center", vertical="center")
    total_label.border = thin_border
    for col in range(1, n_fixed + 1):
        cell = ws.cell(row=footer_row, column=col)
        cell.fill = PatternFill("solid", fgColor=THEME["navy"])
        cell.border = thin_border
    for idx, d in enumerate(days, start=first_day_col):
        cell = ws.cell(row=footer_row, column=idx, value=data["day_totals"].get(d, 0))
        cell.font = Font(name="Calibri", size=10, bold=True, color=THEME["white"])
        cell.fill = PatternFill("solid", fgColor=THEME["navy"])
        cell.border = thin_border
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for offset, key in enumerate(["present", "absent", "leave"]):
        cell = ws.cell(
            row=footer_row, column=first_day_col + len(days) + offset, value=data["totals"][key]
        )
        cell.font = Font(name="Calibri", size=10, bold=True, color=THEME["white"])
        cell.fill = PatternFill("solid", fgColor=THEME["navy"])
        cell.border = thin_border
        cell.alignment = Alignment(horizontal="center", vertical="center")
    pct_cell = ws.cell(
        row=footer_row, column=first_day_col + len(days) + 3, value=data["totals"]["percentage"]
    )
    pct_cell.font = Font(name="Calibri", size=10, bold=True, color=THEME["white"])
    pct_cell.fill = PatternFill("solid", fgColor=THEME["navy"])
    pct_cell.border = thin_border
    pct_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[footer_row].height = 20

    # Legend below the table
    legend_row = footer_row + 2
    ws.merge_cells(
        start_row=legend_row, start_column=1, end_row=legend_row, end_column=ncols
    )
    legend = ws.cell(
        row=legend_row,
        column=1,
        value="P  Present          A  Absent          L  Leave          —  Holiday / No Class",
    )
    legend.font = Font(name="Calibri", size=9, italic=True, color=THEME["muted"])
    legend.alignment = Alignment(horizontal="left", vertical="center")

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
