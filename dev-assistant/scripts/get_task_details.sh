#!/bin/bash
# get_task_details.sh - Obtener detalles de una tarea
# Usage: ./get_task_details.sh <task_id> [include_chatter]
# Example: ./get_task_details.sh 1234
# Example: ./get_task_details.sh 1234 true  # Incluir mensajes del chatter
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]]; then
    echo "Error: task_id required" >&2
    echo "Usage: $0 <task_id> [include_chatter]" >&2
    echo "Example: $0 1234 true" >&2
    exit 1
fi

TASK_ID="$1"
INCLUDE_CHATTER="${2:-false}"

# Get task details
DOMAIN="[[\"id\", \"=\", ${TASK_ID}]]"
FIELDS='["name", "description", "project_id", "stage_id", "priority", "date_deadline", "planned_hours", "effective_hours", "remaining_hours", "x_studio_review_user_id", "user_ids"]'

echo "=== Task Details ===" >&2
# Usar odoo_search_all.sh para obtener TODOS los registros (paginación automática)
"$SCRIPT_DIR/odoo_search_all.sh" "project.task" "$DOMAIN" "$FIELDS"

# Optionally get chatter messages
if [[ "$INCLUDE_CHATTER" == "true" ]]; then
    echo "" >&2
    echo "=== Chatter Messages ===" >&2

    CHATTER_DOMAIN="[[\"model\", \"=\", \"project.task\"], [\"res_id\", \"=\", ${TASK_ID}], [\"message_type\", \"in\", [\"comment\", \"email\"]]]"
    CHATTER_FIELDS='["body", "author_id", "date"]'

    # Usar odoo_search_all.sh para obtener TODOS los mensajes (paginación automática)
    "$SCRIPT_DIR/odoo_search_all.sh" "mail.message" "$CHATTER_DOMAIN" "$CHATTER_FIELDS" "date desc"
fi
