#!/bin/bash
# get_planning_slots.sh - Obtener slots de planificación de un empleado
# Usage: ./get_planning_slots.sh <employee_id> <week_start> [pending_only]
# Example: ./get_planning_slots.sh 175 2026-01-27       # Toda la semana
# Example: ./get_planning_slots.sh 175 2026-01-27 true  # Solo pendientes
#
# week_start debe ser un lunes en formato YYYY-MM-DD
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]]; then
    echo "Error: employee_id and week_start required" >&2
    echo "Usage: $0 <employee_id> <week_start> [pending_only]" >&2
    echo "Example: $0 175 2026-01-27 true" >&2
    exit 1
fi

EMPLOYEE_ID="$1"
WEEK_START="$2"
PENDING_ONLY="${3:-false}"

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

# Build domain (usando fechas UTC)
if [[ "$PENDING_ONLY" == "true" ]]; then
    DOMAIN="[[\"employee_id\", \"=\", ${EMPLOYEE_ID}], [\"start_datetime\", \">=\", \"${WEEK_START_UTC}\"], [\"start_datetime\", \"<\", \"${NEXT_MONDAY_UTC}\"], [\"x_studio_done\", \"=\", false]]"
else
    DOMAIN="[[\"employee_id\", \"=\", ${EMPLOYEE_ID}], [\"start_datetime\", \">=\", \"${WEEK_START_UTC}\"], [\"start_datetime\", \"<\", \"${NEXT_MONDAY_UTC}\"]]"
fi

FIELDS='["name", "start_datetime", "end_datetime", "allocated_hours", "project_id", "task_id", "x_studio_done", "state"]'

# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "planning.slot" "$DOMAIN" "$FIELDS" "start_datetime asc"
