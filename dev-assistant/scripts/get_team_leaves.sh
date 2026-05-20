#!/bin/bash
# get_team_leaves.sh - Obtener ausencias/vacaciones de empleados en un periodo
# Usage: ./get_team_leaves.sh <employee_ids_json> <date_from> <date_to>
# Example: ./get_team_leaves.sh "[51,26,183]" 2026-02-01 2026-03-01
#
# Solo devuelve ausencias validadas (state = 'validate')
#
# NOTA: Recibe employee_ids directamente porque hr.leave no tiene campo team_id.
#       Primero obtener los employee_ids con get_team_employees.sh
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 3 ]]; then
    echo "Error: employee_ids_json, date_from, and date_to required" >&2
    echo "Usage: $0 <employee_ids_json> <date_from> <date_to>" >&2
    echo "Example: $0 \"[51,26,183]\" 2026-02-01 2026-03-01" >&2
    exit 1
fi

EMPLOYEE_IDS="$1"
DATE_FROM="$2"
DATE_TO="$3"

if [[ "$EMPLOYEE_IDS" == "[]" ]]; then
    echo "[]"
    exit 0
fi

# Buscar ausencias validadas de esos empleados que solapen con el periodo
DOMAIN="[[\"employee_id\", \"in\", ${EMPLOYEE_IDS}], [\"date_from\", \"<=\", \"${DATE_TO}\"], [\"date_to\", \">=\", \"${DATE_FROM}\"], [\"state\", \"=\", \"validate\"]]"

FIELDS='["employee_id", "date_from", "date_to", "number_of_days", "holiday_status_id"]'

# Usar odoo_search_all.sh para obtener TODOS los registros
"$SCRIPT_DIR/odoo_search_all.sh" "hr.leave" "$DOMAIN" "$FIELDS" "date_from asc"
