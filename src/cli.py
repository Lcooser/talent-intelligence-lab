from __future__ import annotations

import argparse
import os
from pathlib import Path

from talent_intelligence.catalogs.role_catalog import RoleCatalog

_DEFAULT_CATALOG_PATH = Path("config/catalogs/roles.toml")


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "roles":
        _list_roles(department=args.department)
        return

    if args.command == "doctor":
        _run_doctor()
        return

    parser.error("unknown command")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="talent-lab",
        description="Talent Intelligence Lab developer tools.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    roles_parser = subparsers.add_parser("roles", help="List configured business roles.")
    roles_parser.add_argument(
        "--department",
        help="Filter by exact department name, ignoring case.",
    )

    subparsers.add_parser("doctor", help="Validate the local project configuration.")
    return parser


def _catalog_path() -> Path:
    configured_path = os.getenv("TALENT_LAB_ROLES_CATALOG")
    return Path(configured_path) if configured_path else _DEFAULT_CATALOG_PATH


def _load_catalog() -> RoleCatalog:
    return RoleCatalog.from_toml(_catalog_path())


def _list_roles(*, department: str | None) -> None:
    catalog = _load_catalog()
    roles = catalog.by_department(department) if department else catalog.all()

    if not roles:
        print("No roles found.")
        return

    for role in roles:
        level = f" | level={role.career_level}" if role.career_level is not None else ""
        print(
            f"{role.code:<24} | {role.title:<30} | "
            f"{role.department:<25} | {role.job_family}{level}"
        )


def _run_doctor() -> None:
    catalog_path = _catalog_path()
    catalog = _load_catalog()

    print("Talent Intelligence Lab: OK")
    print(f"Role catalog: {catalog_path}")
    print(f"Configured roles: {len(catalog.all())}")
