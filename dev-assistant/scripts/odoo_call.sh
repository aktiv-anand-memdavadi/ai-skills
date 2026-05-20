#!/bin/bash
# odoo_call.sh - Llamada genérica a Odoo API (JSON-RPC / JSON2)
# Este script es la base para todas las consultas a Odoo del skill dev-assistant
#
# Usage: ./odoo_call.sh <model> <method> <domain_json> <fields_json> [kwargs_json]
# Example: ./odoo_call.sh hr.employee search_read '[]' '["id","name"]' '{"limit": 10}'
#
# Environment variables:
#   ODOO_CORPORATE_URL     - URL de Odoo (default: https://www.indaws.es)
#   ODOO_CORPORATE_DB      - Base de datos (default: master)
#   ODOO_CORPORATE_USER    - Email del usuario [OBLIGATORIO]
#   ODOO_CORPORATE_KEY     - API Key del usuario [OBLIGATORIO]
#   ODOO_CORPORATE_VERSION - Versión de Odoo (default: 19.0)
#
# Nota: Siempre incluye {"lang": "es_ES"} en el contexto automáticamente

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check arguments
if [[ $# -lt 4 ]]; then
    echo -e "${RED}Error: model, method, domain and fields required${NC}" >&2
    echo "Usage: $0 <model> <method> <domain_json> <fields_json> [kwargs_json]" >&2
    echo "" >&2
    echo "Examples:" >&2
    echo "  $0 hr.employee search_read '[[\"active\",\"=\",true]]' '[\"id\",\"name\"]'" >&2
    echo "  $0 account.analytic.line search_read '[]' '[\"date\",\"unit_amount\"]' '{\"limit\": 100}'" >&2
    exit 1
fi

MODEL="$1"
METHOD="$2"
DOMAIN="$3"
FIELDS="$4"
EXTRA_KWARGS="${5:-{}}"

# Apply default values
ODOO_CORPORATE_URL="${ODOO_CORPORATE_URL:-https://www.indaws.es}"
ODOO_CORPORATE_DB="${ODOO_CORPORATE_DB:-master}"
ODOO_CORPORATE_VERSION="${ODOO_CORPORATE_VERSION:-19.0}"

# Check required credentials (no defaults)
MISSING_VARS=""
[[ -z "${ODOO_CORPORATE_USER:-}" ]] && MISSING_VARS="${MISSING_VARS} ODOO_CORPORATE_USER"
[[ -z "${ODOO_CORPORATE_KEY:-}" ]] && MISSING_VARS="${MISSING_VARS} ODOO_CORPORATE_KEY"

if [[ -n "$MISSING_VARS" ]]; then
    echo -e "${RED}Error: Credenciales de Odoo no configuradas${NC}" >&2
    echo "" >&2
    echo "Credenciales faltantes:${MISSING_VARS}" >&2
    echo "" >&2
    echo "Solicita al usuario:" >&2
    echo "  - Usuario (email): OBLIGATORIO" >&2
    echo "  - API Key: OBLIGATORIO" >&2
    echo "" >&2
    echo "Valores por defecto aplicados:" >&2
    echo "  - URL: https://www.indaws.es" >&2
    echo "  - DB: master" >&2
    echo "  - Versión: 19.0" >&2
    exit 1
fi

# Detect protocol based on version
VERSION="${ODOO_CORPORATE_VERSION:-19.0}"
MAJOR_VERSION=$(echo "$VERSION" | cut -d. -f1)

# Merge extra kwargs with context
# Always include lang: es_ES
if [[ "$EXTRA_KWARGS" == "{}" ]]; then
    KWARGS="{\"context\": {\"lang\": \"es_ES\"}}"
else
    # Remove trailing } from extra kwargs, add context
    KWARGS_BASE="${EXTRA_KWARGS%\}}"
    if [[ "$KWARGS_BASE" == "{" ]]; then
        KWARGS="{\"context\": {\"lang\": \"es_ES\"}}"
    else
        KWARGS="${KWARGS_BASE}, \"context\": {\"lang\": \"es_ES\"}}"
    fi
fi

echo -e "${YELLOW}Calling ${MODEL}.${METHOD}${NC}" >&2
echo "Version: ${VERSION} (protocol: $([ "$MAJOR_VERSION" -ge 19 ] && echo 'JSON2' || echo 'JSON-RPC'))" >&2

if [[ "$MAJOR_VERSION" -ge 19 ]]; then
    # JSON2 Protocol (Odoo >= 19.0) - Bearer token authentication

    # Build request body based on method
    if [[ "$METHOD" == "search_read" ]]; then
        # Parse extra kwargs for limit, offset, order
        LIMIT=$(echo "$KWARGS" | grep -o '"limit"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*' || echo "")
        OFFSET=$(echo "$KWARGS" | grep -o '"offset"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*' || echo "")
        ORDER=$(echo "$KWARGS" | grep -o '"order"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*: *"//' | sed 's/"$//' || echo "")

        # IMPORTANTE: Incluir context con lang es_ES para obtener nombres en español
        BODY="{\"domain\": ${DOMAIN}, \"fields\": ${FIELDS}, \"context\": {\"lang\": \"es_ES\"}"
        [[ -n "$LIMIT" ]] && BODY="${BODY}, \"limit\": ${LIMIT}"
        [[ -n "$OFFSET" ]] && BODY="${BODY}, \"offset\": ${OFFSET}"
        [[ -n "$ORDER" ]] && BODY="${BODY}, \"order\": \"${ORDER}\""
        BODY="${BODY}}"
    else
        # Generic method call - include context
        BODY=$(echo "$KWARGS" | sed 's/}$/, "context": {"lang": "es_ES"}}/; s/{, "context"/{\"context\"/')
    fi

    RESPONSE=$(curl -s -X POST "${ODOO_CORPORATE_URL}/json/2/${MODEL}/${METHOD}" \
      -H 'Content-Type: application/json' \
      -H "Authorization: Bearer ${ODOO_CORPORATE_KEY}" \
      -H "X-Odoo-Database: ${ODOO_CORPORATE_DB}" \
      -d "${BODY}")

    RESULT="$RESPONSE"
else
    # JSON-RPC Protocol (Odoo < 19.0)

    # First, authenticate to get UID if not cached
    if [[ -z "${ODOO_CORPORATE_UID:-}" ]]; then
        echo "Authenticating..." >&2
        AUTH_RESPONSE=$(curl -s -X POST "${ODOO_CORPORATE_URL}/jsonrpc" \
          -H 'Content-Type: application/json' \
          -d "{
            \"jsonrpc\": \"2.0\",
            \"method\": \"call\",
            \"params\": {
                \"service\": \"common\",
                \"method\": \"authenticate\",
                \"args\": [\"${ODOO_CORPORATE_DB}\", \"${ODOO_CORPORATE_USER}\", \"${ODOO_CORPORATE_KEY}\", {}]
            },
            \"id\": 1
          }")

        ODOO_CORPORATE_UID=$(echo "$AUTH_RESPONSE" | grep -o '"result"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*')

        if [[ -z "$ODOO_CORPORATE_UID" ]]; then
            echo -e "${RED}Authentication failed${NC}" >&2
            echo "$AUTH_RESPONSE" >&2
            exit 1
        fi

        echo -e "${GREEN}Authenticated as UID: ${ODOO_CORPORATE_UID}${NC}" >&2
    fi

    # Build kwargs for JSON-RPC
    JSONRPC_KWARGS="{\"fields\": ${FIELDS}"
    LIMIT=$(echo "$KWARGS" | grep -o '"limit"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*' || echo "")
    OFFSET=$(echo "$KWARGS" | grep -o '"offset"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*' || echo "")
    ORDER=$(echo "$KWARGS" | grep -o '"order"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*: *"//' | sed 's/"$//' || echo "")

    [[ -n "$LIMIT" ]] && JSONRPC_KWARGS="${JSONRPC_KWARGS}, \"limit\": ${LIMIT}"
    [[ -n "$OFFSET" ]] && JSONRPC_KWARGS="${JSONRPC_KWARGS}, \"offset\": ${OFFSET}"
    [[ -n "$ORDER" ]] && JSONRPC_KWARGS="${JSONRPC_KWARGS}, \"order\": \"${ORDER}\""
    JSONRPC_KWARGS="${JSONRPC_KWARGS}, \"context\": {\"lang\": \"es_ES\"}}"

    RESPONSE=$(curl -s -X POST "${ODOO_CORPORATE_URL}/jsonrpc" \
      -H 'Content-Type: application/json' \
      -d "{
        \"jsonrpc\": \"2.0\",
        \"method\": \"call\",
        \"params\": {
            \"service\": \"object\",
            \"method\": \"execute_kw\",
            \"args\": [
                \"${ODOO_CORPORATE_DB}\",
                ${ODOO_CORPORATE_UID},
                \"${ODOO_CORPORATE_KEY}\",
                \"${MODEL}\",
                \"${METHOD}\",
                [${DOMAIN}],
                ${JSONRPC_KWARGS}
            ]
        },
        \"id\": null
      }")

    # Extract result from JSON-RPC response
    RESULT=$(echo "$RESPONSE" | sed -n 's/.*"result"[[:space:]]*:[[:space:]]*//p' | sed 's/,[[:space:]]*"id".*$//')
fi

# Check for errors
if echo "$RESPONSE" | grep -q '"error"'; then
    ERROR_MSG=$(echo "$RESPONSE" | grep -o '"message":"[^"]*"' | head -1 | cut -d'"' -f4)
    echo -e "${RED}API Error: ${ERROR_MSG}${NC}" >&2
    echo "$RESPONSE" >&2
    exit 1
fi

# Output result
echo "$RESULT"
