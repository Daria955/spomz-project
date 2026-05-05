from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.report import Report
from app.services.cqrs_service import desktop_dashboard_query, rebuild_equipment_dashboard_read
from app.services.user_service import list_users_by_role

router = APIRouter()


def _user_to_dict(user):
    return {
        "id": user.id,
        "full_name": user.full_name,
        "phone": user.phone,
        "email": user.email,
        "master_status": user.master_status,
    }


def _report_to_dict(report):
    return {
        "id": report.id,
        "task_id": report.task_id,
        "report_type": report.report_type,
        "file_path": report.file_path,
    }


@router.get('/dashboard')
def desktop_dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    # Возвращаем только JSON-словарь, а не SQLAlchemy-объекты.
    # Это убирает 500 после успешного логина в desktop-клиенте.
    rebuild_equipment_dashboard_read(db)
    masters = [_user_to_dict(user) for user in list_users_by_role(db, 'master')]
    reports = [_report_to_dict(report) for report in db.query(Report).all()]
    return {
        "equipment_rows": desktop_dashboard_query(db),
        "masters": masters,
        "reports": reports,
    }
