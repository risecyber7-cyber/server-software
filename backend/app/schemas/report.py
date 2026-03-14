from pydantic import BaseModel


class ReportResponse(BaseModel):
    scan_id: int
    json_content: str
    html_content: str
    pdf_base64: str
