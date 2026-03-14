import asyncio
from datetime import datetime, timezone

from celery import shared_task

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.finding import Finding
from app.models.report import Report
from app.models.scan import Scan
from app.services.ai_service import risk_classifier
from app.services.report_service import build_report_payload
from scanner_engine.engine import run_scan
from workers.celery_app import celery_app


settings = get_settings()


@celery_app.task(name="workers.tasks.run_scan_task", bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def run_scan_task(self, scan_id: int) -> None:
    db = SessionLocal()
    try:
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if not scan:
            return

        if scan.status == "cancelled":
            return

        scan.status = "running"
        scan.started_at = datetime.now(timezone.utc)
        db.commit()

        target_url = f"https://{scan.target.domain}"
        raw_findings = asyncio.run(
            run_scan(
                target_url=target_url,
                timeout_seconds=settings.scan_request_timeout_seconds,
                max_pages=settings.scan_max_pages,
                concurrency=settings.scan_concurrency,
            )
        )

        for item in raw_findings:
            severity, confidence = risk_classifier.predict(
                item["finding_type"],
                item.get("status_code", 0),
                item.get("response_length", 0),
                item.get("indicator", 0.5),
            )
            finding = Finding(
                scan_id=scan.id,
                finding_type=item["finding_type"],
                endpoint=item["endpoint"],
                severity=severity,
                confidence=confidence,
                description=item["description"],
                evidence=item.get("evidence"),
                remediation=item.get("remediation"),
            )
            db.add(finding)

        db.commit()

        findings = db.query(Finding).filter(Finding.scan_id == scan.id).all()
        json_report, html_report = build_report_payload(scan, findings)

        existing_report = db.query(Report).filter(Report.scan_id == scan.id).first()
        if existing_report:
            existing_report.json_content = json_report
            existing_report.html_content = html_report
        else:
            db.add(Report(scan_id=scan.id, json_content=json_report, html_content=html_report))

        scan.status = "completed"
        scan.completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        db.rollback()
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if scan:
            scan.status = "failed"
            scan.error_message = str(exc)
            scan.completed_at = datetime.now(timezone.utc)
            db.commit()
        raise
    finally:
        db.close()
