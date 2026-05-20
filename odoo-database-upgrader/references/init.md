# Inicializacion: Credenciales, Configuracion y Docker

## Fichero de configuracion

`logs/upgrade_credentials.json` — vinculado al workdir actual.

```json
{
  "workdir": "/ruta/absoluta/al/proyecto",
  "contract": "M12345-67890",
  "email": "admin@empresa.com",
  "db_name": "nombre_bd",
  "db_path": "/ruta/al/dump/original.dump",
  "version_from": "10.0",
  "version_to": "18.0",
  "pg_version": 15,
  "upgrade_aim": "test"
}
```

## Scripts

```bash
# Cargar config existente (exit 1 si no existe o workdir cambio)
python3 <SKILL_DIR>/scripts/init_config.py load

# Guardar config nueva
python3 <SKILL_DIR>/scripts/init_config.py save '{"contract":"M12345","email":"a@b.com","pg_version":15,...}'

# Validar config (verifica db_name, dump, versiones, pg_version)
python3 <SKILL_DIR>/scripts/init_config.py validate

# Arrancar contenedor Docker (nombre segun pg_version)
python3 <SKILL_DIR>/scripts/init_config.py docker
```

## Preguntas AskUserQuestion (cuando config no existe o workdir cambio)

```
Pregunta 1: Numero de contrato Enterprise  (ej: M20102320384678)
Pregunta 2: Email asociado al contrato
Pregunta 3: Nombre de la BD en el contenedor  (ej: tecniman)  — solo [a-z0-9_]
Pregunta 4: Ruta absoluta al dump  (.dump / .sql / .gz)
Pregunta 5: Version actual de Odoo  (8.0 ... 17.0)
Pregunta 6: Version destino de Odoo  (solo versiones > version_from)
Pregunta 7: Version de PostgreSQL del dump origen  (ej: 12, 14, 15, 16)
Pregunta 8: Objetivo de la migracion  (test / production)  — default: test
```

### Valores de `upgrade_aim`

| Valor | Descripcion | Limite |
|-------|-------------|--------|
| `test` | Upgrade de prueba (default) | Ilimitados por contrato |
| `production` | Upgrade definitivo de produccion | 1 por contrato y BD |

**Default: `test`**. Solo cambiar a `production` cuando el proceso iterativo haya terminado
con exito y el usuario confirme que quiere hacer el envio definitivo.

Si la API devuelve INVALID_CONTRACT: borrar CONFIG_FILE y volver a preguntar.

## Contenedor Docker analyzer

El nombre del contenedor incluye la version de PostgreSQL:
`odoo-upgrade-analyzer-pg{pg_version}` (ej: `odoo-upgrade-analyzer-pg15`)

- Puerto fijo: **5434** (solo un analyzer activo a la vez)
- Si ya existe un contenedor para esa version de PG, se reutiliza
- Si hay otro analyzer activo con otra version de PG, se detiene primero
- El compose se genera automaticamente en `logs/analyzer-pg{version}-compose.yml`

## Comandos Docker utiles

```bash
# Sustituir {PG} por la version (ej: 15)
docker inspect -f '{{.State.Running}}' odoo-upgrade-analyzer-pg{PG}
docker start odoo-upgrade-analyzer-pg{PG}
docker exec -it odoo-upgrade-analyzer-pg{PG} psql -U odoo -d postgres
docker exec odoo-upgrade-analyzer-pg{PG} psql -U odoo -d postgres -c "\l"
docker stop odoo-upgrade-analyzer-pg{PG}
```

## Resumen de configuracion activa

Mostrar siempre tras cargar/guardar:

```
=== Proyecto configurado ===
Contrato  : M12345-67890 (admin@empresa.com)
Base datos: nombre_bd
Dump      : /ruta/dump (2.3 GB)
Migracion : 10.0 -> 18.0
Objetivo  : test
PostgreSQL: 15 (contenedor: odoo-upgrade-analyzer-pg15)
Workdir   : /ruta/proyecto
============================
```
