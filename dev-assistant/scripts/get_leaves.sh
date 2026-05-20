#!/bin/bash
# get_leaves.sh - Obtener ausencias/vacaciones de un empleado
# Usage: ./get_leaves.sh <employee_id> <date_from> <date_to>
# Example: ./get_leaves.sh 175 2026-01-01 2026-01-31
#
# Solo devuelve ausencias validadas (state = 'validate')
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 3 ]]; then
    echo "Error: employee_id, date_from, and date_to required" >&2
    echo "Usage: $0 <employee_id> <date_from> <date_to>" >&2
    exit 1
fi

EMPLOYEE_ID="$1"
DATE_FROM="$2"
DATE_TO="$3"

# Domain: employee, overlapping date range, validated
DOMAIN="[[\"employee_id\", \"=\", ${EMPLOYEE_ID}], [\"date_from\", \"<=\", \"${DATE_TO}\"], [\"date_to\", \">=\", \"${DATE_FROM}\"], [\"state\", \"=\", \"validate\"]]"

FIELDS='["date_from", "date_to", "number_of_days", "holiday_status_id"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "hr.leave" "$DOMAIN" "$FIELDS" "date_from asc"
