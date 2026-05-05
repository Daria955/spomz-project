import io
import zipfile
from fastapi import HTTPException


PDF_MAGIC = b"%PDF"
OLE_MAGIC = bytes.fromhex("D0CF11E0A1B11AE1")
ZIP_MAGIC = b"PK"


def validate_report_file_content(filename: str, content: bytes) -> None:
    lower = filename.lower()
    if lower.endswith('.pdf'):
        if not content.startswith(PDF_MAGIC):
            raise HTTPException(status_code=400, detail='Файл не похож на PDF')
        return

    if lower.endswith('.doc'):
        if not content.startswith(OLE_MAGIC):
            raise HTTPException(status_code=400, detail='Файл не похож на DOC')
        return

    if lower.endswith('.docx'):
        if not content.startswith(ZIP_MAGIC):
            raise HTTPException(status_code=400, detail='Файл не похож на DOCX')
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as zf:
                names = set(zf.namelist())
            if '[Content_Types].xml' not in names or 'word/document.xml' not in names:
                raise HTTPException(status_code=400, detail='Некорректная структура DOCX')
        except zipfile.BadZipFile as exc:
            raise HTTPException(status_code=400, detail='Повреждённый DOCX') from exc
        return

    raise HTTPException(status_code=400, detail='Неподдерживаемый тип файла')
