# Common Pitfalls

Comprehensive list of mistakes to avoid when creating delivery carrier modules.

---

## Architecture & Configuration

1. **Forgetting `ondelete` on selection_add:** Always define what happens when module is uninstalled
2. **Not using `sudo()` for credentials:** API keys are restricted to `base.group_system`
3. **Hardcoding URLs:** Use `prod_environment` field to switch between test/production URLs

## API Integration

4. **Not handling multi-package:** `send_shipping` receives pickings that may have multiple packages
5. **Blocking on API timeout:** Always set reasonable `timeout` on requests
6. **Not propagating tracking to related pickings:** See `send_to_shipper()` pattern for multi-step flows
7. **Assuming all carriers have cancel/rate APIs:** Some don't (e.g., Correos Express). Use fallback patterns.
8. **Not handling auth token expiry mid-operation:** Session tokens can expire between calls. Always implement retry logic in `_send_request()` -- detect auth errors in the response and retry once with a fresh token. See Auth Retry Pattern in [workflow-steps.md](workflow-steps.md).
9. **Using API version 1 when higher versions exist:** Some carriers (e.g., Enlaza) have versioned endpoints where higher versions return more detail. Always use the highest available API version (e.g., `VERSION: 6` for tracking).

## Labels & Logging

10. **Missing label prefix:** Use `self._get_delivery_label_prefix()` for label attachment names
11. **Not logging API calls:** Always use `self.log_xml()` when `debug_logging` is enabled
12. **Single base64 decode when carrier uses double:** Correos Express labels require double decode. Check the carrier API docs.

## State Tracking

13. **Not creating carrier states automatically:** When using `indaws_delivery_state_tracking`, states must be auto-created on carrier create/write.
14. **Only storing `carrier_tracking_ref`:** Some carriers return multiple references per shipment (expedition number, admission code, locator). Store the primary in `carrier_tracking_ref` and create extra `<provider>_*` fields on `stock.picking` for secondary references.

## Error Handling

15. **Generic error handler for all endpoints:** Carriers often use different error formats per endpoint (e.g., CEX: `codigoRetorno` for shipments, `codErr` for labels, `error` for tracking). Handle each separately.
16. **Assuming uniform response key casing:** Some carriers (e.g., Enlaza) use lowercase (`resultado`, `codigo_error`) in one endpoint and UPPERCASE (`RESULTADO`, `CODIGO_ERROR`) in another. Each request class method must parse its own response format.
17. **Putting all error codes in one dict:** Carriers with many endpoints often have different error code spaces per endpoint (e.g., Enlaza: ~220 codes across 8 dicts). Use separate dicts per endpoint with a cascading lookup helper.

## Version-Specific

18. **Using `numbercall` in cron XML:** Removed in Odoo 18. Crons repeat indefinitely by default.
