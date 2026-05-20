#!/bin/bash
# get_upcoming_releases.sh - Obtener proyectos con salida a producción próxima
# Usage: ./get_upcoming_releases.sh [team_id] [date_from] [date_to]
# Example: ./get_upcoming_releases.sh 28 2026-02-05 2026-03-07  # Solo equipo Tokyo
# Example: ./get_upcoming_releases.sh "" 2026-02-05 2026-03-07  # Todos los equipos
# Example: ./get_upcoming_releases.sh 28                        # Equipo Tokyo, próximos 30 días
#
# Devuelve proyectos donde x_studio_fecha_prevista_salida_produccin está en el rango.
# Si se especifica team_id, filtra por x_studio_crm_team_id.
# Por defecto, busca salidas en los próximos 30 días desde hoy.
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Parse arguments
TEAM_ID="${1:-}"
DATE_FROM_ARG="${2:-}"
DATE_TO_ARG="${3:-}"

# Default dates: today to today + 30 days
if date -v+30d >/dev/null 2>&1; then
    # macOS
    DATE_FROM="${DATE_FROM_ARG:-$(date "+%Y-%m-%d")}"
    DATE_TO="${DATE_TO_ARG:-$(date -v+30d "+%Y-%m-%d")}"
else
    # Linux
    DATE_FROM="${DATE_FROM_ARG:-$(date "+%Y-%m-%d")}"
    DATE_TO="${DATE_TO_ARG:-$(date -d "+30 days" "+%Y-%m-%d")}"
fi

# Build domain: fecha salida en el rango, proyecto activo
if [[ -n "$TEAM_ID" ]]; then
    # Con filtro de equipo
    DOMAIN="[[\"x_studio_fecha_prevista_salida_produccin\", \">=\", \"${DATE_FROM}\"], [\"x_studio_fecha_prevista_salida_produccin\", \"<=\", \"${DATE_TO}\"], [\"x_studio_crm_team_id\", \"=\", ${TEAM_ID}], [\"active\", \"=\", true]]"
else
    # Sin filtro de equipo (todos)
    DOMAIN="[[\"x_studio_fecha_prevista_salida_produccin\", \">=\", \"${DATE_FROM}\"], [\"x_studio_fecha_prevista_salida_produccin\", \"<=\", \"${DATE_TO}\"], [\"active\", \"=\", true]]"
fi

FIELDS='["id", "name", "x_studio_fecha_prevista_salida_produccin", "x_studio_crm_team_id", "partner_id", "stage_id"]'

# Usar odoo_search_all.sh para obtener TODOS los registros
"$SCRIPT_DIR/odoo_search_all.sh" "project.project" "$DOMAIN" "$FIELDS" "x_studio_fecha_prevista_salida_produccin asc"
