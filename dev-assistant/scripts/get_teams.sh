#!/bin/bash
# get_teams.sh - Buscar equipos por nombre o listar todos
# Usage: ./get_teams.sh [nombre_parcial]
# Example: ./get_teams.sh Tokyo    # Busca equipo que contenga "Tokyo"
# Example: ./get_teams.sh          # Lista todos los equipos
#
# El campo hr.employee.x_studio_team_id es Many2one a crm.team
#
# Equipos conocidos:
#   1  - Indaws
#   24 - Marketing
#   28 - Tokyo
#   29 - Roma
#   30 - Paris
#   31 - Programación
#   32 - Servicios
#   33 - Mónaco
#
# Requires: ODOO_CORPORATE_USER, ODOO_CORPORATE_KEY

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

SEARCH_NAME="${1:-}"

if [[ -n "$SEARCH_NAME" ]]; then
    # Search by name (case insensitive)
    DOMAIN="[[\"name\", \"ilike\", \"${SEARCH_NAME}\"]]"
else
    # List all active teams
    DOMAIN="[[\"active\", \"=\", true]]"
fi

FIELDS='["id", "name"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "crm.team" "$DOMAIN" "$FIELDS" "name asc"
