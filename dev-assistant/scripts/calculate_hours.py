#!/usr/bin/env python3
"""
calculate_hours.py - Calcula totales de horas desde JSON de partes de Odoo

Usage:
    echo '[JSON_ARRAY]' | python3 calculate_hours.py
    python3 calculate_hours.py < timesheets.json
    ./scripts/get_timesheets.sh 175 2026-01-01 2026-01-31 2>/dev/null | python3 scripts/calculate_hours.py

Output:
    JSON con totales calculados y validación

IMPORTANTE: Este script es la ÚNICA fuente de verdad para cálculos de horas.
NUNCA calcular manualmente ni estimar visualmente.
"""

import sys
import json


def to_hhmm(hours: float) -> str:
    """Convierte horas decimales a formato HH:MM"""
    h = int(hours)
    m = int(round((hours - h) * 60))
    return f"{h:02d}:{m:02d}"


def calculate_totals(records: list) -> dict:
    """
    Calcula totales desde registros de account.analytic.line

    Campos usados:
    - unit_amount: horas totales imputadas
    - billable_unit_amount: horas facturables
    - unbillable_unit_amount: horas NO facturables
    - x_studio_bonus_unit_amount: horas para bonus (facturables con penalización 0.7x si fuera de tiempo)
    """
    total = 0.0
    billable = 0.0
    unbillable = 0.0
    bonus = 0.0  # Horas en tiempo (para bonus)

    projects = {}

    for r in records:
        # Sumar totales
        unit = r.get('unit_amount', 0) or 0
        bill = r.get('billable_unit_amount', 0) or 0
        unbill = r.get('unbillable_unit_amount', 0) or 0
        bonus_amt = r.get('x_studio_bonus_unit_amount', 0) or 0

        total += unit
        billable += bill
        unbillable += unbill
        bonus += bonus_amt

        # Agrupar por proyecto
        proj = r.get('project_id')
        if proj and isinstance(proj, list) and len(proj) >= 2:
            proj_id = proj[0]
            proj_name = proj[1]

            if proj_id not in projects:
                projects[proj_id] = {
                    'id': proj_id,
                    'name': proj_name,
                    'total': 0.0,
                    'billable': 0.0,
                    'unbillable': 0.0
                }

            projects[proj_id]['total'] += unit
            projects[proj_id]['billable'] += bill
            projects[proj_id]['unbillable'] += unbill

    # Validación: billable + unbillable debe ser ≈ total
    sum_parts = billable + unbillable
    diff = abs(total - sum_parts)
    valid = diff <= 0.5  # Tolerancia de 0.5h por redondeos

    # Calcular porcentaje facturable
    pct_billable = (billable / total * 100) if total > 0 else 0

    # Calcular porcentaje de horas en tiempo (bonus vs billable)
    pct_bonus = (bonus / billable * 100) if billable > 0 else 0

    # Proyectos con horas no facturables (excluir Interno id=1)
    unbillable_projects = [
        {
            'id': p['id'],
            'name': p['name'],
            'unbillable': p['unbillable'],
            'unbillable_hhmm': to_hhmm(p['unbillable'])
        }
        for p in projects.values()
        if p['unbillable'] > 0 and p['id'] != 1
    ]
    unbillable_projects.sort(key=lambda x: -x['unbillable'])

    # Horas internas (proyecto id=1)
    internal = projects.get(1, {}).get('total', 0)

    return {
        'record_count': len(records),
        'total': round(total, 2),
        'total_hhmm': to_hhmm(total),
        'billable': round(billable, 2),
        'billable_hhmm': to_hhmm(billable),
        'unbillable': round(unbillable, 2),
        'unbillable_hhmm': to_hhmm(unbillable),
        'bonus': round(bonus, 2),
        'bonus_hhmm': to_hhmm(bonus),
        'pct_bonus': round(pct_bonus, 1),
        'internal': round(internal, 2),
        'internal_hhmm': to_hhmm(internal),
        'pct_billable': round(pct_billable, 1),
        'validation': {
            'sum_parts': round(sum_parts, 2),
            'difference': round(diff, 2),
            'valid': valid,
            'message': 'OK' if valid else f'ERROR: billable({billable:.2f}) + unbillable({unbillable:.2f}) = {sum_parts:.2f} != total({total:.2f})'
        },
        'unbillable_projects': unbillable_projects[:10],  # Top 10
        'projects_summary': [
            {
                'id': p['id'],
                'name': p['name'],
                'total_hhmm': to_hhmm(p['total']),
                'billable_hhmm': to_hhmm(p['billable']),
                'unbillable_hhmm': to_hhmm(p['unbillable'])
            }
            for p in sorted(projects.values(), key=lambda x: -x['total'])[:10]
        ]
    }


def main():
    # Leer JSON de stdin
    input_data = sys.stdin.read().strip()

    if not input_data:
        print(json.dumps({'error': 'No input data'}))
        sys.exit(1)

    # Buscar el JSON array en el input (puede tener logs antes)
    json_start = input_data.find('[')
    json_end = input_data.rfind(']') + 1

    if json_start == -1 or json_end == 0:
        print(json.dumps({'error': 'No JSON array found in input'}))
        sys.exit(1)

    json_str = input_data[json_start:json_end]

    try:
        records = json.loads(json_str)
    except json.JSONDecodeError as e:
        print(json.dumps({'error': f'Invalid JSON: {str(e)}'}))
        sys.exit(1)

    if not isinstance(records, list):
        print(json.dumps({'error': 'Input must be a JSON array'}))
        sys.exit(1)

    result = calculate_totals(records)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
