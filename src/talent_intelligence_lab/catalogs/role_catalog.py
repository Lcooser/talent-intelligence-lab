from __future__ import annotations

import tomllib
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from talent_intelligence.domain.role import Role


class RoleCatalog:
    """Immutable catalog of corporate roles."""

    def __init__(self, roles: Iterable[Role]) -> None:
        role_tuple = tuple(roles)
        roles_by_code = {role.code: role for role in role_tuple}

        if len(roles_by_code) != len(role_tuple):
            raise ValueError("role catalog contains duplicate codes")

        self._roles = role_tuple
        self._roles_by_code = roles_by_code

    @classmethod
    def from_toml(cls, path: Path) -> RoleCatalog:
        with path.open("rb") as file:
            payload = tomllib.load(file)

        raw_roles = payload.get("roles")
        if not isinstance(raw_roles, list):
            raise ValueError("role catalog must contain a [[roles]] list")

        return cls(_parse_role(item) for item in raw_roles)

    def all(self) -> tuple[Role, ...]:
        return self._roles

    def by_code(self, code: str) -> Role:
        try:
            return self._roles_by_code[code]
        except KeyError as error:
            raise KeyError(f"unknown role code: {code}") from error

    def by_department(self, department: str) -> tuple[Role, ...]:
        normalized = department.casefold()
        return tuple(role for role in self._roles if role.department.casefold() == normalized)


def _parse_role(raw_role: Any) -> Role:
    if not isinstance(raw_role, dict):
        raise ValueError("each role entry must be a TOML table")

    required_fields = ("code", "title", "department", "job_family")
    missing_fields = [field for field in required_fields if field not in raw_role]

    if missing_fields:
        raise ValueError(f"role is missing fields: {', '.join(missing_fields)}")

    career_level = raw_role.get("career_level")
    if career_level is not None and not isinstance(career_level, int):
        raise ValueError("career_level must be an integer when provided")

    return Role(
        code=str(raw_role["code"]),
        title=str(raw_role["title"]),
        department=str(raw_role["department"]),
        job_family=str(raw_role["job_family"]),
        career_level=career_level,
    )
