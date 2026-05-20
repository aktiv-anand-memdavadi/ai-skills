# Odoo Upgrade Service - CLI Reference

> **IMPORTANTE**: La antigua API REST HTTP (`/database/v1/create`, `/upload`, `/status`, `/download`)
> fue eliminada por Odoo. El servicio ahora funciona exclusivamente via un script CLI Python
> que gestiona la transferencia de datos por SSH/rsync.

## Comando base

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) <subcomando> [opciones]
```

El script se descarga y ejecuta directamente desde `https://upgrade.odoo.com/upgrade`.

## Subcomandos disponibles

| Subcomando | Funcion |
|------------|---------|
| `test` | Upgrade de prueba (ilimitados por contrato) |
| `production` | Upgrade de produccion (1 por contrato y BD) |
| `restore` | Descargar y restaurar un upgrade anterior por token |
| `status` | Consultar estado de una peticion por token |
| `log` | Ver log de la peticion por token |
| `wipe` | Eliminar todos los dumps del contrato en la plataforma |

Opcion global: `--debug` para activar trazas de depuracion.

## Subcomando `test` / `production`

Son identicos en opciones. `test` permite envios ilimitados; `production` es 1 por contrato.

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) test \
  -i dumps/to_upload.dump \
  -c M12345-67890 \
  -t 18.0 \
  -x
```

### Opciones

| Flag | Largo | Requerido | Descripcion |
|------|-------|-----------|-------------|
| `-d` | `--dbname` | Si* | Nombre de BD local a dumpear y subir |
| `-i` | `--dump` | Si* | Ruta a dump existente (.sql, .dump, .sql.gz, .zip, dir con toc.dat) |
| `-c` | `--contract` | Si con `-i` | Contrato Enterprise (ej: `M12345-67890`). Con `-d` se lee de la BD |
| `-t` | `--target` | Si | Version destino (ej: `18.0`) |
| `-r` | `--restore-name` | No | Nombre BD local para restaurar resultado. No crear manualmente |
| `-x` | `--no-restore` | No | Descargar ZIP sin restaurar localmente |
| `-e` | `--env` | No | Variable de entorno `VAR=VAL` para el proceso |
|  | `--env-file` | No | Fichero con variables de entorno (una por linea, `VAR=VAL`) |
| `-s` | `--ssh-key` | No | Clave SSH para transferencia (default: `/tmp/<UID>_upgrade_ssh_key`) |
| `-j` | `--core-count` | No | Nucleos para dump/restore paralelo (default: 4) |

*`-d` y `-i` son mutuamente excluyentes. Uno de los dos es obligatorio.

### Modos de entrada

| Flag | Caso de uso | Notas |
|------|-------------|-------|
| `-d DBNAME` | BD PostgreSQL local accesible | El script hace el dump automaticamente. Contrato se lee de la BD |
| `-i DUMP` | Dump ya generado | Requiere `-c` obligatorio. Ideal para nuestro workflow con Docker |

**En nuestro workflow siempre usamos `-i` con dump pre-generado desde el contenedor Docker.**

### Que hace el script internamente

1. Genera clave SSH temporal (si no existe)
2. Sube el dump via rsync/SSH al servidor de Odoo
3. Inicia la migracion en el servidor
4. Muestra progreso en tiempo real (saltos de version, tests, warnings)
5. Al terminar, descarga el resultado como `upgraded.zip` via rsync
6. Si no se uso `-x`: restaura la BD localmente

### Salida del script

El script muestra en stdout:
- Token de la peticion y servidor asignado (ej: `eu3.upgrade.odoo.com`)
- Progreso por cada salto de version (ej: 15.0→16.0→17.0→18.0)
- Resultado de tests (failures, errors, total)
- Warnings (campos duplicados, modelos sin acceso, etc.)
- Tiempo total de procesamiento

El token se guarda automaticamente en `upgrade.log` en el directorio de ejecucion.

**Exit codes:**
- `0` = exito (upgrade completado, dump descargado)
- `!= 0` = fallo (error en migracion, test fallido, timeout, etc.)

### Resultado descargado

El fichero `upgraded.zip` se descarga al directorio de ejecucion y contiene:
- `dump.sql` — BD migrada en SQL plano (restaurar con `psql`)
- `filestore/` — Filestore **parcial**: solo ficheros nuevos de la version destino
  (iconos, logos proveedores de pago, imagenes estandar Odoo).
  NO contiene los adjuntos del cliente.

## Subcomando `restore`

Descarga y restaura un upgrade anterior usando su token.

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) restore \
  -t <TOKEN> \
  -d <DBNAME_ORIGINAL> \
  -r <NOMBRE_BD_RESTAURADA>
```

| Flag | Largo | Requerido | Descripcion |
|------|-------|-----------|-------------|
| `-t` | `--token` | Si | Token de test/production (de stdout o `upgrade.log`) |
| `-d` | `--dbname` | Si | BD local original (para obtener filestore) |
| `-r` | `--restored-name` | Si | Nombre BD destino para restaurar |
| `-x` | `--no-restore` | No | Solo descargar ZIP sin restaurar |
| | `--production` | No | Indica que es BD de produccion (no test) |
| `-s` | `--ssh-key` | No | Clave SSH |
| `-j` | `--core-count` | No | Nucleos para restore |

## Subcomando `status`

Consulta el estado de una peticion.

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) status -t <TOKEN>
```

| Flag | Largo | Requerido | Descripcion |
|------|-------|-----------|-------------|
| `-t` | `--token` | Si | Token de la peticion |

## Subcomando `log`

Muestra el log completo de la migracion.

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) log -t <TOKEN>
```

| Flag | Largo | Requerido | Descripcion |
|------|-------|-----------|-------------|
| `-t` | `--token` | Si | Token de la peticion |
| `-f` | `--from-byte` | No | Byte de inicio del log (0 = desde el principio) |

## Subcomando `wipe`

Elimina TODOS los dumps del contrato en la plataforma. **Accion destructiva.**

```bash
python3 <(curl -s https://upgrade.odoo.com/upgrade) wipe -t <TOKEN> -c <CONTRACT> -y
```

| Flag | Largo | Requerido | Descripcion |
|------|-------|-----------|-------------|
| `-t` | `--token` | Si | Token de la ultima peticion |
| `-c` | `--contract` | Si | Contrato asociado |
| `-y` | `--yes` | No | Pre-aprobar sin confirmacion interactiva |

## Filestore: input vs output

| | Lo que se envia | Lo que devuelve el servicio |
|---|---|---|
| **Dump BD** | `.dump` (pg_dump -Fc) o `.sql` | `dump.sql` dentro del ZIP |
| **Filestore** | No se envia | Parcial (solo ficheros nuevos de Odoo) |
| **Adjuntos cliente** | No aplica | NO incluidos — copiar manualmente |

**Gestion del filestore en el despliegue:**

```
filestore_final/
├── [filestore original del cliente]   ← copiar desde instalacion v_origen
└── [filestore parcial del ZIP]        ← merge con lo devuelto por el servicio
```

## Formato de dump recomendado

**Usar siempre `pg_dump -Fc` (formato custom binario).**

```bash
docker exec odoo-upgrade-analyzer-pg{PG} pg_dump -U odoo -Fc -d <db_name> > dumps/to_upload.dump
```

| Criterio | `.sql` (texto plano) | `.dump` (custom -Fc) |
|---|---|---|
| Tamano tipico | 100% referencia | ~20-30% del SQL |
| Velocidad de subida | Lenta | 3-5x mas rapido |
| Riesgo de superar limites | Alto en BDs grandes | Bajo |
| Soportado por CLI | Si | Si |

**Formatos aceptados por el CLI:** `.sql`, `.dump`, `.sql.gz`, `.zip`, directorio psql con `toc.dat`.

## Limites y restricciones

| Limite | Valor |
|--------|-------|
| Requests test simultaneos | Sin limite |
| Requests produccion | 1 por contrato y BD |
| Tiempo maximo procesamiento | ~24 horas |
| Retencion del resultado | 30 dias |
| Versiones soportadas destino | 16.0 - 19.0 |

## Errores frecuentes

| Error | Causa | Solucion |
|-------|-------|----------|
| Contrato no valido | Contrato expirado o incorrecto | Verificar con Odoo SA |
| Test fallido (exit code != 0) | Error en migracion o tests | Revisar log, crear fix SQL, reintentar |
| Timeout SSH | Conexion lenta o firewall | Verificar red, reintentar |
| Dump demasiado grande | BD muy grande | Limpiar BD, VACUUM FULL, regenerar dump |
