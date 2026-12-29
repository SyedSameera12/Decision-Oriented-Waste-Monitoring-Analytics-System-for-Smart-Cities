"""
SENTINEL — Reports API Routes
Mission report generation.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from db.models import MissionReport
from api.schemas.tracking import ReportRequest
from uuid import uuid4, UUID

router = APIRouter()

@router.post("/generate")
async def generate_report(request: ReportRequest, db: AsyncSession = Depends(get_db)):
    report_id = uuid4()
    report = MissionReport(id=report_id, title=request.title,
        session_start=request.session_start, session_end=request.session_end,
        report_data={"include_detections": request.include_detections},
        generated_by=request.generated_by, classification=request.classification)
    db.add(report)
    await db.flush()
    return {"report_id": str(report_id), "status": "generating", "title": request.title}

@router.get("/")
async def list_reports(limit: int = 20, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(MissionReport).order_by(MissionReport.created_at.desc()).limit(limit))
    reports = result.scalars().all()
    return [{"id": str(r.id), "title": r.title, "classification": r.classification,
             "created_at": r.created_at.isoformat() if r.created_at else None} for r in reports]

@router.get("/{report_id}")
async def get_report(report_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(MissionReport).where(MissionReport.id == report_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return {"id": str(report.id), "title": report.title, "report_data": report.report_data,
            "classification": report.classification}
