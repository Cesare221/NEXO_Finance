from __future__ import annotations

import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
INVENTORY_PATH = REPO_ROOT / "docs" / "LGPD_READINESS.md"

REQUIRED_FIELDS = {
    "CONTROLADOR_LEGAL_NAME",
    "CONTROLADOR_TAX_ID",
    "CONTROLADOR_ADDRESS_OR_JURISDICTION",
    "PRIVACY_CONTACT_CHANNEL",
    "DPO_OR_RESPONSIBLE_PERSON",
    "PRODUCTION_WEB_DOMAIN",
    "PRODUCTION_API_DOMAIN",
    "SUBPROCESSOR_DPA_APPROVALS",
    "GROQ_ZERO_DATA_RETENTION_PROOF",
    "INCIDENT_LEGAL_OWNER",
    "DATA_RETENTION_LEGAL_APPROVAL",
    "DSAR_OPERATIONAL_PROCESS_OWNER",
}

BLOCKING_STATUS = {
    "PENDENTE",
    "PENDENTE_DADO_REAL",
    "PENDENTE_DPA",
    "PENDENTE_DPA_ZDR",
    "PENDENTE_REVISAO",
}
READY_STATUS = {"OK", "APROVADO", "APROVADA", "PUBLICADO", "PUBLICADA", "NAO_APLICAVEL"}
BLOCKING_TERMS = ("PENDENTE", "DEFINIR", "A DEFINIR", "EXAMPLE", "NEXO.EXAMPLE", "[", "]", "<", ">")

PUBLIC_PLACEHOLDER_CHECKS = {
    "apps/web/app/privacidade/page.tsx": (
        "Antes da publicacao",
        "Antes da publicação",
        "responsavel pelo Nexo deve inserir",
        "responsável pelo Nexo deve inserir",
        "operador do servico",
        "operador do serviço",
    ),
    "docs/DATA_RETENTION.md": (
        "[definir email]",
        "[definir canal]",
    ),
}


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _parse_inventory_table(text: str) -> dict[str, dict[str, str]]:
    fields: dict[str, dict[str, str]] = {}

    for line in text.splitlines():
        if not line.startswith("|"):
            continue

        columns = [column.strip() for column in line.strip().strip("|").split("|")]
        if len(columns) < 3:
            continue

        field, status, value = columns[:3]
        if field in REQUIRED_FIELDS:
            fields[field] = {"status": status.upper(), "value": value}

    return fields


def _has_blocking_term(value: str) -> bool:
    upper_value = value.upper()
    return any(term in upper_value for term in BLOCKING_TERMS)


def check_readiness() -> tuple[str, list[dict[str, str]], list[str]]:
    checked_files = [str(INVENTORY_PATH.relative_to(REPO_ROOT))]
    missing: list[dict[str, str]] = []

    if not INVENTORY_PATH.exists():
        return "blocked", [{"field": "LGPD_READINESS", "reason": "docs/LGPD_READINESS.md nao existe"}], checked_files

    inventory = _parse_inventory_table(_read_text(INVENTORY_PATH))

    for field in sorted(REQUIRED_FIELDS):
        entry = inventory.get(field)
        if entry is None:
            missing.append({"field": field, "reason": "campo ausente do inventario"})
            continue

        status = entry["status"]
        value = entry["value"]
        if status in BLOCKING_STATUS:
            missing.append({"field": field, "reason": f"status bloqueante: {status}"})
            continue
        if status not in READY_STATUS:
            missing.append({"field": field, "reason": f"status nao reconhecido: {status}"})
            continue
        if _has_blocking_term(value):
            missing.append({"field": field, "reason": "valor contem placeholder ou marcador pendente"})

    for relative_path, markers in PUBLIC_PLACEHOLDER_CHECKS.items():
        path = REPO_ROOT / relative_path
        checked_files.append(relative_path)
        if not path.exists():
            missing.append({"field": relative_path, "reason": "arquivo esperado nao encontrado"})
            continue

        text = _read_text(path)
        for marker in markers:
            if marker in text:
                missing.append({"field": relative_path, "reason": f"placeholder publico encontrado: {marker}"})

    return ("ok" if not missing else "blocked"), missing, checked_files


def main() -> int:
    status, missing, checked_files = check_readiness()
    output = {
        "status": status,
        "checked_files": checked_files,
        "missing_count": len(missing),
        "missing": missing,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0 if status == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
