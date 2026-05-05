from sqlalchemy import text
from sqlalchemy.orm import Session


def rebuild_equipment_dashboard_read(db: Session):
    db.execute(text("DELETE FROM equipment_dashboard_read"))
    db.execute(text("""
        INSERT INTO equipment_dashboard_read (
            equipment_id, equipment_number, equipment_model, equipment_type, equipment_status,
            active_request_count, last_request_status, last_request_description,
            assigned_master_name, assigned_task_status, sensor_summary, created_at, updated_at
        )
        SELECT
            e.id,
            e.number,
            e.model,
            e.equipment_type,
            e.status,
            COALESCE(SUM(CASE WHEN r.status <> 'Выполнена' THEN 1 ELSE 0 END), 0) AS active_request_count,
            MAX(r.status) AS last_request_status,
            MAX(r.description) AS last_request_description,
            MAX(u.full_name) AS assigned_master_name,
            MAX(t.status) AS assigned_task_status,
            'aggregated' AS sensor_summary,
            NOW(), NOW()
        FROM equipment e
        LEFT JOIN requests r ON r.equipment_id = e.id
        LEFT JOIN tasks t ON t.request_id = r.id
        LEFT JOIN users u ON u.id = t.master_id
        GROUP BY e.id, e.number, e.model, e.equipment_type, e.status
    """))
    db.commit()


def desktop_dashboard_query(db: Session):
    # raw SQL without ORM for CQRS read side
    result = db.execute(text("SELECT equipment_id, equipment_number, equipment_model, equipment_type, equipment_status, active_request_count, last_request_status, assigned_master_name, assigned_task_status, sensor_summary FROM equipment_dashboard_read ORDER BY equipment_number"))
    return [dict(row._mapping) for row in result]
