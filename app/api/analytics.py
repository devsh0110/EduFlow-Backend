from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Interactive Analytics Panel - Project 3"])

@router.get("/dashboard")
def get_dashboard_summary(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return AnalyticsService.get_dashboard_summary(db)

@router.get("/charts")
def get_analytics_charts(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return AnalyticsService.get_analytics_charts(db)

@router.get("/export/markdown")
def export_markdown_report(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    summary = AnalyticsService.get_dashboard_summary(db)
    charts = AnalyticsService.get_analytics_charts(db)

    md_content = f"""# EduFlow Executive Analytics & Performance Report
Generated on: {summary}

## 1. Executive Summary Key Performance Indicators
- **Total Registered Students**: {summary['total_students']}
- **Total Teaching Staff**: {summary['total_teachers']}
- **Today's Attendance Rate**: {summary['today_attendance_pct']}%
- **Total Revenue Collected**: ₹{summary['total_collected_fees']:,.2f}
- **Pending Outstanding Dues**: ₹{summary['pending_fees']:,.2f}
- **Active Task Orchestration Workers**: {summary['active_tasks']}

## 2. Academic & Exam Performance Summary
"""
    for sub in charts['exam_performance']:
        md_content += f"- **{sub['subject']}**: Average Score: {sub['class_avg']}%, Pass Rate: {sub['pass_rate']}%\n"

    md_content += "\n## 3. Recommended Actions\n- Dispatch automated fee reminders to parents with pending dues.\n- Conduct review for subjects under 80% class average.\n"

    return Response(content=md_content, media_type="text/markdown", headers={
        "Content-Disposition": "attachment; filename=EduFlow_Analytics_Report.md"
    })
