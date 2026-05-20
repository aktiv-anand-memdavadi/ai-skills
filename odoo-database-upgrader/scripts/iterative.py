#!/usr/bin/env python3
"""Iterative upgrade process: apply fixes, track history.

Usage:
    python3 iterative.py apply_fixes <db_name> <version_from> <version_to>
    python3 iterative.py save_submission <iter_dir> <config_json> <dump_path>
    python3 iterative.py update_history <iter_num> <state> <duration_min> [error_summary]
"""
import json
import os
import subprocess
import sys
from datetime import datetime


def _get_container():
    """Read pg_version from config and return container name."""
    config_path = "logs/upgrade_credentials.json"
    if os.path.exists(config_path):
        with open(config_path) as f:
            cfg = json.load(f)
        pg = cfg.get("pg_version", 16)
        return f"odoo-upgrade-analyzer-pg{pg}"
    return "odoo-upgrade-analyzer-pg16"


CONTAINER = _get_container()


def get_applicable_fixes(version_from, version_to):
    """Select fix_vXX_to_vXX.sql files whose range falls within the active jump."""
    from packaging.version import Version

    fixes_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "fixes")
    applicable = []
    if not os.path.exists(fixes_dir):
        return applicable
    for fname in sorted(os.listdir(fixes_dir)):
        if not (fname.startswith("fix_v") and fname.endswith(".sql")):
            continue
        try:
            parts = fname.replace("fix_v", "").replace(".sql", "").split("_to_v")
            f_from = Version(parts[0].replace("_", "."))
            f_to = Version(parts[1].replace("_", "."))
        except Exception:
            continue
        if f_from >= Version(version_from) and f_to <= Version(version_to):
            applicable.append(os.path.join(fixes_dir, fname))
    return applicable


def apply_known_fixes(db_name, version_from, version_to):
    fixes = get_applicable_fixes(version_from, version_to)
    if not fixes:
        print("No hay fixes conocidos para este rango de version")
        return
    print(f"Aplicando {len(fixes)} fix(es) del skill:")
    for fix_path in fixes:
        print(f"  -> {os.path.basename(fix_path)}")
        with open(fix_path) as f:
            subprocess.run(
                ["docker", "exec", "-i", CONTAINER,
                 "psql", "-U", "odoo", "-d", db_name, "-q"],
                stdin=f, check=True
            )
    print("Fixes del skill aplicados")


def save_submission_info(iter_dir, config_json, upload_path):
    os.makedirs(iter_dir, exist_ok=True)
    config = json.loads(config_json)
    size_gb = os.path.getsize(upload_path) / 1e9
    info = {
        "submitted": datetime.now().isoformat(),
        "size_gb": round(size_gb, 2),
        "contract": config["contract"],
        "target": config["version_to"],
        "dump_path": upload_path,
    }
    path = os.path.join(iter_dir, "submission.json")
    with open(path, "w") as f:
        json.dump(info, f, indent=2)
    print(f"Submission info guardada en {path}")


def update_history(iteration_num, state, duration_min, error_summary=None):
    path = "logs/history.json"
    history = json.load(open(path)) if os.path.exists(path) else []
    history.append({
        "iteration": int(iteration_num),
        "state": state,
        "timestamp": datetime.now().isoformat(),
        "duration_min": float(duration_min),
        "error_summary": error_summary,
    })
    os.makedirs("logs", exist_ok=True)
    with open(path, "w") as f:
        json.dump(history, f, indent=2)
    print(f"Historial actualizado: iteracion {iteration_num} = {state}")


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <apply_fixes|save_submission|update_history> [args]", file=sys.stderr)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "apply_fixes":
        apply_known_fixes(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "save_submission":
        save_submission_info(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "update_history":
        error = sys.argv[5] if len(sys.argv) > 5 else None
        update_history(sys.argv[2], sys.argv[3], sys.argv[4], error)
    else:
        print(f"Comando desconocido: {cmd}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
