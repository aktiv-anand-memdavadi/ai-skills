#!/bin/bash
# get_team_timesheets.sh - Obtener partes de hora de un equipo en un periodo
# Usage: ./get_team_timesheets.sh <team_id> <date_from> <date_to>
# Example: ./get_team_timesheets.sh 33 2026-01-27 2026-02-02
#
# Solo incluye empleados del departamento de Desarrollo (department_id = 4)
# Excluye partes de vacaciones y festivos
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 3 ]]; then
    echo "Error: team_id, date_from, and date_to required" >&2
    echo "Usage: $0 <team_id> <date_from> <date_to>" >&2
    echo "Example: $0 33 2026-01-27 2026-02-02" >&2
    exit 1
fi

TEAM_ID="$1"
DATE_FROM="$2"
DATE_TO="$3"

# Paso 1: Obtener IDs de empleados del equipo (solo Desarrollo)
EMPLOYEES_JSON=$("$SCRIPT_DIR/get_team_employees.sh" "$TEAM_ID" 2>/dev/null)

# Extraer solo los IDs de empleados
EMPLOYEE_IDS=$(echo "$EMPLOYEES_JSON" | python3 -c "
import sys, json
data = json.load(sys.stdin)
ids = [str(e['id']) for e in data]
print('[' + ','.join(ids) + ']')
" 2>/dev/null || echo "[]")

if [[ "$EMPLOYEE_IDS" == "[]" ]]; then
    echo "[]"
    exit 0
fi

# Paso 2: Buscar partes de hora de esos empleados
DOMAIN="[[\"employee_id\", \"in\", ${EMPLOYEE_IDS}], [\"date\", \">=\", \"${DATE_FROM}\"], [\"date\", \"<=\", \"${DATE_TO}\"], [\"project_id\", \"!=\", false], [\"holiday_id\", \"=\", false], [\"global_leave_id\", \"=\", false]]"

FIELDS='["date", "employee_id", "project_id", "task_id", "unit_amount", "billable_unit_amount", "unbillable_unit_amount", "x_studio_bonus_unit_amount", "name"]'

# Usar odoo_search_all.sh para obtener TODOS los registros
"$SCRIPT_DIR/odoo_search_all.sh" "account.analytic.line" "$DOMAIN" "$FIELDS" "employee_id asc, date asc"
