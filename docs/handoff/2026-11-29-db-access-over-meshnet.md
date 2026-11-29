# Handoff: Loick can't reach the database over Meshnet

> **Superseded (2026-11-29):** Meshnet was dropped in favour of a Cloudflare Access tunnel, which works (decision D-024). Kept for the record only. Nothing below needs doing.

**For:** the Claude Code agent on the PC that runs the Recherche Bas-Canada PostgreSQL database.
**From:** Loick's research setup (`loick333/forecasting-model`).
**Date:** 2026-11-29.

## Goal
Let Loick's research code connect **read-only** to the database over NordVPN Meshnet:

| Setting | Value |
|---|---|
| Host (this PC's Meshnet address) | 100.105.193.177 |
| Port | 5432 |
| Database | recherche_bas_canada |
| Role | research_loick_ro |
| Loick's Meshnet address (the client) | 100.88.7.186 |

The research only reads. Its sessions force `default_transaction_read_only = on`, cap every statement at 5 minutes, select explicit columns only (never `SELECT *`), and pull outside the 03:00 backup and the 07:00 morning report.

## The problem
From Loick's PC, a TCP connection to `100.105.193.177:5432` gets **no answer** (timeout). Ping gets no answer either, but Windows blocks ping by default, so that alone proves nothing.

**Already verified on Loick's side (2026-11-29):**
- His NordLynx adapter is up, with Meshnet address 100.88.7.186/10.
- Traffic to 100.105.193.177 is routed into the NordLynx tunnel (route 100.64.0.0/10).
- The Python driver is fine (psycopg 3.3.9 with bundled libpq 18). The timeout also happens with Windows' own `Test-NetConnection`, without Python.
- The connection fails **before** authentication: "connection timeout expired", not a password or `pg_hba` error.

So packets leave Loick's PC through Meshnet, and nothing answers. The cause is one of these, on this PC or in its Meshnet settings:
1. Loick's device isn't linked, or isn't allowed to reach this device, in this PC's Meshnet.
2. PostgreSQL doesn't listen on the Meshnet address (`listen_addresses`).
3. Windows Firewall blocks inbound TCP 5432 on the Meshnet interface.
4. `pg_hba.conf` has no entry for Loick's address. This would show as an authentication error rather than a timeout, but it has to be fixed anyway.

## Ground rules for this task
- **This touches production configuration.** Run the diagnostics in step A freely (they only read). **Show the owner the exact changes in step B, and get his OK, before applying any of them.**
- Keep access as narrow as possible: one database, one role, one client address. Don't expose PostgreSQL to the internet or the home network.
- Changing `listen_addresses` needs a **PostgreSQL restart**, which briefly interrupts the collectors and the dashboard. Do it between hourly runs, not around 03:00 or 07:00 Toronto time.
- Don't print or log passwords or `.env` values.

## A. Diagnose (read-only), in this order

**A1. Meshnet (NordVPN app, Meshnet tab)**

> **Observed 2026-11-29:** on this PC, Loick's device shows as **offline**, while Loick's app shows this device online. Fix this first:
> 1. Turn Meshnet off and on in this app. If that doesn't help, fully quit NordVPN from the tray and reopen it.
> 2. Check the NordVPN app is up to date and logged in.
> 3. Check no antivirus or firewall is blocking the NordVPN service.
> 4. If Loick's device still shows offline, remove the link and re-invite.
>
> Until Loick's device shows online here, nothing in steps B2 to B5 can be tested.
- Is this PC's own Meshnet address **100.105.193.177**? If not, report the real address: that's the one Loick must use.
- Is Loick's device (100.88.7.186) listed and online?
- In Loick's device's permissions on this PC, is **remote access** allowed? Without it, Meshnet drops his connections to this device.

**A2. This PC's Meshnet interface**
```powershell
Get-NetIPAddress -AddressFamily IPv4 | Where-Object InterfaceAlias -match 'Nord' | Format-Table InterfaceAlias, IPAddress, PrefixLength
Get-NetConnectionProfile | Format-Table InterfaceAlias, NetworkCategory
```

**A3. What PostgreSQL listens on**
```powershell
Get-NetTCPConnection -LocalPort 5432 -State Listen | Format-Table LocalAddress, LocalPort, OwningProcess
```
`127.0.0.1` / `::1` only means it listens on localhost only: that's cause 2. `0.0.0.0` or `100.105.193.177` is fine.

In `psql` as an admin:
```sql
SHOW listen_addresses;
SHOW config_file;
SHOW hba_file;
SHOW password_encryption;
```

**A4. Local test of the Meshnet address (doesn't leave this PC)**
```powershell
Test-NetConnection 100.105.193.177 -Port 5432
```
- `False`: cause 2 (Postgres isn't listening on that address).
- `True`, while Loick still times out: cause 1 (Meshnet permissions) or cause 3 (firewall).

**A5. Firewall rules for 5432**
```powershell
Get-NetFirewallPortFilter -Protocol TCP | Where-Object LocalPort -eq 5432 | Get-NetFirewallRule | Format-Table DisplayName, Enabled, Direction, Action, Profile
```

**A6. The role**
```sql
SELECT rolname, rolcanlogin, rolsuper, rolconfig FROM pg_roles WHERE rolname = 'research_loick_ro';
SELECT table_schema, table_name FROM information_schema.role_table_grants
WHERE grantee = 'research_loick_ro' AND privilege_type = 'SELECT' ORDER BY 1, 2;
```
`rolsuper` must be false, and the role must have SELECT only.

## B. Fix (propose to the owner first, then apply only what A showed is needed)

**B1. Meshnet:** allow remote access for Loick's device (100.88.7.186) in this PC's Meshnet permissions.

**B2. `listen_addresses`** in `postgresql.conf`:
```
listen_addresses = '*'
```
`'*'` is more robust than `'localhost,100.105.193.177'`. If the Meshnet adapter isn't up yet when PostgreSQL starts, a specific address fails to bind, and Postgres silently stays on localhost until the next restart. Access is still restricted by B3 and B4. Restart PostgreSQL afterwards (see the ground rules for timing).

**B3. `pg_hba.conf`:** add one line, above any broader `host` rules:
```
host    recherche_bas_canada    research_loick_ro    100.88.7.186/32    scram-sha-256
```
Use `md5` instead only if `password_encryption` is `md5`. Then reload (no restart needed): `SELECT pg_reload_conf();`

**B4. Windows Firewall:** allow 5432 from Loick's address only:
```powershell
New-NetFirewallRule -DisplayName "PostgreSQL 5432 from Loick (Meshnet)" -Direction Inbound -Protocol TCP -LocalPort 5432 -RemoteAddress 100.88.7.186 -Action Allow -Profile Any
```
`-Profile Any` is there because Windows often classes the NordLynx interface as a Public network.

**B5. The role, as a belt-and-braces check**
```sql
ALTER ROLE research_loick_ro SET default_transaction_read_only = on;
ALTER ROLE research_loick_ro SET statement_timeout = '5min';
```
- Grant SELECT only on the tables the research needs. The earlier `research_ro` export used 25 tables, and the same set is a good default.
- Don't grant access to encrypted buyer, billing or barcode columns, or to `.env`-derived data.

## C. Verify
1. On this PC: `Test-NetConnection 100.105.193.177 -Port 5432` → `True`.
2. Ask Loick to run, from his repo:
   ```
   .venv\Scripts\python -m scripts.check_connection
   ```
   Expected output: "Connected as research_loick_ro", "Session read-only: on", the list of readable tables, and no readable personal-data columns.
3. If Loick now gets an authentication error instead of a timeout, the network is fixed and only B3 (or the password) remains.

## D. What to send back to Loick
- The results of A1 to A6, especially this PC's real Meshnet address if it isn't 100.105.193.177.
- Which of B1 to B5 were applied, and when PostgreSQL was restarted.
- The list of tables `research_loick_ro` can read.
