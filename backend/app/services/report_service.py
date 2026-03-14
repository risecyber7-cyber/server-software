import base64
import io
import json
from datetime import datetime, timezone

from fpdf import FPDF
from jinja2 import Template

from app.models.finding import Finding
from app.models.scan import Scan


REPORT_TEMPLATE = """
<html>
  <head>
    <meta charset=\"utf-8\" />
    <title>AegisScan Report</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 24px; }
      h1 { margin-bottom: 6px; }
      .meta { color: #444; margin-bottom: 14px; }
      table { width: 100%; border-collapse: collapse; }
      th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
      th { background: #f4f4f4; }
    </style>
  </head>
  <body>
    <h1>Scan Report</h1>
    <div class=\"meta\">Target: {{ target }} | Generated: {{ generated_at }}</div>
    <table>
      <thead>
        <tr>
          <th>Type</th><th>Endpoint</th><th>Severity</th><th>Confidence</th><th>Recommendation</th>
        </tr>
      </thead>
      <tbody>
      {% for f in findings %}
        <tr>
          <td>{{ f.finding_type }}</td>
          <td>{{ f.endpoint }}</td>
          <td>{{ f.severity }}</td>
          <td>{{ '%.2f'|format(f.confidence) }}</td>
          <td>{{ f.remediation or 'Review security controls' }}</td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
  </body>
</html>
"""


def build_report_payload(scan: Scan, findings: list[Finding]) -> tuple[str, str]:
    payload = {
        "scan_id": scan.id,
        "target": scan.target.domain,
        "status": scan.status,
        "started_at": scan.started_at.isoformat() if scan.started_at else None,
        "completed_at": scan.completed_at.isoformat() if scan.completed_at else None,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "findings": [
            {
                "type": f.finding_type,
                "endpoint": f.endpoint,
                "severity": f.severity,
                "confidence": f.confidence,
                "description": f.description,
                "evidence": f.evidence,
                "remediation": f.remediation,
            }
            for f in findings
        ],
    }

    html = Template(REPORT_TEMPLATE).render(
        target=scan.target.domain,
        findings=findings,
        generated_at=payload["generated_at"],
    )
    return json.dumps(payload, indent=2), html


def html_to_pdf_base64(html_content: str) -> str:
    pdf = FPDF(unit="pt", format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=36)
    pdf.set_font("Helvetica", size=10)

    text = (
        html_content.replace("<br>", "\n")
        .replace("<br/>", "\n")
        .replace("<br />", "\n")
        .replace("</p>", "\n")
        .replace("<li>", "- ")
        .replace("</li>", "\n")
    )

    import re

    plain = re.sub(r"<[^>]+>", "", text)
    for line in plain.splitlines():
        if line.strip():
            pdf.multi_cell(0, 14, line.strip())

    output = pdf.output(dest="S")
    data = output if isinstance(output, bytes) else output.encode("latin-1")
    return base64.b64encode(data).decode("utf-8")
