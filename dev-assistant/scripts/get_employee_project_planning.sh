#!/bin/bash
# get_employee_project_planning.sh - Obtener planificación de horas por empleado y proyecto
# Usage: ./get_employee_project_planning.sh <employee_ids_json> [project_ids_json] [date_from] [date_to]
# Example: ./get_employee_project_planning.sh "[51,26,183]" "[100,200,300]" 2026-02-01 2026-03-01
# Example: ./get_employee_project_planning.sh "[51,26,183]" "" 2026-02-01 2026-03-01  # Sin filtro de proyectos
#
# Devuelve las líneas de planificación de proyecto.project.plan.hour.line
# para los empleados indicados que solapen con el periodo especificado.
#
# Si se especifica project_ids_json, solo devuelve planificaciones de esos proyectos.
# Esto es útil para filtrar por proyectos de un equipo específico.
#
# Si no se especifican fechas, usa los próximos 30 días desde hoy.
#
# NOTA: remaining_hours es un campo computado (no stored), NO se puede usar en el dominio.
#       Filtrar remaining_hours > 0 debe hacerse DESPUÉS de obtener los datos (client-side con jq).
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]]; then
    echo "Error: employee_ids required" >&2
    echo "Usage: $0 <employee_ids_json> [project_ids_json] [date_from] [date_to]" >&2
    echo "Example: $0 \"[51,26,183]\" \"[100,200,300]\" 2026-02-01 2026-03-01" >&2
    echo "Example: $0 \"[51,26,183]\" \"\" 2026-02-01 2026-03-01  # Sin filtro de proyectos" >&2
    exit 1
fi

EMPLOYEE_IDS="$1"
PROJECT_IDS="${2:-}"
DATE_FROM_ARG="${3:-}"
DATE_TO_ARG="${4:-}"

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

# Build domain: employee in list, date range overlaps
# Solapamiento: date_start <= DATE_TO AND date_end >= DATE_FROM
if [[ -n "$PROJECT_IDS" ]]; then
    # Con filtro de proyectos
    DOMAIN="[[\"employee_id\", \"in\", ${EMPLOYEE_IDS}], [\"project_id\", \"in\", ${PROJECT_IDS}], [\"date_start\", \"<=\", \"${DATE_TO}\"], [\"date_end\", \">=\", \"${DATE_FROM}\"]]"
else
    # Sin filtro de proyectos
    DOMAIN="[[\"employee_id\", \"in\", ${EMPLOYEE_IDS}], [\"date_start\", \"<=\", \"${DATE_TO}\"], [\"date_end\", \">=\", \"${DATE_FROM}\"]]"
fi

FIELDS='["project_id", "employee_id", "department_id", "date_start", "date_end", "hours", "hours_spent", "remaining_hours", "name"]'

# Usar odoo_search_all.sh para obtener TODOS los registros
"$SCRIPT_DIR/odoo_search_all.sh" "project.project.plan.hour.line" "$DOMAIN" "$FIELDS" "employee_id asc, date_start asc"
