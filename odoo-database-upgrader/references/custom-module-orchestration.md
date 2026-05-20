# FASE 3.5: Orquestacion de Migracion de Modulos Custom

Procedimiento detallado para migrar modulos custom tras el upgrade de BD.
Orquesta 3 skills especializadas bajo decision del usuario.

**Prerequisito:** Odoo corriendo desde FASE 3.4 con BD migrada restaurada.

**Skills involucradas:**

| Skill | Rol | Cuando se usa |
|-------|-----|---------------|
| `odoo-pilot` | Ojos y manos — conectar, upgrade, buscar, validar | Todo el proceso |
| `odoo-module-upgrader` | Migrar codigo fuente del modulo | Modulos CODE y parte codigo de SPLIT |
| `odoo-studio-migration` | Crear campos/vistas/acciones en Studio | Modulos STUDIO y parte Studio de SPLIT |

---

## 1. Pre-scan: Deteccion de patrones (3.5.1)

Ejecutar las 9 busquedas sobre `migrated_modules/` para generar un mapa de
issues por modulo. **No corregir nada aun** — solo detectar.

```bash
# 1. BLOCKING: _search() signature (v17+)
grep -rn "access_rights_uid" migrated_modules/ --include="*.py"

# 2. BLOCKING: params.get('action') devuelve string (v17+)
grep -rn "params.get.*action" migrated_modules/ --include="*.py"

# 3. CRITICAL: SQL reports con string concat (v17+)
grep -rn "def _select\|def _group_by\|def _from\|def _where" migrated_modules/ --include="*.py"

# 4. BLOCKING: tax_totals_json renombrado (v17+)
grep -rn "tax_totals_json" migrated_modules/ --include="*.py" --include="*.xml"

# 5. BLOCKING: <field t-field> en reports (v17+)
grep -rn '<field t-field' migrated_modules/ --include="*.xml"

# 6. WARNING: Bootstrap 3/4 classes (v17+)
grep -rn 'text-right\|text-left\|pull-right\|pull-left\|table-condensed\|ml-\|mr-\|pl-\|pr-' migrated_modules/ --include="*.xml"

# 7. BLOCKING: locale sin comillas (v17+)
grep -rn '== en_US\|== es_ES' migrated_modules/ --include="*.xml"

# 8. BLOCKING: website_id.name cambio a Char (v16+)
grep -rn 'website_id' migrated_modules/ --include="*.xml"

# 9. WARNING: address_layout duplicacion (v17+)
grep -rn 'address_layout' migrated_modules/ --include="*.xml"
```

**Resultado:** tabla de issues agrupados por modulo:

```
| Modulo                        | Issues | Severidad max |
|-------------------------------|--------|---------------|
| pharmactive_custom_reports    | 8      | CRITICAL      |
| crm_sale_sales_team_access    | 1      | BLOCKING      |
| sale_purchase_reports_ext     | 3      | CRITICAL      |
| ...                           | ...    | ...           |
```

Referencia completa de cada patron: `references/post-upgrade-custom-fixes.md`

---

## 2. Inventario y triage (3.5.2)

### 2.1 Analizar contenido de cada modulo

Para cada modulo en `migrated_modules/`, extraer:

```
| Modulo | Campos | Vistas | Logica Python | Reports QWeb | SQL Reports | Dependencias |
```

**Como analizar:**
- **Campos**: `grep -c "fields\." models/*.py` — contar definiciones de campo
- **Vistas**: `ls -1 views/*.xml` — listar vistas
- **Logica Python**: buscar `def ` en models/*.py excluyendo `_compute_`, `_onchange_`
  (metodos con logica de negocio real vs. campos computados simples)
- **Reports QWeb**: `ls -1 report/*.xml templates/*.xml` — templates de reportes
- **SQL Reports**: `grep -l "_table_query\|def _select" models/*.py`
- **Dependencias**: leer `depends` de `__manifest__.py`

### 2.2 Criterios de clasificacion

| Destino | Criterios |
|---------|-----------|
| **STUDIO** | Solo campos simples (Char, Integer, Selection, Boolean, Many2one), vistas form/tree sin logica, sin herencia de metodos Python, sin reports QWeb, sin SQL reports |
| **CODE** | Tiene reports QWeb, SQL reports (`_table_query`), overrides de metodos complejos (`_search`, `create`, `write`, `action_*`), constraints, herencia multiple |
| **SPLIT** | Tiene campos simples que pueden ir a Studio + logica/reports que necesitan codigo. Tipico: un modulo que añade 5 campos a `sale.order` + 1 report custom |
| **UNINSTALL** | Solo `pass` en metodos, vistas con XPath que no matchean, 0 registros usando sus campos custom, funcionalidad absorbida por core en version nueva |
| **SKIP** | Ningun issue detectado en pre-scan, codigo ya compatible |

### 2.3 Presentar al usuario

Usar `AskUserQuestion` con tabla completa. **El usuario decide cada modulo.**
Un modulo puede tener destino mixto (SPLIT), indicando que partes van a Studio
y que partes quedan en codigo.

Ejemplo de presentacion:

```markdown
## Triage de modulos custom (23 modulos detectados)

| # | Modulo | Contenido | Issues | Propuesta |
|---|--------|-----------|--------|-----------|
| 1 | crm_sale_team_access | 1 override _search | 1 BLOCKING | CODE |
| 2 | product_customer_code | 3 campos, 1 compute | 0 | STUDIO |
| 3 | pharmactive_reports | 5 reports QWeb, 2 SQL | 8 CRITICAL | CODE |
| 4 | sale_order_type_ext | solo pass, 0 registros | 0 | UNINSTALL |
| 5 | custom_sale_fields | 8 campos, 1 vista, 1 report | 3 WARNING | SPLIT |

¿Confirmas o quieres cambiar alguno?
```

### 2.4 Guardar decisiones

Persistir en `logs/triage.json`:

```json
{
  "triage_date": "2026-03-04T10:00:00",
  "version_from": "15.0",
  "version_to": "18.0",
  "modules": [
    {
      "name": "crm_sale_team_access",
      "decision": "CODE",
      "issues": ["access_rights_uid (BLOCKING)"],
      "status": "pending"
    },
    {
      "name": "custom_sale_fields",
      "decision": "SPLIT",
      "studio_parts": ["campos: x_custom_1, x_custom_2", "vista form simple"],
      "code_parts": ["report: sale_report_custom.xml"],
      "issues": ["Bootstrap classes (WARNING)"],
      "status": "pending"
    }
  ]
}
```

---

## 3. Migracion de codigo: skill `odoo-module-upgrader` (3.5.3)

### 3.1 Orden de ejecucion

1. Primero modulos sin dependencias cruzadas (pueden ir en paralelo)
2. Luego modulos que dependen de otros ya migrados
3. Leer `depends` de cada `__manifest__.py` para determinar orden

### 3.2 Invocacion del skill

Para cada modulo marcado CODE (o la parte codigo de SPLIT):

**Contexto a proporcionar al skill:**
- Path del modulo: `migrated_modules/<nombre_modulo>/`
- Version origen: `version_from` de la config
- Version destino: `version_to` de la config
- Issues detectados en pre-scan (seccion 1)

**Ejemplo de invocacion:**
```
Usar skill odoo-module-upgrader:
Migrar modulo "pharmactive_custom_reports" de v15 a v18.
Path: migrated_modules/pharmactive_custom_reports/
Issues detectados: tax_totals_json (BLOCKING), <field t-field> (BLOCKING),
Bootstrap classes (WARNING), SQL _select/_group_by (CRITICAL)
```

### 3.3 Que hace el skill

El skill `odoo-module-upgrader`:
1. Actualiza `__manifest__.py` (version, depends, assets)
2. Transforma vistas XML (tree→list, attrs→invisible, etc.)
3. Aplica cambios Python API (firmas de metodos, imports)
4. Migra reports QWeb (Bootstrap 5, tax_totals, layout_document_title)
5. Migra JS/OWL si aplica (RPC service, widget system)

Los 14 patrones de `post-upgrade-custom-fixes.md` son deteccion complementaria
que el skill ya cubre en sus propias referencias (`fixes/qweb_report_fixes.md`,
`patterns/common_patterns.md`).

### 3.4 Para modulos SPLIT

Cuando un modulo es SPLIT:
1. **Primero** migrar la parte codigo con `odoo-module-upgrader`
2. Eliminar del modulo los campos/vistas que iran a Studio
3. El modulo codigo queda reducido a solo logica/reports
4. **Despues** crear la parte Studio (seccion 4)

---

## 4. Migracion a Studio: skill `odoo-studio-migration` (3.5.4)

### 4.1 Prerequisitos

- Odoo corriendo (FASE 3.4)
- Autenticado via `odoo-pilot` (`auth.sh`)
- Modulos base de los que depende el modulo custom estan instalados

### 4.2 Invocacion del skill

**Contexto a proporcionar al skill:**
- URL y credenciales de Odoo (del docker-compose de FASE 3.4)
- Modulo origen: path al codigo del modulo que se esta reemplazando
- Que campos/vistas/acciones migrar

**Ejemplo:**
```
Usar skill odoo-studio-migration:
Migrar a Studio los campos y vistas simples de "product_customer_code".
Odoo en localhost:8069, BD pharmactive_v18, user admin.
Campos a crear: customer_code (Char), customer_name (Char) en product.product
Vistas: form heredada de product.product con los 2 campos
```

### 4.3 Orden estricto de creacion

El skill sigue este orden obligatorio:
1. Verificar modulos instalados
2. Crear modelos (`state='manual'`) si hay modelos nuevos
3. Registrar modelos en Studio
4. Crear campos Many2one primero
5. Crear campos basicos (Char, Integer, etc.)
6. Crear campos One2many
7. Crear Server Actions (logica)
8. Crear vistas (form, tree, search)
9. Fix button action IDs (numerico → XML ID)
10. Crear Automated Actions (triggers)
11. Crear menus

### 4.4 Para modulos SPLIT

El modulo custom (ya migrado en 3.5.3) coexiste con los campos Studio:
- Campos Studio usan prefijo `x_` (obligatorio)
- El modulo custom hereda el mismo modelo y solo añade metodos/constraints
- **No** duplicar campos: si un campo va a Studio, eliminarlo del modulo Python
- El modulo custom en `__manifest__.py` NO depende de Studio, solo de los
  modulos base (sale, account, etc.)

### 4.5 Verificacion de exportabilidad

Tras crear todo en Studio, verificar:
- Todos los elementos en `ir.model.data` con `studio=True`
- Todos con `module='studio_customization'`
- `noupdate=False` para que se actualicen

---

## 5. Validacion iterativa: skill `odoo-pilot` (3.5.5)

### 5.1 Ciclo de validacion por modulo

Tras migrar cada modulo (CODE, STUDIO o SPLIT), validar:

```
┌─ Upgrade modulo ─────────────────────────────┐
│  odoo-pilot: upgrade_module.sh <modulo>       │
│  o: docker compose exec odoo odoo -u <modulo> │
│  --stop-after-init -d <db_name>               │
└──────────────┬───────────────────────────────┘
               │
        ┌──────▼──────┐
        │ ¿Errores?   │
        └──┬──────┬───┘
       Si  │      │ No
           │      │
    ┌──────▼──┐   │    ┌─────────────────────────┐
    │ Leer    │   └───►│ Verificar datos:         │
    │ logs    │        │ search_records.sh <model> │
    │ Odoo    │        │ verificar conteos         │
    └────┬────┘        └───────────┬──────────────┘
         │                         │
    ┌────▼─────────┐        ┌──────▼──────┐
    │ Corregir     │        │ Marcar OK   │
    │ (volver a    │        │ en triage   │
    │ 3.5.3/3.5.4) │        │ .json       │
    └──────────────┘        └─────────────┘
```

### 5.2 Comandos de validacion

```bash
# Upgrade un modulo
docker compose exec odoo odoo -u <modulo> --stop-after-init -d <db_name>

# Leer ultimos logs
docker compose logs odoo --tail 200

# Verificar que ningun modulo quedo en estado roto
# (via odoo-pilot)
search_records.sh ir.module.module \
  '[["state","in",["to upgrade","to install","to remove"]]]' \
  '["name","state"]'

# Verificar registros de un modelo
search_records.sh <model> '[]' '["id"]' 1
# → confirma que el modelo es accesible

# Ejecutar un metodo para testear workflow
execute_method.sh sale.order action_confirm '[[<order_id>]]'
```

### 5.3 Patrones de error comunes en logs

| Error en log | Causa probable | Accion |
|--------------|---------------|--------|
| `KeyError: 'field_name'` | Campo eliminado o renombrado en version nueva | Actualizar codigo o crear campo Studio |
| `ValidationError` en constraint | Constraint incompatible con datos migrados | Revisar constraint o limpiar datos |
| `TypeError: _search() got unexpected keyword` | Pattern #1 no aplicado | Volver a odoo-module-upgrader |
| `ParseError` en QWeb template | XML invalido o XPath roto | Revisar template, posible reescritura |
| `OperationalError: column does not exist` | Campo existe en Python pero no en BD | Upgrade no aplico, verificar manifest |
| `AccessError` | ACL o record rules faltantes | Revisar security/ir.model.access.csv |

### 5.4 Criterios de "modulo validado"

Un modulo se marca como validado cuando:
- [x] `upgrade_module.sh` sin errores
- [x] Odoo arranca con el modulo sin warnings criticos
- [x] Los modelos del modulo son accesibles via `search_records.sh`
- [x] Vistas del modulo renderizan (verificar via navegador o pilot)
- [x] Para reports: generar PDF de al menos 1 registro

### 5.5 Validacion final (todos los modulos)

Cuando todos los modulos individuales estan OK:

```bash
# Upgrade all en batch
docker compose exec odoo odoo -u all --stop-after-init -d <db_name>

# Verificar balance contable (sin cambios vs FASE 3.4)
docker compose exec db psql -U odoo -d <db_name> -c \
  "SELECT round(sum(debit)-sum(credit),2) FROM account_move_line"

# Verificar conteos principales
docker compose exec db psql -U odoo -d <db_name> -c \
  "SELECT 'partners' as t, count(*) FROM res_partner
   UNION ALL SELECT 'products', count(*) FROM product_product
   UNION ALL SELECT 'invoices', count(*) FROM account_move
   UNION ALL SELECT 'sale_orders', count(*) FROM sale_order"

# Verificar HTTP 200
curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/web/login
```

---

## 6. Manejo de modulos SPLIT — detalle

### 6.1 Patron arquitectural

```
ANTES (v15): un modulo monolitico
  custom_sale/
  ├── models/sale_order.py    # 5 campos + 2 metodos override + 1 constraint
  ├── views/sale_order.xml    # form + tree heredadas
  └── report/sale_report.xml  # report QWeb custom

DESPUES (v18): Studio + modulo reducido

  Studio (via odoo-studio-migration):
  ├── x_custom_field_1 (Char) en sale.order
  ├── x_custom_field_2 (Many2one) en sale.order
  ├── x_custom_field_3 (Selection) en sale.order
  ├── vista form heredada con los 3 campos
  └── vista tree con columna x_custom_field_1

  custom_sale/ (reducido, migrado con odoo-module-upgrader):
  ├── models/sale_order.py    # solo 2 metodos override + 1 constraint
  └── report/sale_report.xml  # report QWeb migrado a v18
  (vistas de campos eliminadas — Studio las gestiona)
```

### 6.2 Reglas de coexistencia

1. **Campos Studio** usan prefijo `x_` — sin conflicto con campos del modulo
2. Si el modulo original tenia campos SIN prefijo `x_`, hay que decidir:
   - ¿El campo tiene datos en BD? → mantener en codigo (renombrarlo a `x_` requiere migracion de datos)
   - ¿El campo es nuevo o vacio? → crear como Studio (`x_`)
3. El modulo codigo **no debe** redefinir campos que ya estan en Studio
4. En `__manifest__.py` del modulo reducido, NO añadir dependencia a Studio

### 6.3 Migracion de datos para campos que pasan a Studio

Si un campo existente (ej: `custom_field` en `sale_order`) pasa a Studio (`x_custom_field`):

```sql
-- 1. Crear columna Studio (ya lo hace odoo-studio-migration)
-- 2. Copiar datos
UPDATE sale_order SET x_custom_field = custom_field;
-- 3. Verificar
SELECT count(*) FROM sale_order WHERE x_custom_field IS DISTINCT FROM custom_field;
-- 4. Eliminar campo del modulo Python (ya no lo define)
-- La columna original queda huerfana en BD (Odoo la ignora si no esta en el modelo)
```

---

## 7. Tracking del progreso

Actualizar `logs/triage.json` tras cada modulo:

```json
{
  "name": "pharmactive_custom_reports",
  "decision": "CODE",
  "status": "validated",
  "migrated_at": "2026-03-04T14:30:00",
  "issues_found": 8,
  "issues_fixed": 8,
  "notes": "SQL reports reescritos con SQL() objects, Bootstrap 5 aplicado"
}
```

Estados posibles: `pending` → `in_progress` → `validated` | `error` | `skipped`
