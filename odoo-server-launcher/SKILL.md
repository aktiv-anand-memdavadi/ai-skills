---
name: odoo-server-launcher
description: >
  Interactive Odoo server startup assistant. Use this skill whenever the user wants to start, launch, or run an Odoo server, types "start odoo", "launch odoo", "run odoo server", or any variation. Guides the user step-by-step through: version selection, database setup (existing / new vanilla / restore from zip), virtual environment selection, .conf file detection, and finally executes the odoo-bin command. Always trigger this skill for any Odoo server start request — even if phrased casually like "fire up odoo" or "get odoo running".
---

# Odoo Server Launcher

An interactive, step-by-step assistant that walks the user through every decision needed to start an Odoo instance correctly, then fires the `odoo-bin` command automatically.

---

## Workflow Overview

Follow these steps **in order**. Ask one step at a time. Do not skip steps.

```
Step 1 → Version Selection
Step 2 → Database Selection (existing / new / restore)
Step 3 → Virtual Environment Selection
Step 4 → Config (.conf) File Detection & Confirmation
Step 5 → Launch
```

---

## Step 1 — Version Selection

Scan the filesystem for Odoo version folders. Common patterns:

```bash
# Look for version-named folders in likely locations
ls -d ~/odoo-* /opt/odoo-* /home/*/odoo-* /srv/odoo-* 2>/dev/null
ls -d ~/[0-9][0-9].[0-9] /opt/[0-9][0-9].[0-9] 2>/dev/null
find / -maxdepth 4 -name "odoo-bin" 2>/dev/null | head -20
```

Present the discovered versions to the user. If nothing is found, ask them to enter the path manually.

**Ask:** "Which Odoo version would you like to start? (e.g. 17.0, 18.0, 19.0)"

Store:
- `ODOO_VERSION` — e.g. `17.0`
- `ODOO_ROOT` — the root folder for that version (e.g. `/opt/odoo-17.0`)
- `ODOO_BIN` — full path to `odoo-bin` (e.g. `$ODOO_ROOT/odoo-bin`)

---

## Step 2 — Database Selection

**Ask the user to choose one of:**
1. **Use existing database** — list and select from PostgreSQL databases
2. **Create new vanilla database** — ask for a name, it will be created on first run
3. **Restore database from ZIP** — ask for ZIP path and target DB name

### Option A — Existing Database

Run:
```bash
psql -U odoo -c "\l" 2>/dev/null || psql -U postgres -lqt 2>/dev/null | cut -d\| -f1 | grep -v "^\s*$"
```

Display the list. Let the user pick one. Store as `DB_NAME`.

### Option B — New Vanilla Database

**Ask:** "Enter the new database name:"

Store as `DB_NAME`. No restore needed — Odoo will initialise it with `-d $DB_NAME -i base` on first run.

> ℹ️ Note: Append `-i base` to the final odoo-bin command when this option is chosen.

### Option C — Restore from ZIP

**Ask:**
1. "Enter the full path to the database ZIP file:"
2. "Enter the name for the restored database:"

Store as `DB_ZIP` and `DB_NAME`.

Run the restore:
```bash
# Drop if exists, then restore
dropdb --if-exists "$DB_NAME"
createdb "$DB_NAME"
# Extract and restore
TMP_DIR=$(mktemp -d)
unzip -q "$DB_ZIP" -d "$TMP_DIR"

# Handle .dump or dump file inside zip
DUMP_FILE=$(find "$TMP_DIR" -name "*.dump" -o -name "dump.sql" 2>/dev/null | head -1)
if [ -n "$DUMP_FILE" ]; then
    pg_restore -d "$DB_NAME" "$DUMP_FILE" 2>/dev/null || psql "$DB_NAME" < "$DUMP_FILE"
fi

# Restore filestore if present
FILESTORE=$(find "$TMP_DIR" -type d -name "filestore" 2>/dev/null | head -1)
if [ -n "$FILESTORE" ]; then
    mkdir -p ~/.local/share/Odoo/filestore/
    cp -r "$FILESTORE/$DB_NAME" ~/.local/share/Odoo/filestore/ 2>/dev/null || true
fi
rm -rf "$TMP_DIR"
echo "✅ Database restored: $DB_NAME"
```

Confirm success before continuing.

---

## Step 3 — Virtual Environment Selection

Scan for Python virtual environments:

```bash
# Common locations
find "$ODOO_ROOT" /opt /home -maxdepth 4 \( -name "activate" \) 2>/dev/null \
  | grep "bin/activate" | head -20

# Also check pyenv, conda
ls ~/.pyenv/versions/ 2>/dev/null
conda env list 2>/dev/null
```

Present the discovered environments. If none found, ask the user to enter the path manually.

**Ask:** "Which virtual environment should be used to run Odoo?"

Store:
- `VENV_PATH` — e.g. `/opt/odoo-17.0/venv`
- `PYTHON_BIN` — `$VENV_PATH/bin/python`

---

## Step 4 — Config File Detection & Confirmation

Search for `.conf` files in the Odoo root directory and common locations:

```bash
find "$ODOO_ROOT" /etc/odoo /etc -maxdepth 3 -name "*.conf" 2>/dev/null | head -10
```

**If exactly one `.conf` is found:** Propose it automatically.
```
Found config file: /opt/odoo-17.0/odoo.conf
Use this file? [Y/n]
```

**If multiple found:** List them and ask the user to choose.

**If none found:** Ask the user to enter the path manually or skip (no `--config` flag will be used).

Store as `CONF_FILE`.

### ⚠️ Addons Path Warning (show once)

After the config file is confirmed, display this warning **exactly once**:

```
⚠️  WARNING: Please verify that your addons_path in the .conf file is correct.
    Make sure all custom module directories are listed.
    Odoo will only load modules from paths configured in addons_path.
    
    To check: cat $CONF_FILE | grep addons_path
```

Then run and display the result:
```bash
grep "addons_path" "$CONF_FILE" || echo "(addons_path not found in config)"
```

Ask: "Does the addons_path look correct? [Y/n]"  
If N, open the file for editing or ask them to update it before continuing.

---

## Step 5 — Build & Execute the Launch Command

Assemble the command:

```bash
# Base command
CMD="$VENV_PATH/bin/python $ODOO_BIN -d $DB_NAME --config=$CONF_FILE"

# Add -i base for new vanilla database
if [ "$DB_MODE" = "new" ]; then
    CMD="$CMD -i base"
fi
```

Display the full command clearly **before** running it:

```
🚀 Starting Odoo with the following command:

  $CMD

Press Enter to confirm and start, or Ctrl+C to cancel.
```

Wait for confirmation, then execute:

```bash
source "$VENV_PATH/bin/activate"
eval "$CMD"
```

Stream the output to the user. Watch for common startup messages:
- `Odoo server is running` → ✅ success
- `address already in use` → port conflict, suggest `--xmlrpc-port=XXXX`
- `Could not find module` → addons_path issue, re-show the warning
- `psycopg2.OperationalError` → DB connection issue, check PostgreSQL credentials

---

## Summary of Stored Variables

| Variable    | Description                                  |
|-------------|----------------------------------------------|
| `ODOO_VERSION` | e.g. `17.0`                               |
| `ODOO_ROOT`    | Root folder of the Odoo installation      |
| `ODOO_BIN`     | Path to `odoo-bin`                        |
| `DB_NAME`      | Target database name                      |
| `DB_MODE`      | `existing`, `new`, or `restore`           |
| `DB_ZIP`       | Path to ZIP (restore mode only)           |
| `VENV_PATH`    | Virtual environment root                  |
| `CONF_FILE`    | Path to `.conf` file (may be empty)       |

---

## Error Handling

| Situation | Action |
|-----------|--------|
| `odoo-bin` not found | Ask user to confirm `ODOO_ROOT` manually |
| No PostgreSQL access | Prompt for DB user/password, retry |
| Port in use | Suggest `--xmlrpc-port=8070` (or next available) |
| Missing Python packages | Show `pip install -r requirements.txt` in the venv |
| Config file not found | Warn and offer to continue without `--config` |

---

## Tips

- Always activate the virtual environment **before** running `odoo-bin` to ensure the correct Python and packages are used.
- For production, consider appending `--workers=4 --max-cron-threads=1` to the command.
- To run in background: append `&` and optionally redirect to a log file `>> /var/log/odoo/odoo.log 2>&1`.
- To stop Odoo: `Ctrl+C` in terminal, or `kill $(lsof -t -i:8069)` if running in background.
