from pathlib import Path
from sqlalchemy import select
from app.config.settings import get_settings
from app.database.session import AsyncSessionLocal
from app.models.entities import ApplicationRecord


async def export_applications_xlsx() -> Path:
    from openpyxl import Workbook

    settings = get_settings()
    settings.export_dir.mkdir(parents=True, exist_ok=True)
    target = settings.export_dir / "job_applications.xlsx"
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(ApplicationRecord).order_by(ApplicationRecord.created_at.desc()))).scalars().all()
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Applications"
    sheet.append(["Company", "Role", "URL", "Status", "Score", "Notes", "Created"])
    for row in rows:
        sheet.append([row.company, row.role, row.url, row.status, row.score, row.notes, str(row.created_at)])
    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = min(max(len(str(cell.value or "")) for cell in column) + 2, 60)
    workbook.save(target)
    return target
