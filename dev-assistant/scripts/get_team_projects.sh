#!/bin/bash
# get_team_projects.sh - Obtener proyectos de un equipo por x_studio_crm_team_id
# Usage: ./get_team_projects.sh <team_id>
# Example: ./get_team_projects.sh 28    # Proyectos del equipo Tokyo
#
# Devuelve todos los proyectos activos donde x_studio_crm_team_id = team_id
# Se usa para filtrar planificaciones y releases por equipo.
#
# Requires: ODOO_CORPORATE_USER, ODOO_CORPORATE_KEY

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]]; then
    echo "Error: team_id required" >&2
    echo "Usage: $0 <team_id>" >&2
    echo "Example: $0 28    # Proyectos del equipo Tokyo" >&2
    exit 1
fi

TEAM_ID="$1"

# Domain: proyectos activos del equipo
DOMAIN="[[\"x_studio_crm_team_id\", \"=\", ${TEAM_ID}], [\"active\", \"=\", true]]"

FIELDS='["id", "name", "x_studio_crm_team_id", "x_studio_fecha_prevista_salida_produccin", "partner_id"]'

# Usar odoo_search_all.sh para obtener TODOS los registros
"$SCRIPT_DIR/odoo_search_all.sh" "project.project" "$DOMAIN" "$FIELDS" "name asc"
