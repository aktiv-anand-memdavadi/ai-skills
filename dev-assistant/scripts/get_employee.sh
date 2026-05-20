#!/bin/bash
# get_employee.sh - Buscar empleado en Odoo
# Usage: ./get_employee.sh [name|email]
# Example: ./get_employee.sh "David Gomez"
# Example: ./get_employee.sh david@indaws.es
#
# Si no se proporciona argumento, usa ODOO_CORPORATE_USER
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Default: search by current user email
SEARCH_VALUE="${1:-${ODOO_CORPORATE_USER:-}}"

if [[ -z "$SEARCH_VALUE" ]]; then
    echo "Error: No search value provided and ODOO_CORPORATE_USER not set" >&2
    echo "Usage: $0 [name|email]" >&2
    exit 1
fi

# Determine if search is by email or name
if [[ "$SEARCH_VALUE" == *"@"* ]]; then
    DOMAIN="[[\"user_id.login\", \"=\", \"${SEARCH_VALUE}\"]]"
else
    DOMAIN="[[\"name\", \"ilike\", \"${SEARCH_VALUE}\"]]"
fi

FIELDS='["id", "name", "department_id", "resource_calendar_id", "x_studio_team_id", "effective_hours_pct"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "hr.employee" "$DOMAIN" "$FIELDS" "name asc"
