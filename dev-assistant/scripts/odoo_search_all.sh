#!/bin/bash
# odoo_search_all.sh - Búsqueda paginada que obtiene TODOS los registros
# Hace llamadas de 100 en 100 hasta obtener todos los resultados
#
# Usage: ./odoo_search_all.sh <model> <domain_json> <fields_json> [order]
# Example: ./odoo_search_all.sh account.analytic.line '[[\"employee_id\",\"=\",175]]' '["date","unit_amount"]'
# Example: ./odoo_search_all.sh account.analytic.line '[[\"employee_id\",\"=\",175]]' '["date"]' 'date asc'
#
# Returns: JSON array with ALL matching records (empty array [] if no records)
#
# Requires: ODOO_CORPORATE_URL, ODOO_CORPORATE_DB, ODOO_CORPORATE_KEY, ODOO_CORPORATE_VERSION

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m'

if [[ $# -lt 3 ]]; then
    echo "Error: model, domain and fields required" >&2
    echo "Usage: $0 <model> <domain_json> <fields_json> [order]" >&2
    exit 1
fi

MODEL="$1"
DOMAIN="$2"
FIELDS="$3"
ORDER="${4:-}"

LIMIT=100
OFFSET=0
ALL_RESULTS="[]"
BATCH_NUM=0

echo -e "${YELLOW}Fetching all ${MODEL} records (batches of ${LIMIT})${NC}" >&2

while true; do
    BATCH_NUM=$((BATCH_NUM + 1))

    # Build kwargs
    if [[ -n "$ORDER" ]]; then
        KWARGS="{\"limit\": ${LIMIT}, \"offset\": ${OFFSET}, \"order\": \"${ORDER}\"}"
    else
        KWARGS="{\"limit\": ${LIMIT}, \"offset\": ${OFFSET}}"
    fi

    echo -e "  Batch ${BATCH_NUM}: offset=${OFFSET}" >&2

    # Call odoo_call.sh - capture only stdout (JSON), stderr goes to /dev/null
    BATCH_RESULT=$("$SCRIPT_DIR/odoo_call.sh" "$MODEL" "search_read" "$DOMAIN" "$FIELDS" "$KWARGS" 2>/dev/null) || true

    # Extract only the JSON part (starts with [ and ends with ])
    if [[ "$BATCH_RESULT" == *"["* ]]; then
        BATCH_RESULT=$(echo "$BATCH_RESULT" | grep -o '\[.*\]' | tail -1 || true)
    fi

    # Check if result is empty array, null, or error
    if [[ -z "$BATCH_RESULT" ]] || [[ "$BATCH_RESULT" == "[]" ]] || [[ "$BATCH_RESULT" == "null" ]]; then
        echo -e "  ${GREEN}No more records${NC}" >&2
        break
    fi

    # Check for API errors (only in JSON structure, not log messages)
    if echo "$BATCH_RESULT" | grep -q '"error":' 2>/dev/null; then
        echo "API Error: $BATCH_RESULT" >&2
        exit 1
    fi

    # Count records in this batch (|| true prevents exit on no match)
    RECORD_COUNT=$(echo "$BATCH_RESULT" | grep -o '{' | wc -l | tr -d ' ' || echo "0")

    if [[ "$RECORD_COUNT" -eq 0 ]]; then
        echo -e "  ${GREEN}No more records${NC}" >&2
        break
    fi

    echo -e "  Got ${RECORD_COUNT} records" >&2

    # Merge results
    if [[ "$ALL_RESULTS" == "[]" ]]; then
        ALL_RESULTS="$BATCH_RESULT"
    else
        # Remove trailing ] from ALL_RESULTS and leading [ from BATCH_RESULT, join with comma
        ALL_RESULTS="${ALL_RESULTS%]}, ${BATCH_RESULT#[}"
    fi

    # If we got less than LIMIT, we're done
    if [[ "$RECORD_COUNT" -lt "$LIMIT" ]]; then
        echo -e "  ${GREEN}Last batch (got ${RECORD_COUNT} < ${LIMIT})${NC}" >&2
        break
    fi

    # Increment offset for next batch
    OFFSET=$((OFFSET + LIMIT))

    # Safety limit: max 50 batches (5000 records)
    if [[ "$BATCH_NUM" -ge 50 ]]; then
        echo -e "${YELLOW}Warning: Reached 50 batches (5000 records), stopping${NC}" >&2
        break
    fi
done

# Count total (|| true prevents exit on no match)
TOTAL_COUNT=$(echo "$ALL_RESULTS" | grep -o '{' | wc -l | tr -d ' ' || echo "0")
echo -e "${GREEN}Total: ${TOTAL_COUNT} records fetched${NC}" >&2

# Output combined results (always valid JSON array)
echo "$ALL_RESULTS"
