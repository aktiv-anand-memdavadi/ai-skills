#!/bin/bash
# get_timesheets.sh - Obtener partes de hora de un empleado
# Usage: ./get_timesheets.sh <employee_id> <date_from> <date_to>
# Example: ./get_timesheets.sh 175 2026-01-01 2026-01-31
#
# Excluye automáticamente:
#   - Registros con holiday_id (vacaciones)
#   - Registros con global_leave_id (festivos)
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 3 ]]; then
    echo "Error: employee_id, date_from, and date_to required" >&2
    echo "Usage: $0 <employee_id> <date_from> <date_to>" >&2
    echo "Example: $0 175 2026-01-01 2026-01-31" >&2
    exit 1
fi

EMPLOYEE_ID="$1"
DATE_FROM="$2"
DATE_TO="$3"

# Domain: employee, date range, has project, no holidays
DOMAIN="[[\"employee_id\", \"=\", ${EMPLOYEE_ID}], [\"date\", \">=\", \"${DATE_FROM}\"], [\"date\", \"<=\", \"${DATE_TO}\"], [\"project_id\", \"!=\", false], [\"holiday_id\", \"=\", false], [\"global_leave_id\", \"=\", false]]"

FIELDS='["date", "project_id", "task_id", "unit_amount", "billable_unit_amount", "unbillable_unit_amount", "x_studio_bonus_unit_amount", "name"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "account.analytic.line" "$DOMAIN" "$FIELDS" "date asc"
