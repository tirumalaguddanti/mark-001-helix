from dataclasses import dataclass, field

@dataclass
class ValidationIssue:
    record_number: int
    errors: list[str]

@dataclass
class ValidationResult:
    file_name: str

    total_records: int = 0
    valid_records: int = 0
    invalid_records: int = 0

    validation_status: str = "NOT_RUN"
    validation_errors: list[ValidationIssue] = field(default_factory=list)