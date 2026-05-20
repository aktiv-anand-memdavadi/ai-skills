#!/bin/bash
# get_team_employees.sh - Obtener empleados de uno o varios equipos del departamento de Desarrollo
# Usage: ./get_team_employees.sh [team_ids]
# Example: ./get_team_employees.sh 33           # Un equipo (Monaco = 33)
# Example: ./get_team_employees.sh "[33,34]"    # Varios equipos
# Example: ./get_team_employees.sh              # Todo el departamento de Desarrollo
#
# IMPORTANTE: Solo devuelve empleados del departamento de Desarrollo (department_id = 4)
#
# Siempre excluye:
#   - CTOs: David Gómez Quilón (194), Jesús Vargas Sánchez (193)
#   - Empleados con effective_hours_pct = 0
#   - Empleados de otros departamentos (NO Desarrollo)
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

TEAM_IDS="${1:-}"

# Build domain based on team_ids
# Always: department_id = 4 (Desarrollo), active, exclude CTOs, effective_hours_pct > 0
if [[ -n "$TEAM_IDS" ]]; then
    # Check if it's a JSON array or a single ID
    if [[ "$TEAM_IDS" == "["* ]]; then
        # JSON array format: [33,34,35]
        DOMAIN="[[\"department_id\", \"=\", 4], [\"x_studio_team_id\", \"in\", ${TEAM_IDS}], [\"active\", \"=\", true], [\"id\", \"not in\", [194, 193]], [\"effective_hours_pct\", \">\", 0]]"
    else
        # Single ID format: 33
        DOMAIN="[[\"department_id\", \"=\", 4], [\"x_studio_team_id\", \"=\", ${TEAM_IDS}], [\"active\", \"=\", true], [\"id\", \"not in\", [194, 193]], [\"effective_hours_pct\", \">\", 0]]"
    fi
else
    # No team specified: all Development department
    DOMAIN="[[\"department_id\", \"=\", 4], [\"active\", \"=\", true], [\"id\", \"not in\", [194, 193]], [\"effective_hours_pct\", \">\", 0]]"
fi

FIELDS='["id", "name", "effective_hours_pct", "x_studio_team_id"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "hr.employee" "$DOMAIN" "$FIELDS" "name asc"
