# Restauracion de dump y estrategia de backup/dumps

## Estructura de carpetas de trabajo

```
<workdir>/
+-- backup/original.dump     # Inmutable. Creado una vez tras verificar la BD.
+-- dumps/to_upload.dump     # Dump de trabajo. Se borra y regenera cada iteracion.
+-- fixes/                   # SQL fixes acumulados del proyecto (playbook)
+-- logs/
    +-- upgrade_credentials.json
    +-- iter_001/
    |   +-- submission.json
    |   +-- cli_output.log
    +-- history.json
```

## Scripts

```bash
# Detectar tipo de dump (single_custom | single_plain | cluster)
python3 <SKILL_DIR>/scripts/restore_dump.py detect /ruta/al/dump

# Restaurar (detecta tipo automaticamente)
python3 <SKILL_DIR>/scripts/restore_dump.py restore <db_name> /ruta/al/dump

# Verificar restauracion (modulos, usuarios, BDs extra)
python3 <SKILL_DIR>/scripts/restore_dump.py verify <db_name>

# Crear backup inmutable (una sola vez)
python3 <SKILL_DIR>/scripts/restore_dump.py backup <db_name>

# Generar dump para upload (borra anteriores)
python3 <SKILL_DIR>/scripts/restore_dump.py upload_dump <db_name>

# Reset BD desde backup (para nueva iteracion)
python3 <SKILL_DIR>/scripts/restore_dump.py reset <db_name>
```

## Tipos de dump

| Tipo | Creado con | Como restaurar |
|------|-----------|----------------|
| `single_custom` | `pg_dump -Fc` | `pg_restore -d <db>` |
| `single_plain`  | `pg_dump`     | `psql -d <db> < dump` |
| `cluster`       | `pg_dumpall`  | `psql -d postgres < dump` |

## Reglas clave

- `backup/original.dump` se crea UNA SOLA VEZ y nunca se modifica
- `dumps/to_upload.dump` se borra y regenera al inicio de cada iteracion
- Siempre usar `pg_dump -Fc` (formato custom binario) — ver upgrade-api.md
- El Upgrade Service devuelve un ZIP (dump.sql + filestore parcial) — ver upgrade-api.md
