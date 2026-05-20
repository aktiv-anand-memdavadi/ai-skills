# Proceso Iterativo: Fixes, Envio y Polling

## Ciclo por iteracion

```
reset_db_from_backup()
        |
apply_known_fixes()     <- fixes del skill (references/fixes/)
        |
aplicar fixes proyecto  <- fixes/ del workdir (orden numerico)
        |
prepare_upload_dump()   <- borra anterior, genera nuevo
        |
submit_via_cli()        <- lanza el CLI en background, guarda token
        |
    DONE (exit 0) -> upgraded.zip -> FIN
    FAILED (exit != 0) -> save_error_log() -> nuevo fix -> repetir
```

## Scripts

```bash
# Aplicar fixes conocidos del skill (seleccion automatica por rango de version)
python3 <SKILL_DIR>/scripts/iterative.py apply_fixes <db_name> <version_from> <version_to>

# Guardar info de envio
python3 <SKILL_DIR>/scripts/iterative.py save_submission <iter_dir> '<config_json>' <dump_path>

# Actualizar historial
python3 <SKILL_DIR>/scripts/iterative.py update_history <iter_num> <state> <duration_min> [error_summary]
```

## Envio al Upgrade Service via CLI

> **IMPORTANTE**: Todo se gestiona via el script CLI de `https://upgrade.odoo.com/upgrade`.
> Ver `references/upgrade-api.md` para documentacion completa del CLI.

### Comando de envio

```bash
# <UPGRADE_AIM> = valor de upgrade_aim en config (test | production)
python3 <(curl -s https://upgrade.odoo.com/upgrade) <UPGRADE_AIM> \
  -i dumps/to_upload.dump \
  -c <CONTRACT> \
  -t <TARGET_VERSION> \
  -x
```

**Flags clave:**
- `-i` dump pre-generado (pg_dump -Fc)
- `-c` contrato Enterprise
- `-t` version destino
- `-x` / `--no-restore` descargar ZIP sin restaurar (SIEMPRE usar)

### Lanzamiento en background

```bash
# Bash tool con run_in_background=True
cd /ruta/al/workdir && \
python3 <(curl -s https://upgrade.odoo.com/upgrade) ${UPGRADE_AIM} \
  -i dumps/to_upload.dump \
  -c M12345-67890 \
  -t 18.0 \
  -x 2>&1
```

El script es sincrono: sube, espera, descarga. No hay polling manual.
Guardar output completo en `logs/iter_NNN/cli_output.log`.

### Extraer token del output

El token aparece en stdout y en `upgrade.log`. Formato:
```
Token: <token_string>
Server: euX.upgrade.odoo.com
```

## Consulta de estado bajo demanda

Frases que activan: "como va?", "estado", "ha terminado?", "check status"

- **CLI en background**: verificar TaskOutput (block=false)
- **CLI ya termino**: usar token guardado:

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) status -t <TOKEN>
python3 <(curl -s https://upgrade.odoo.com/upgrade) log -t <TOKEN>
```

## Gestion del upgraded.zip

Mover a `dumps/upgraded.zip`:
```bash
mv upgraded.zip dumps/upgraded.zip 2>/dev/null || find . -name "upgraded.zip" -maxdepth 2
```

Contenido: `dump.sql` (SQL plano) + `filestore/` (parcial).

## Nuevo fix al catalogo del skill

Cabecera obligatoria:
```sql
-- FIX-NNN: Descripcion breve
-- Categoria: GENERIC | OCA-CONDITIONAL (<modulo>)
-- Error    : mensaje exacto del Upgrade Service
-- Script   : script interno de Odoo que falla
-- Causa    : explicacion tecnica
-- Condicion: siempre | si modulo X instalado
-- Fuente   : proyecto, version, anno
```

## Limpiar datos en la plataforma (opcional)

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) wipe -t <TOKEN> -c <CONTRACT> -y
```

**Accion destructiva** — elimina TODOS los dumps de TODAS las peticiones del contrato.
