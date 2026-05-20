# FASE 3: Validacion Post-Upgrade — Docker Compose y Arranque Odoo

## Procedimiento completo

```
3.1  Restaurar dump.sql en analyzer -> consultar modulos OCA instalados
3.2  Mapear modulos OCA -> repos necesarios
3.3  Preguntar entorno destino y version de PostgreSQL
3.4  Preguntar rutas de addons al usuario (con defaults inteligentes)
3.5  Detectar puertos disponibles (5433, 8069, 8072)
3.6  Generar config/odoo.conf
3.7  Generar docker-compose.yml (mounts selectivos OCA, PG version dinamica)
3.8  Restaurar dump.sql en PG del compose
3.9  Arrancar Odoo
3.10 Validaciones SQL
3.11 Documentar en logs/history.json
```

---

## 1. Configuracion de rutas y entorno

### Fichero: `logs/validation_config.json`

```json
{
  "workdir": "/ruta/absoluta/proyecto",
  "version_to": "18.0",
  "edition": "EE",
  "target_environment": "odoo_sh",
  "pg_version": 16,
  "paths": {
    "ce": "/opt/odoo/odoo18",
    "enterprise": "/opt/odoo_enterprise/18",
    "oca_base": "/opt/OCA/v18",
    "indaws": "/opt/PROYECTS/indawsodoo/18",
    "custom": "./migrated_modules"
  },
  "oca_repos_needed": ["l10n-spain"],
  "ports": { "pg": 5433, "odoo": 8069, "longpoll": 8072 },
  "db_name_v18": "mydb_v18",
  "generated_at": "2026-03-03T10:00:00"
}
```

### Defaults de rutas por version

| Recurso | Patron | Ejemplo (18.0) |
|---------|--------|----------------|
| Docker Odoo | `indaws/odoo-slim:{version_to}` | `indaws/odoo-slim:18.0` |
| CE source | `/opt/odoo/odoo{major}` | `/opt/odoo/odoo18` |
| Enterprise | `/opt/odoo_enterprise/{major}` | `/opt/odoo_enterprise/18` |
| OCA | `/opt/OCA/v{major}` | `/opt/OCA/v18` |
| Indaws | `/opt/PROYECTS/indawsodoo/{major}` | `/opt/PROYECTS/indawsodoo/18` |

### Entorno destino y version de PostgreSQL

La version de PostgreSQL NO depende de la version de Odoo, sino del **entorno donde se desplegara la BD** tras la migracion. Preguntar siempre.

| Entorno | Clave config | PG default | Notas |
|---------|-------------|-----------|-------|
| Odoo.sh | `odoo_sh` | 16 | Version actual de Odoo.sh |
| Indaws Cloud | `indaws_cloud` | 15 | Infraestructura Indaws actual |
| Servidor cliente | `client_server` | Preguntar | No asumir — el cliente decide |
| Local / desarrollo | `local` | 16 | Default razonable para dev |

**IMPORTANTE:** estos defaults pueden quedar obsoletos. Siempre confirmar con el usuario.

### Pregunta al usuario (AskUserQuestion) — ANTES de rutas

```
FASE 3: Entorno destino y PostgreSQL

Donde se desplegara esta BD tras la migracion?

  1. Odoo.sh          (PostgreSQL 16 por defecto)
  2. Indaws Cloud     (PostgreSQL 15 por defecto)
  3. Servidor cliente  (indicar version de PostgreSQL)
  4. Local/desarrollo  (PostgreSQL 16 por defecto)

Indica el numero y, si quieres, la version de PostgreSQL.
Ejemplo: "1" o "3, PostgreSQL 14"
```

### Pregunta al usuario (AskUserQuestion) — Rutas

```
FASE 3: Configuracion de rutas de addons para Odoo {version_to}

Entorno: {target_environment} | PostgreSQL: {pg_version}

Defaults detectados:
  CE source  : /opt/odoo/odoo{major}
  Enterprise : /opt/odoo_enterprise/{major}
  OCA base   : /opt/OCA/v{major}
  Indaws     : /opt/PROYECTS/indawsodoo/{major}
  Custom     : ./migrated_modules

Confirma o indica las correctas. "none" para omitir Enterprise o Indaws.
```

**Validacion:** todas las rutas (excepto "none") deben existir como directorios.

---

## 2. Mapeo OCA: modulo -> repo

### SQL: obtener modulos OCA instalados

```sql
SELECT name FROM ir_module_module
WHERE state = 'installed'
  AND (author ILIKE '%OCA%' OR author ILIKE '%Tecnativa%' OR author ILIKE '%Akretion%')
ORDER BY name;
```

### Script: mapear modulos a repos

```bash
python3 <SKILL_DIR>/scripts/map_oca_repos.py /opt/OCA/v{major} <mod1> <mod2> ...
```

Salida JSON con `repos_needed` y `not_found`. Modulos no encontrados pueden estar absorbidos en core (v17+), renombrados o eliminados.

---

## 3. Generacion docker-compose.yml + odoo.conf

### Deteccion de puertos

```bash
ss -tlnp | grep -E ':(5433|8069|8072) '
```

Si ocupado: incrementar (+1) o preguntar al usuario.

### Script: generar ficheros

```bash
python3 <SKILL_DIR>/scripts/generate_compose.py logs/validation_config.json
```

Genera `docker-compose.yml` y `config/odoo.conf` en el workdir. La imagen de PG usa `postgres:{pg_version}` segun el entorno destino.

**Nota**: el entrypoint de `indaws/odoo-slim` escanea subdirs de `/home/odoo/addons/` y regenera `addons_path` automaticamente.

### SQL: detectar edicion (si no esta en config)

```sql
SELECT CASE WHEN EXISTS(
    SELECT 1 FROM ir_module_module WHERE name='web_enterprise' AND state='installed'
) THEN 'EE' ELSE 'CE' END AS edition;
```

---

## 4. Restauracion del dump y arranque

### Extraer dump.sql

```bash
[ ! -f upgraded/dump.sql ] && mkdir -p upgraded && unzip -o dumps/upgraded.zip dump.sql -d upgraded/
```

### Restaurar en PG del compose

```bash
docker compose up -d db
docker compose exec db pg_isready -U odoo
docker compose exec db createdb -U odoo <db_name_v18>
docker compose exec -T db psql -U odoo -d <db_name_v18> -q < upgraded/dump.sql
docker compose exec db psql -U odoo -d <db_name_v18> \
  -c "SELECT count(*) FROM ir_module_module WHERE state='installed'"
```

### Arrancar Odoo

```bash
docker compose up -d
docker compose logs -f odoo --tail 50
```

### Update de modulos custom (opcional)

```bash
docker compose run --rm odoo odoo-bin -u <module1>,<module2> --stop-after-init
```

---

## 5. Validaciones SQL post-arranque

Ejecutar contra PG del compose (puerto `ports.pg`):

```bash
PGHOST=localhost PGPORT=5433 PGUSER=odoo PGPASSWORD=odoo psql -d <db_name_v18>
```

### 5.1 Version

```sql
SELECT value FROM ir_config_parameter WHERE key = 'database.version';
```

### 5.2 Modulos pendientes (esperado: 0 filas)

```sql
SELECT name, state FROM ir_module_module
WHERE state IN ('to upgrade', 'to install', 'to remove') ORDER BY state, name;
```

### 5.3 Balance contable (esperado: 0.00)

```sql
SELECT round(sum(debit) - sum(credit), 2) AS desbalance FROM account_move_line;
```

### 5.4 Comparar recuentos con FASE 1

```sql
SELECT 'res_partner' AS modelo, count(*) FROM res_partner
UNION ALL SELECT 'product_template', count(*) FROM product_template
UNION ALL SELECT 'product_product', count(*) FROM product_product
UNION ALL SELECT 'sale_order', count(*) FROM sale_order
UNION ALL SELECT 'purchase_order', count(*) FROM purchase_order
UNION ALL SELECT 'account_move', count(*) FROM account_move
UNION ALL SELECT 'account_move_line', count(*) FROM account_move_line
UNION ALL SELECT 'stock_move', count(*) FROM stock_move
UNION ALL SELECT 'stock_picking', count(*) FROM stock_picking
ORDER BY modelo;
```

---

## 6. Estructura generada

```
<workdir>/
+-- docker-compose.yml
+-- config/odoo.conf
+-- upgraded/dump.sql
+-- migrated_modules/
+-- logs/validation_config.json
```

---

## Casos especiales

- **Modulo OCA no encontrado**: absorbido en core (v17+), renombrado, o eliminado. Reportar y continuar.
- **Directorio custom no existe**: `mkdir -p migrated_modules` (evita que Docker lo cree como root).
- **Conflicto de puertos**: `ss -tlnp | grep -E ':(5433|8069|8072)\s'` — preguntar o incrementar (+1).
- **Edicion no en credentials**: usar SQL de deteccion (seccion 3).
