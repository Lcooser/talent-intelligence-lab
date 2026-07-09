from __future__ import annotations

import re
from dataclasses import dataclass


_ROLE_CODE_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]*$")

@dataclass(frozen=True, slots=True, kw_only=True)
class Role:
    """A business role from the corporate role catalog.
    This is intentionally a value object. It contains no database or file-system logic.
    """
    
    code: str
    title: str
    department: str
    job_family: str
    career_level: int | None = None
    
    def __post_init__(self) -> None:
        if not _ROLE_CODE_PATTERN.fullmatch(self.code):
            raise ValueError(
                "role code must use upper snake case, for example SYSTEMS_ANALYST_L1"
            )
            
        for field_name, value in (
            ("title", self.title),
            ("department", self.department),
            ("job_family", self.job_family),
        ):
            if not value.strip():
                raise ValueError(f"{field_name} must not be blank")
            
        if self.career_level is not None and not 1 <= self.career_level <= 10:
            raise ValueError("career_level must be between 1 and 10")