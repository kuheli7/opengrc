import re
from io import BytesIO

from docx import Document
from docx.enum.section import WD_ORIENT
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from .tables import all_tables

# Characters that Word and Excel files cannot hold
NOT_ALLOWED = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def clean(value):
    return NOT_ALLOWED.sub("", value) if isinstance(value, str) else value


def excel(user, project):
    """One sheet for each table."""
    book = Workbook()
    book.remove(book.active)
    for table in all_tables(user, project).values():
        sheet = book.create_sheet(re.sub(r"[\[\]:*?/\\']", " ", clean(table.title))[:31])
        for row in [table.headings, *table.rows]:
            sheet.append([None] * len(row))
            for cell, value in zip(sheet[sheet.max_row], row, strict=True):
                cell.value = clean(value)
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(value, str):
                    # Text that starts with "=" must stay text, not become a formula.
                    cell.data_type = "s"
        for cell in sheet[1]:
            cell.font = Font(bold=True)
            sheet.column_dimensions[cell.column_letter].width = 28
        sheet.freeze_panes = "A2"
    return _bytes(book)


def word(user, project):
    """The audit report."""
    tables = all_tables(user, project)
    label = project.settings.labels
    report = Document()
    page = report.sections[0]
    page.orientation = WD_ORIENT.LANDSCAPE
    page.page_width, page.page_height = page.page_height, page.page_width

    report.add_heading(clean(project.name), 0)
    details = {
        label["project"].one + " type": project.type_name,
        "Status": project.get_status_display(),
        "Dates": " to ".join(str(d) for d in (project.start_date, project.end_date) if d),
    }
    for field in project.settings.custom_fields:
        if field.applies_to == "project":
            details[field.label] = project.custom.get(field.key)
    _facts(report, details)
    if project.description:
        report.add_paragraph(clean(project.description))

    summary = {
        "Overview": project.summary_overview,
        f"Main {label['issue'].many.lower()}": project.summary_main_issues,
        "Next steps": project.summary_next_steps,
    }
    if any(text.strip() for text in summary.values()):
        report.add_heading("Summary", 1)
    for title, text in summary.items():
        if text.strip():
            report.add_heading(clean(title), 2)
            for paragraph in clean(text).split("\n"):
                if paragraph.strip():
                    report.add_paragraph(paragraph.strip())

    report.add_heading(clean(label["objective"].many), 1)
    for objective in project.objectives.all():
        report.add_paragraph(clean(objective.title), style="List Bullet")

    for name in ("matrix", "tests"):
        _table(report, tables[name])

    issues = tables["issues"]
    report.add_heading(clean(issues.title), 1)
    if not issues.rows:
        report.add_paragraph("None")
    for ref, title, *values in issues.rows:
        report.add_heading(clean(f"{ref} {title}"), 2)
        _facts(report, dict(zip(issues.headings[2:], values, strict=True)))

    _table(report, tables["actions"])
    return _bytes(report)


def _facts(report, facts):
    for name, value in facts.items():
        if value not in (None, ""):
            line = report.add_paragraph()
            line.add_run(clean(f"{name}: ")).bold = True
            line.add_run(clean(str(value)))


def _table(report, table):
    report.add_heading(clean(table.title), 1)
    if not table.rows:
        report.add_paragraph("None")
        return
    grid = report.add_table(rows=0, cols=len(table.headings), style="Table Grid")
    for number, row in enumerate([table.headings, *table.rows]):
        for cell, value in zip(grid.add_row().cells, row, strict=True):
            run = cell.paragraphs[0].add_run("" if value is None else clean(str(value)))
            run.bold = number == 0


def _bytes(document):
    file = BytesIO()
    document.save(file)
    return file.getvalue()
