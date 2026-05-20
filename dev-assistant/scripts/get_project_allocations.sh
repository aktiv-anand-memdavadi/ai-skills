#!/bin/bash
# get_project_allocations.sh - Obtener horas asignadas por proyecto
# Usage: ./get_project_allocations.sh <project_ids_json>
# Example: ./get_project_allocations.sh "[925,997,1033]"
#
# Busca líneas de asignación con:
#   - department_id = 4 (Desarrollo)
#   - department_id = false (global)
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]]; then
    echo "Error: project_ids required" >&2
    echo "Usage: $0 <project_ids_json>" >&2
    echo "Example: $0 '[925,997,1033]'" >&2
    exit 1
fi

PROJECT_IDS="$1"

# Domain: projects with development department or global
# Using "|" for OR condition between department_id = 4 and department_id = false
DOMAIN="[[\"project_id\", \"in\", ${PROJECT_IDS}], \"|\", [\"department_id\", \"=\", 4], [\"department_id\", \"=\", false]]"

FIELDS='["project_id", "department_id", "hours", "total_billable_hours", "total_unbillable_hours", "total_hours_available"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "project.project.hour.line" "$DOMAIN" "$FIELDS"
