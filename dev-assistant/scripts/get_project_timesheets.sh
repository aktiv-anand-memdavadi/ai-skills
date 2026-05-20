#!/bin/bash
# get_project_timesheets.sh - Obtener partes de hora de un proyecto en un periodo
# Usage: ./get_project_timesheets.sh <project_id> <date_from> <date_to>
# Example: ./get_project_timesheets.sh 997 2026-01-01 2026-01-31
#
# IMPORTANTE: Este script devuelve TODOS los partes del proyecto.
# El filtro por departamento de Desarrollo se debe aplicar después
# comparando employee_id con la lista de get_team_employees.sh
#
# Excluye automáticamente:
#   - holiday_id != false (partes de vacaciones)
#   - global_leave_id != false (partes de festivos)
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROJECT_ID="${1:-}"
DATE_FROM="${2:-}"
DATE_TO="${3:-}"

if [[ -z "$PROJECT_ID" ]] || [[ -z "$DATE_FROM" ]] || [[ -z "$DATE_TO" ]]; then
    echo "Usage: $0 <project_id> <date_from> <date_to>" >&2
    echo "Example: $0 997 2026-01-01 2026-01-31" >&2
    exit 1
fi

# Domain: project_id, date range, exclude holidays
DOMAIN="[[\"project_id\", \"=\", ${PROJECT_ID}], [\"date\", \">=\", \"${DATE_FROM}\"], [\"date\", \"<=\", \"${DATE_TO}\"], [\"holiday_id\", \"=\", false], [\"global_leave_id\", \"=\", false]]"

FIELDS='["id", "date", "employee_id", "task_id", "unit_amount", "billable_unit_amount", "unbillable_unit_amount", "x_studio_bonus_unit_amount", "name"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "account.analytic.line" "$DOMAIN" "$FIELDS" "date asc"
