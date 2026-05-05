from app.schemas.common import ORMModel


class ReportRead(ORMModel):
    id: int
    task_id: int
    report_type: str
    file_path: str
