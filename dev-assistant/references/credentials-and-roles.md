# Credentials & Role Detection

## Credentials

**ALWAYS request credentials from the user at startup.** DO NOT look for preconfigured environment variables.

| Credential | Required | Default | Description |
|---|---|---|---|
| **User** | **Yes** | - | User's email (login) |
| **API Key** | **Yes** | - | User's API Key |
| URL | No | `https://www.indaws.es` | Odoo server |
| Database | No | `master` | DB name |
| Version | No | `19.0` | Odoo version |

### Request credentials
```
I need your connection credentials for the corporate Odoo.
1. User (your email): [REQUIRED]
2. API Key: [REQUIRED]
Default values: URL=https://www.indaws.es, DB=master, Version=19.0
The API Key is generated in Odoo: Preferences > Security > API Keys
```

### Configure variables
```bash
export ODOO_CORPORATE_URL="${URL:-https://www.indaws.es}"
export ODOO_CORPORATE_DB="${DB:-master}"
export ODOO_CORPORATE_USER="<email>"
export ODOO_CORPORATE_KEY="<api_key>"
export ODOO_CORPORATE_VERSION="${VERSION:-19.0}"
```

### Startup flow
1. Request credentials (user + API Key required)
2. Apply defaults for URL, DB, version
3. Export variables
4. Ask role → show welcome

---

## Role Detection

Ask at startup with AskUserQuestion:

| Role | Typical requests |
|---|---|
| **Developer** | Their hours report, own planning, task info |
| **Team Leader** | Team report, member timesheets, comparison |
| **CTO** | Global department report, by team, by project, any employee |

### Welcome Messages

**Developer:**
- Your hours report / Your planning / Your tasks

**Team Leader:**
- Your or team planning / Team timesheets / Team report / Project

**CTO:**
- Global report / By team / By project / Individual timesheets
