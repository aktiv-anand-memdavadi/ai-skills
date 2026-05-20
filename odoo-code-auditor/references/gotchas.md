# Gotchas — Errores frecuentes al auditar codigo Odoo

Errores reales que Claude comete al analizar modulos. Actualizar cada vez que se detecte uno nuevo.

---

## Falsos Positivos en Seguridad

### 1. SQL injection en queries ORM con `%s`
**Trigger**: Veo `cr.execute("... %s", (var,))` en el codigo.
**Error**: Claude reporta SQL injection.
**Realidad**: `%s` con tupla es el patron CORRECTO en psycopg2. Solo es vulnerable con concatenacion (`+`), f-strings, o `%` sin tupla.
**Regla**: Solo reportar si hay `"SELECT ..." + variable`, `f"..."`, o `% variable` sin tupla.

### 2. `sudo()` clasificado siempre como problema
**Trigger**: Veo cualquier `.sudo()` en Python.
**Error**: Claude marca como "excessive sudo usage".
**Realidad**: Necesario en crons, automated actions, cross-company, config. Solo problema si evade seguridad intencionada.
**Regla**: <5 usos/modulo = normal. >10 = revisar. Verificar contexto.

### 3. `t-raw` reportado sin mirar el contexto
**Trigger**: Veo `t-raw` en templates QWeb XML.
**Error**: Claude reporta XSS.
**Realidad**: Correcto para campos `Html` con sanitize=True (default). Solo XSS con input no sanitizado.
**Regla**: Verificar origen del dato. Campo `fields.Html` → no es XSS.

---

## Falsos Positivos en Performance

### 4. N+1 por `mapped()` confundido con loop explicito
**Trigger**: Veo `records.mapped('partner_id.name')`.
**Error**: Claude reporta N+1.
**Realidad**: `mapped()` hace prefetch. Solo N+1 en loop explicito `for rec: rec.partner_id.name`.
**Regla**: Solo reportar con loop explicito. `mapped()`, `filtered()`, `sorted()` optimizados.

### 5. `search([])` sin limite en contextos validos
**Trigger**: Veo `self.search([])` sin limit, dentro de un cron o batch.
**Error**: Claude reporta "unlimited search".
**Realidad**: En crons/batch, buscar todo es intencionado. Problema solo en HTTP controllers o vistas.
**Regla**: Contexto importa. Cron + filtro estado = OK. Controller HTTP sin limit = problema.

### 6. `store=False` reportado como problema de rendimiento
**Trigger**: Veo campo computado sin `store=True`.
**Error**: Claude reporta "recalculated on every access".
**Realidad**: Muchos computes son ligeros (`field_a + field_b`). Solo problema si hace queries.
**Regla**: Solo reportar si `_compute_*` contiene `search()`, `browse()` masivo, o logica compleja.

---

## Falsos Positivos en Convenciones

### 7. Metodos largos que son overrides necesarios
**Trigger**: Veo metodo >50 lineas que hereda un metodo core (`_prepare_invoice_line`, etc.).
**Error**: Claude reporta "method too long".
**Realidad**: Overrides core a veces copian logica base + modifican. Medir logica ANADIDA, no total.
**Regla**: Override que anade 10 lineas a un metodo core de 50 → no es code smell.

### 8. "Missing docstrings" en modelos obvios
**Trigger**: Veo modelo/metodo sin docstring.
**Error**: Claude reporta en CADA caso.
**Realidad**: `sale.order.discount._compute_discount_amount` no necesita docstring.
**Regla**: Solo reportar si la funcion NO es evidente por el nombre.

---

## Errores de Clasificacion

### 9. Codigo OCA clasificado como "custom de mala calidad"
**Trigger**: Veo modulo con author="OCA" o website="github.com/OCA".
**Error**: Claude lo clasifica como custom del partner.
**Realidad**: OCA tiene su propio estandar. No auditar como custom.
**Regla**: Verificar `__manifest__.py` author/website. Si OCA → reportar aparte.

### 10. Funcionalidad estandar reportada como "reimplementada"
**Trigger**: Veo metodo que hace algo similar a metodo core.
**Error**: Claude reporta reimplementacion.
**Realidad**: Si llama a `super()` + anade logica → es extension valida.
**Regla**: Solo reimplementacion si NO llama a `super()` y hace lo mismo.

### 11. Severidad inflada en modulos pequenos
**Trigger**: Modulo <100 lineas con multiple findings.
**Error**: Claude reporta 5 CRITICAL en un modulo de 50 lineas.
**Realidad**: Modulo pequeno raramente tiene criticalities reales.
**Regla**: Escalar severidad con tamano. `eval()` produccion = CRITICAL. Campo sin label en 20 lineas = LOW.

---

## Errores de Analisis

### 12. No seguir la cadena de herencia
**Trigger**: Veo `_inherit = 'sale.order'` en un modelo.
**Error**: Claude analiza sin leer el modelo padre → reporta campos/seguridad faltantes.
**Realidad**: Hay que leer el modelo base para saber que ya tiene.
**Regla**: Siempre verificar `_inherit` y consultar modelo base ANTES de reportar.

### 13. Ignorar la version de Odoo del modulo
**Trigger**: Veo `name_get()` o `<tree>` o `group_operator` en el codigo.
**Error**: Claude reporta "deprecated API" sin mirar la version.
**Realidad**: `name_get()` es correcto en v14. Solo deprecated en v16+.
**Regla**: Leer version en `__manifest__.py`. Consultar `odoo-version-api-reference` ANTES de reportar deprecated.

---

## Regla general

Antes de reportar un finding:
1. Verificar la version de Odoo del modulo
2. Verificar el contexto (cron, controller, wizard, vista)
3. Verificar si es un override con `super()` o reimplementacion
4. Preferir NO reportar a reportar un falso positivo — la credibilidad del informe depende de su precision
