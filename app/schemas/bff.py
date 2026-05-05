from pydantic import BaseModel


class MobileDashboardResponse(BaseModel):
    equipment: list
    active_requests: list
    history_requests: list


class WebDashboardResponse(BaseModel):
    active_tasks: list
    task_history: list


class DesktopDashboardResponse(BaseModel):
    equipment_rows: list
    masters: list
    reports: list
