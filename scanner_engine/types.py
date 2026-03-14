from dataclasses import dataclass


@dataclass
class RawFinding:
    finding_type: str
    endpoint: str
    description: str
    evidence: str
    remediation: str
    indicator: float
    status_code: int
    response_length: int
