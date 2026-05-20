#!/usr/bin/env python3
"""Restore, backup, and manage dumps for the upgrade process.

Usage:
    python3 restore_dump.py detect <dump_path>
    python3 restore_dump.py restore <db_name> <dump_path>
    python3 restore_dump.py verify <db_name>
    python3 restore_dump.py backup <db_name>
    python3 restore_dump.py upload_dump <db_name>
    python3 restore_dump.py reset <db_name>
"""
import os
import subprocess
import sys


def _get_container():
    """Read pg_version from config and return container name."""
    import json
    config_path = "logs/upgrade_credentials.json"
    if os.path.exists(config_path):
        with open(config_path) as f:
            cfg = json.load(f)
        pg = cfg.get("pg_version", 16)
        return f"odoo-upgrade-analyzer-pg{pg}"
    return "odoo-upgrade-analyzer-pg16"


CONTAINER = _get_container()


def docker(*args, stdin=None, binary=False):
    kw = {"capture_output": True}
    if binary:
        pass
    else:
        kw["text"] = True
    return subprocess.run(
        ["docker", "exec", "-i", CONTAINER] + list(args),
        stdin=stdin, **kw
    )


def detect_dump_type(db_path):
    with open(db_path, 'rb') as f:
        if f.read(5) == b'PGDMP':
            return 'single_custom'
    with open(db_path, 'r', errors='replace') as f:
        head = f.read(8192)
    markers = ['-- PostgreSQL database cluster dump', '\\connect ', 'CREATE DATABASE ', 'CREATE ROLE ']
    return 'cluster' if sum(1 for m in markers if m in head) >= 2 else 'single_plain'


def restore_dump(db_name, db_path):
    dump_type = detect_dump_type(db_path)
    print(f"Tipo de dump: {dump_type}")
    docker("dropdb", "-U", "odoo", "--if-exists", db_name)

    if dump_type == "cluster":
        print("Cluster dump — errores 'already exists' en roles son normales")
        with open(db_path, 'r') as f:
            r = docker("psql", "-U", "odoo", "-d", "postgres", "-q", "--no-psqlrc", stdin=f)
        real_errors = [l for l in r.stderr.splitlines()
                       if "ERROR" in l and "already exists" not in l]
        if real_errors:
            print(f"  {len(real_errors)} errores reales: {real_errors[:5]}")
    elif dump_type == "single_custom":
        docker("createdb", "-U", "odoo", db_name)
        with open(db_path, 'rb') as f:
            subprocess.run(
                ["docker", "exec", "-i", CONTAINER,
                 "pg_restore", "-U", "odoo", "-d", db_name, "--no-owner"],
                stdin=f, check=True
            )
    else:
        docker("createdb", "-U", "odoo", db_name)
        with open(db_path, 'r') as f:
            docker("psql", "-U", "odoo", "-d", db_name, "-q", stdin=f)
    print(f"Dump restaurado en '{db_name}'")


def verify_restore(db_name):
    def q(sql, db="postgres"):
        r = subprocess.run(
            ["docker", "exec", CONTAINER, "psql", "-U", "odoo", "-d", db, "-tAc", sql],
            capture_output=True, text=True
        )
        return r.stdout.strip()

    if '1' not in q(f"SELECT 1 FROM pg_database WHERE datname='{db_name}';"):
        print(f"ERROR: BD '{db_name}' no encontrada", file=sys.stderr)
        sys.exit(1)

    mods = q("SELECT count(*) FROM ir_module_module;", db_name)
    if int(mods or 0) == 0:
        print("ERROR: ir_module_module vacia", file=sys.stderr)
        sys.exit(1)

    users = q("SELECT count(*) FROM res_users;", db_name)
    partner = q("SELECT count(*) FROM res_partner;", db_name)
    print(f"BD '{db_name}' OK — modulos:{mods} usuarios:{users} partners:{partner}")

    all_dbs = q("SELECT datname FROM pg_database WHERE datistemplate=false ORDER BY datname;")
    dbs = all_dbs.splitlines()
    print(f"BDs en contenedor: {', '.join(dbs)}")

    extras = [d for d in dbs if d not in (db_name, "postgres")]
    for extra in extras:
        subprocess.run(
            ["docker", "exec", CONTAINER, "dropdb", "-U", "odoo", "--if-exists", extra],
            check=False
        )
        print(f"  Eliminada BD extra: {extra}")


def create_backup(db_name):
    os.makedirs("backup", exist_ok=True)
    path = "backup/original.dump"
    if os.path.exists(path):
        print(f"Backup ya existe ({os.path.getsize(path)/1e9:.2f} GB) — omitido")
        return path
    print("Generando backup original (pg_dump -Fc)...")
    with open(path, "wb") as f:
        subprocess.run(
            ["docker", "exec", CONTAINER, "pg_dump", "-U", "odoo", "-Fc", "-d", db_name],
            stdout=f, check=True
        )
    print(f"Backup: {os.path.getsize(path)/1e9:.2f} GB")
    return path


def prepare_upload_dump(db_name):
    os.makedirs("dumps", exist_ok=True)
    for f in os.listdir("dumps"):
        if f.endswith(".dump"):
            fpath = os.path.join("dumps", f)
            print(f"Eliminado dump anterior: {f} ({os.path.getsize(fpath)/1e9:.2f} GB)")
            os.remove(fpath)
    path = "dumps/to_upload.dump"
    with open(path, "wb") as f:
        subprocess.run(
            ["docker", "exec", CONTAINER, "pg_dump", "-U", "odoo", "-Fc", "-d", db_name],
            stdout=f, check=True
        )
    print(f"Dump listo: {os.path.getsize(path)/1e9:.2f} GB")
    return path


def reset_db_from_backup(db_name):
    subprocess.run(
        ["docker", "exec", CONTAINER, "dropdb", "-U", "odoo", "--if-exists", db_name],
        check=False
    )
    subprocess.run(
        ["docker", "exec", CONTAINER, "createdb", "-U", "odoo", db_name], check=True
    )
    with open("backup/original.dump", "rb") as f:
        subprocess.run(
            ["docker", "exec", "-i", CONTAINER,
             "pg_restore", "-U", "odoo", "-d", db_name, "--no-owner"],
            stdin=f, check=True
        )
    print(f"BD '{db_name}' restaurada desde backup")


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <detect|restore|verify|backup|upload_dump|reset> [args]", file=sys.stderr)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "detect":
        print(detect_dump_type(sys.argv[2]))
    elif cmd == "restore":
        restore_dump(sys.argv[2], sys.argv[3])
    elif cmd == "verify":
        verify_restore(sys.argv[2])
    elif cmd == "backup":
        create_backup(sys.argv[2])
    elif cmd == "upload_dump":
        prepare_upload_dump(sys.argv[2])
    elif cmd == "reset":
        reset_db_from_backup(sys.argv[2])
    else:
        print(f"Comando desconocido: {cmd}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
