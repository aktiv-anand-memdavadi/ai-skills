---
name: odoo-database-upgrader
description: >
  Skill to migrate Odoo databases to a newer version using the official Odoo Upgrade Service
  (upgrade.odoo.com). Use when: migrating an Odoo database between versions, preparing a dump
  for submission, analyzing installed modules, diagnosing Upgrade Service errors, or validating
  the post-upgrade result. Supports v8.0–v19.0, CE and EE. Iterative process with accumulated
  SQL fixes.
version: 1.0.0
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, WebFetch, WebSearch, AskUserQuestion]
effort: high
model: opus
---

# Odoo Database Upgrader

## Agent Routing

| Phase | Model | Why |
|-------|-------|-----|
| Prepare dump / Submit | sonnet | Script execution, API calls |
| Analyze / Fix issues | **opus** | Diagnose failures, complex debugging |

## Referencias (leer segun la fase activa)

| Referencia | Cuando leer |
|---|---|
| `references/init.md` | FASE 0: credenciales, config, docker |
| `references/restore.md` | FASE 0.6: deteccion, restauracion, backup |
| `references/analysis.md` | FASE 1: SQL queries de analisis |
| `references/iterative.md` | FASE 2: polling, envio, fixes, logs |
| `references/upgrade-api.md` | CLI completo de upgrade.odoo.com |
| `references/common-upgrade-errors.md` | Diagnosticar errores del Upgrade Service |
| `references/pre-upgrade-checklist.md` | Checklist pre-envio |
| `references/validation.md` | FASE 3: docker-compose, odoo.conf, validacion |
| `references/post-upgrade-custom-fixes.md` | FASE 3.5.1: 14 patrones de deteccion |
| `references/custom-module-orchestration.md` | FASE 3.5: triage, delegacion, validacion |
| `references/fix-guidelines.md` | Reglas para crear fixes |
| `references/fixes/fix_vXX_to_vXX.sql` | Fixes SQL por transicion de version |

## Scripts (`python3 <SKILL_DIR>/scripts/<script>.py <subcomando>`, sin args = help)

| Script | Fase | Que hace |
|--------|------|----------|
| `init_config.py` | 0 | load/save/validate config, arrancar Docker |
| `restore_dump.py` | 0.6 | detect/restore/verify/backup/upload_dump/reset |
| `iterative.py` | 2 | apply_fixes, save_submission, update_history |
| `map_oca_repos.py` | 3 | mapear modulos OCA a repos |
| `generate_compose.py` | 3 | generar docker-compose.yml + odoo.conf |

---

## FASE 0: Inicializacion (OBLIGATORIA)
**Leer `references/init.md`.** Cargar credenciales → `logs/upgrade_credentials.json`. `upgrade_aim`: test|production. Preguntar pg_version → Docker `odoo-upgrade-analyzer-pg{ver}` puerto 5434.

## FASE 0.6: Restaurar dump
**Leer `references/restore.md`.** Detectar tipo (custom/cluster/plain) → restaurar → backup inmutable `backup/original.dump` (UNA VEZ) → crear carpetas backup/, dumps/, fixes/, logs/.

## FASE 1: Analisis Pre-Upgrade
**Leer `references/analysis.md`.** Version, edicion, tamano. Clasificar modulos (CORE|OCA|CUSTOM|OBSOLETO). Dependencias rotas, datos a limpiar, balance contable. Consultar `pre-upgrade-checklist.md`. **Analyze [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "pre-upgrade analysis") — invoke odoo-database-analyzer on the source database code. Output: migration complexity report.

## FASE 2: Proceso iterativo
**Leer `references/iterative.md`.** Ciclo: `reset_db` → `apply_known_fixes` → `apply project fixes` → `prepare_upload_dump` → `submit_via_cli` [BG] → DONE (→F3) o FAILED (→fix→repetir). Fixes en `references/fixes/` (auto-seleccion). Estado: TaskOutput(block=false) o `status -t <TOKEN>`.

## FASE 3: Validacion Post-Upgrade
**Leer `references/validation.md`.** Descargar `dumps/upgraded.zip` → restaurar → mapear OCA → configurar addons → generar docker-compose + odoo.conf → verificar version/modulos/balance. **Verify flows [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "verify flows") — invoke odoo-flow-tester on the upgraded instance. Output: flow test results.

## FASE 3.5: Migracion Modulos Custom
**Leer `references/custom-module-orchestration.md`.** Subfases: 3.5.1 Pre-scan (9 greps) → 3.5.2 Triage (CODE/STUDIO/SPLIT/UNINSTALL/SKIP) → 3.5.3-3.5.5 delegación por tipo. **El usuario asigna destino**, el skill propone pero no decide.

**3.5.3 CODE modules [SUBAGENT per module]:** Launch Agent(model: opus, description: "upgrade module {name}") — invoke the skill 'odoo-module-upgrader' on the module at {path}, from v{source} to v{target}. Return: migrated module + migration notes.

**3.5.4 STUDIO modules [SUBAGENT per module]:** Launch Agent(model: sonnet, description: "migrate studio {name}") — invoke the skill 'odoo-studio-migration' on the module at {path}, from v{source} to v{target}. Return: migration report + converted fields.

**3.5.5 Config via pilot** — Use odoo-pilot scripts inline (Bash) for UNINSTALL and config adjustments. No Agent() needed.

## Workflow
1. Prepare dump → 2. Submit to Upgrade Service → 3. Monitor → 4. Download → 5. Restore/test → 6. Fix per iteration

## GOTCHAS
1. **Upgrade Service requires exact version format** — "16.0" not "16" or "v16".
2. **Enterprise dumps need enterprise contract** — CE-only dumps fail on EE modules.
3. **Custom modules are SKIPPED by Upgrade Service** — only base/enterprise are migrated.
4. **Filestore is NOT included in SQL dumps** — upload separately or use filestore dump format.
5. **Each iteration resets** — you re-upload the ORIGINAL dump, not the previously upgraded one.

See common:references/shared/odoo-connection.md for connection pattern and common:references/shared/batch-limits.md for pagination.

## Delegates to

| Skill | Suite | When | Via |
|-------|-------|------|-----|
| odoo-database-analyzer | common | FASE 1: Pre-upgrade analysis | Subagent (sonnet) |
| odoo-flow-tester | common | FASE 3: Verify flows after upgrade | Subagent (sonnet) |
| odoo-module-upgrader | developer | FASE 3.5.3: CODE modules migration | Subagent (opus) |
| odoo-studio-migration | developer | FASE 3.5.4: STUDIO modules migration | Subagent (sonnet) |
| odoo-pilot | common | FASE 3.5.5: Config/uninstall | Bash inline |

## Consumed by

| Skill | Suite | For what |
|-------|-------|----------|
| odoo-migration-pitch | sales | Migration feasibility |
| migration-assistant | common | Database upgrade phase |

## Reglas globales

- **Nunca hardcodear** credenciales ni IDs de cliente
- **Siempre pg_dump -Fc** para enviar al Upgrade Service (no .sql, no -Fd)
- **backup/original.dump** es inmutable — nunca modificar
- **dumps/** solo tiene un fichero a la vez — borrar el anterior antes de generar
- **Fixes idempotentes** — seguros si se ejecutan varias veces
- **Docker por version PG** — contenedor `odoo-upgrade-analyzer-pg{version}`, reutilizar si existe
- **logs/upgrade_credentials.json** en .gitignore — nunca commitear
