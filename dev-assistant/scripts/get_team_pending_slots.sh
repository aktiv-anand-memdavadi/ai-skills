#!/bin/bash
# get_team_pending_slots.sh - Obtener slots de planificación NO completados de empleados
# Usage: ./get_team_pending_slots.sh <employee_ids_json> <week_start>
# Example: ./get_team_pending_slots.sh "[51,26,183]" 2026-01-27
#
# Devuelve todos los slots de la semana indicada donde x_studio_done = false
#
# NOTA: Recibe employee_ids directamente porque planning.slot no tiene campo team_id.
#       Primero obtener los employee_ids con get_team_employees.sh
#
# week_start debe ser un lunes en formato YYYY-MM-DD
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]]; then
    echo "Error: employee_ids_json and week_start required" >&2
    echo "Usage: $0 <employee_ids_json> <week_start>" >&2
    echo "Example: $0 \"[51,26,183]\" 2026-01-27" >&2
    exit 1
fi

EMPLOYEE_IDS="$1"
WEEK_START="$2"

# Calculate UTC offset in hours (e.g., +0100 -> 1, +0200 -> 2)
UTC_OFFSET_RAW=$(date +%z)
UTC_OFFSET_HOURS=$(echo "$UTC_OFFSET_RAW" | sed 's/^+//' | sed 's/^-//' | sed 's/..$//')
UTC_OFFSET_SIGN=$(echo "$UTC_OFFSET_RAW" | cut -c1)

# Calculate the UTC datetime for local midnight
# For UTC+1: local 00:00 = UTC previous day 23:00
# For UTC+2: local 00:00 = UTC previous day 22:00
if [[ "$UTC_OFFSET_SIGN" == "+" ]]; then
    UTC_HOUR=$((24 - UTC_OFFSET_HOURS))
else
    UTC_HOUR=$UTC_OFFSET_HOURS
fi
UTC_HOUR_PADDED=$(printf "%02d" $UTC_HOUR)

# Calculate dates in UTC (previous day at calculated hour)
if date -v-1d >/dev/null 2>&1; then
    # macOS
    WEEK_START_UTC_DATE=$(date -j -v-1d -f "%Y-%m-%d" "$WEEK_START" "+%Y-%m-%d")
    NEXT_MONDAY_DATE=$(date -j -v+7d -f "%Y-%m-%d" "$WEEK_START" "+%Y-%m-%d")
    NEXT_MONDAY_UTC_DATE=$(date -j -v-1d -f "%Y-%m-%d" "$NEXT_MONDAY_DATE" "+%Y-%m-%d")
else
    # Linux
    WEEK_START_UTC_DATE=$(date -d "$WEEK_START - 1 day" "+%Y-%m-%d")
    NEXT_MONDAY_DATE=$(date -d "$WEEK_START + 7 days" "+%Y-%m-%d")
    NEXT_MONDAY_UTC_DATE=$(date -d "$NEXT_MONDAY_DATE - 1 day" "+%Y-%m-%d")
fi

# Build UTC datetime strings (e.g., "2026-02-02 23:00:00" for local Monday 2026-02-03 00:00 in UTC+1)
WEEK_START_UTC="${WEEK_START_UTC_DATE} ${UTC_HOUR_PADDED}:00:00"
NEXT_MONDAY_UTC="${NEXT_MONDAY_UTC_DATE} ${UTC_HOUR_PADDED}:00:00"

if [[ "$EMPLOYEE_IDS" == "[]" ]]; then
    echo "[]"
    exit 0
fi

# Buscar slots pendientes de esos empleados (usando fechas UTC)
DOMAIN="[[\"employee_id\", \"in\", ${EMPLOYEE_IDS}], [\"start_datetime\", \">=\", \"${WEEK_START_UTC}\"], [\"start_datetime\", \"<\", \"${NEXT_MONDAY_UTC}\"], [\"x_studio_done\", \"=\", false]]"

FIELDS='["name", "employee_id", "start_datetime", "end_datetime", "allocated_hours", "project_id", "task_id", "x_studio_done", "state"]'

# Usar odoo_search_all.sh para obtener TODOS los registros
"$SCRIPT_DIR/odoo_search_all.sh" "planning.slot" "$DOMAIN" "$FIELDS" "employee_id asc, start_datetime asc"
