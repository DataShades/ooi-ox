# SysAdmin guide

This guide is for whoever **installs, configures, and operates an OOI server** — an OX
(Observer Experience) node such as `dev.opendata.ai`. It covers the install, the
configuration and secrets, the **managed state lifecycle**, day-2 devops, backup, patching,
resetting, and troubleshooting.

!!! info "Reference vs guide"
    The exhaustive, version-pinned step-by-step lives in the repo at
    [`ooi_network/deploy/INSTALL-alpha10.md`](https://bitbucket.org/link-digital-development/ooi-ox/src/master/ooi_network/deploy/INSTALL-alpha10.md)
    (referred to below as **INSTALL §N**) and `UPGRADE-*`. This guide is the orienting
    narrative — the *why* and the *lifecycle*; reach for INSTALL for the exact commands.

---

## 1. Architecture at a glance

An OOI server is four processes behind nginx, plus Postgres. Only nginx is public.

| Process | Bind | Public? | Role |
|---|---|---|---|
| nginx | `0.0.0.0:443` | **yes** (TLS) | the `[EXO]` transport boundary; reverse proxy |
| Dashboard (`dashboard.py`) | `127.0.0.1:8050` | via nginx | the public surface — serves `/capture`, `/chat`, `/alu`, `/history`, `/relativity`, `/console`; proxies the public + token-gated admin calls to the SoA |
| Gateway (`websockets`) | `127.0.0.1:8765` | via nginx `/ws` | the `[ENDO]` node mesh (chat + echo swarm) |
| SoA (`uvicorn`) | `127.0.0.1:8000` | **no** | the genesis seed; experiment + grant registries; the `[EXO]` admin endpoints |
| PostgreSQL | `127.0.0.1:5432` | **no** | the `[EXO]` ontological anchor — **substrate physics only** |

Two things to internalise:

- **`[EXO]` vs `[ENDO]`.** `[EXO]` is the god-level control plane (genesis, enable/disable,
  grants, the boundary token) — localhost-only and bearer-token protected. `[ENDO]` is the
  pure causal interior (the mesh, the experiments' physics). The SoA never faces the public
  directly; the dashboard proxies the few public endpoints.
- **Where state lives.** Postgres holds *only* substrate physics — never users, identities,
  images, proof sets, or the seed. Everything operator-facing is on the **filesystem**
  (§4): captures, CKAN proof sets, and the **durable control plane**.

---

## 2. Install & first boot

Prereqs: a small Linux host (EC2-class), Python 3.11, PostgreSQL, nginx with TLS.

```bash
# 1. service user + clone + venv
sudo useradd -r -m -d /opt/ooi-ox ooi
sudo -u ooi git clone <bitbucket-url> /opt/ooi-ox && cd /opt/ooi-ox
sudo -u ooi python3.11 -m venv .venv
sudo -u ooi .venv/bin/pip install -e .[ingress,fast]   # qrcode, psycopg, gunicorn, gmpy2

# 2. Postgres (the physics anchor — keep it localhost)
#    CREATE DATABASE ooi_ox; CREATE USER ooi WITH PASSWORD '****'; GRANT ALL ...
#    the dashboard auto-creates the physics tables on first connect.

# 3. persistent filesystem stores (outside the repo, so they survive re-clones)
sudo install -d -o ooi -g ooi /var/lib/ooi-ox/captures
sudo install -d -o ooi -g ooi /var/lib/ooi-ox/ckan_dummy
sudo install -d -o ooi -g ooi /var/lib/ooi-ox/state
```

Then the two systemd services and the nginx vhost (the unit files + server block are in
INSTALL §5–§7): `ooi-network.service` (SoA + gateway) and `ooi-dashboard.service`. All
frontends are **served from the source tree** — the clone is all you need; no build step.

Verify first boot: `systemctl status ooi-network ooi-dashboard`, then
`curl -sI https://<host>/ | grep -i strict-transport` and `curl -sI https://<host>/console`
(INSTALL §9).

---

## 3. Configuration & secrets

Secrets live in a root-owned EnvironmentFile, **never** in the unit file (world-readable) or
shell history:

```bash
sudo install -d -m 750 -o root -g ooi /etc/ooi-ox
sudo install -m 640 -o root -g ooi /dev/null /etc/ooi-ox/ooi-network.env
# edit it — one KEY=VALUE per line, LF endings, NO surrounding quotes
```

!!! warning "LF + unquoted, always"
    A trailing CR (from a Windows-edited file) or surrounding quotes will silently corrupt a
    token. Read it back with a **safe read**, never `source`:
    ```bash
    TOKEN=$(grep '^OOI_BOUNDARY_TOKEN=' /etc/ooi-ox/ooi-network.env | cut -d= -f2- | tr -d '\r"')
    ```

The variables you'll set:

| variable | where | purpose |
|---|---|---|
| `OOI_BOUNDARY_TOKEN` | EnvironmentFile (secret) | the `[EXO]` bearer for all admin calls |
| `OOI_STATE_DIR` | `ooi-network` | the durable control-plane snapshot (§4) — **set in production** |
| `OOI_CAPTURE_DIR` | **both** services | participant images (must agree) |
| `OOI_CKAN_DUMMY_DIR` | `ooi-network` | the simulated CKAN node (when no live portal) |
| `OOI_CKAN_URL` / `OOI_CKAN_ORG` | `ooi-network` | the live CKAN portal + org |
| `OOI_CKAN_AUTH_HEADER` | `ooi-network` | the header CKAN reads the token from (`Authorization` default; some read `X-CKAN-API-Key`) |
| `OOI_CKAN_LICENSE` | `ooi-network` | dataset license id (default `cc-by`) |
| `OOI_CKAN_API_KEY` / `OOI_CKAN_<ROLE>_TOKEN` | EnvironmentFile (secret) | the publish token(s) — see INSTALL §5.1 |
| `OOI_VDF_MODE=process` | `ooi-network` | multi-core VDF on a multi-vCPU host |

Validate the CKAN side without publishing anything:
`python -m daemon.ckan_publish --doctor` (a non-mutating config → reachable → auth+org ladder;
also at `/console` → **CKAN portal** → *Run doctor*). See INSTALL §8e.

---

## 4. State lifecycle & managed dependencies

**This is the part that's new to operators in Alpha 10.** The server-owner's control plane —
enablement, grant envelopes, and the live experiments — is now **durable**: it persists to
`OOI_STATE_DIR/control.json` and is **restored on boot**.

!!! note "Responsibility & trust (RACI)"
    Enablement + grants are how you exercise **RACI over experiments**: you are **R**esponsible for what
    loads and **A**ccountable for what your server runs. When an experiment's distributed operation draws
    on other nodes, **C**onsult them; **I**nform peers of what you run. This is the server-level face of
    the [Responsibility & trust model](../concepts/responsibility-and-trust.md) — the model the **beta
    release is judged fit against**.

!!! danger "Restart restores; it does not refresh"
    Since the control plane is durable, a plain restart brings back the prior experiments and
    grants. To genuinely start clean you must **reset** (below) — a restart alone won't do it.
    In production, **set a persistent `OOI_STATE_DIR`** and treat it as operator data.

The lifecycle of an experiment:

```
enable (server-owner)  →  grant the knobs  →  genesis an instance  →  run / observe  →  retire
```

- **Deny-by-default.** An experiment must be **enabled** before it can be genesis'd; each
  configurable knob is bounded by a **grant** (open / bounded / locked / denied). Driven from
  `/console` or the `[EXO]` admin endpoints. Spec: the settings-and-grants design doc.
- **Epoch Reset** — `POST /admin/reset` is the deliberate wipe. It **clears** all live
  experiments, all enablement + grants, and the durable snapshot; it **preserves** the
  boundary token, every env var, and the genesis `root_seed` (the crypto re-derives from it).
  ```bash
  curl -X POST http://127.0.0.1:8000/admin/reset -H "Authorization: Bearer $TOKEN"
  ```
- **One-command fresh test slate** — `ooi_network/bin/ooi-fresh-slate.py` does Epoch Reset →
  enable + open-grant every experiment → genesis one of each, in dependency order. Run it as
  **root** on the host:
  ```bash
  /opt/ooi-ox/.venv/bin/python ooi_network/bin/ooi-fresh-slate.py        # --dry-run to preview
  ```
  Flags pick the editions (`--holo`, `--alu-stages`, `--history-source`, `--purge`, …). See
  INSTALL §10.1.

---

## 5. Day-2 operations

```bash
sudo systemctl restart ooi-network ooi-dashboard     # after a pull / config change
sudo systemctl status  ooi-network ooi-dashboard
sudo journalctl -u ooi-network -f                    # live logs (SoA + gateway)
sudo journalctl -u ooi-dashboard -f
```

- The **VDF worker pool** is multi-core when `OOI_VDF_MODE=process`; size the host's vCPUs to
  the expected `[EXO]` ingress load.
- After any EnvironmentFile change, **restart** the affected service (systemd re-reads the
  file on restart, not on reload).

---

## 6. Backup & restore

Back up these, as operator data:

| what | where | why |
|---|---|---|
| **the EnvironmentFile** | `/etc/ooi-ox/ooi-network.env` | the boundary token + CKAN secrets — the crown jewels |
| **the durable control plane** | `OOI_STATE_DIR/control.json` | enablement + grants + live experiments |
| captures + datasets | `OOI_CAPTURE_DIR` | participant data |
| CKAN proof sets | `OOI_CKAN_DUMMY_DIR` | offline proof packages (if not live-publishing) |
| the causal ledger | the ledger files | the physics event log |
| Postgres | `ooi_ox` db | the substrate physics anchor |

The crypto is **not** in any snapshot — it re-derives deterministically from the genesis
`root_seed` on boot, so protecting the seed + the boundary token is what matters. Restore is
the reverse: restore the EnvironmentFile + `OOI_STATE_DIR` + the stores, then start the
services; the durable snapshot rehydrates the console state and running experiments.

---

## 7. Patching & upgrading

```bash
cd /opt/ooi-ox && sudo -u ooi git pull
sudo systemctl restart ooi-network ooi-dashboard
```

Within an alpha line this is usually a pull + restart. Cross-version, follow the matching
`UPGRADE-*.md` and read its **State Migration** section — every change that touches the
durable control plane, the env contract, or the API documents its migration there. (When you
contribute server-side changes, add a State Migration section; see the Contributor guide.)

---

## 8. Resetting — which tool

| you want | use |
|---|---|
| a clean control plane, keep the disk artifacts | **Epoch Reset** (`POST /admin/reset`) |
| a clean slate **with one of each experiment running** | **`ooi-fresh-slate.py`** (§4) |
| a *pristine disk* too (wipe captures + ckan_dummy) | `ooi-fresh-slate.py --purge blobs` (or stop services + `rm` the dirs) |
| tear down a single experiment | `POST /admin/experiment/{id}/retire` |

---

## 9. Troubleshooting

- **CKAN export shows `error`** → run `python -m daemon.ckan_publish --doctor`. The
  `auth_and_org` rung distinguishes *token rejected / anonymous* (wrong header — set
  `OOI_CKAN_AUTH_HEADER=X-CKAN-API-Key`) from *org-not-writable* (make the user an Editor of
  the org). A `license` error means set `OOI_CKAN_LICENSE`. (INSTALL §8e.)
- **An experiment won't genesis (409)** → it isn't **enabled**; enable it first (deny-by-default).
- **State didn't survive a restart** → `OOI_STATE_DIR` isn't set (state defaulted into the repo).
- **A token authenticates as nobody** → the EnvironmentFile has CRLF/quotes, or the value is
  the username/token-name rather than the secret token. Keep it LF + unquoted.
- **Tokens leaked into a shell** → never `echo`/`source`; use the safe-read and pipe straight
  into the request.

---

*Next: the [End User guide](user.md) (using the experiments) and the
[Maintainer guide](maintainer.md) (participating via `opendata.ly`).*
