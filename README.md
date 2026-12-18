# dragonsecurity.opnsense

Ansible collection that manages OPNsense firewalls through the OPNsense REST
API. It targets **OPNsense 26.7** and needs no Python packages beyond
`ansible-core` (2.20 or later; CI tests 2.20, 2.21 and 2.22).

Almost every module is **generated from the OPNsense 26.7.11 source**: the API
controllers, model XML and form XML of `opnsense/core` and `opnsense/plugins`.
Field names, types, choices and help text therefore come from OPNsense itself,
and every module behaves the same way. [`docs/coverage.md`](docs/coverage.md)
lists every module, its endpoint, how it identifies items, and what was left
out and why.

| | Modules |
|---|---|
| Core items (aliases, rules, NAT, routes, gateways, VLANs, VIPs, Unbound, Kea, IPsec, OpenVPN, WireGuard, users, certificates, cron, ...) | 78 |
| Core settings pages (Unbound, Dnsmasq, Kea, IDS, IPsec, Monit, syslog, HA sync, ...) | 16 |
| Plugins (HAProxy, ACME, FRR, Nginx, Caddy, Tailscale, Postfix, ... items and settings) | 177 |
| Hand-written: `plugin` (install/remove plugins), `firmware` (updates), `snapshot` (ZFS snapshots), `item_info` (export), `ping` (connection check), `reload` (apply as a handler) | 6 |

## Installation

Releases are tagged `vX.Y.Z` and published on
[GitHub Releases](https://github.com/DragonSecurity/ansible-opnsense/releases),
not on Ansible Galaxy. Pin a release in `requirements.yml`:

```yaml
collections:
  - name: https://github.com/DragonSecurity/ansible-opnsense.git
    type: git
    version: v0.3.0  # x-release-please-version
```

```sh
ansible-galaxy collection install -r requirements.yml
```

`version` is the release tag, so it keeps its leading `v`. This builds the
collection from the tag on the controller and needs `git` there.

To install the exact artifact the release workflow built instead (no `git`
needed, and `SHA256SUMS` alongside to verify it), use the release tarball;
each release's notes give the exact entry:

```yaml
collections:
  - name: https://github.com/DragonSecurity/ansible-opnsense/releases/download/vX.Y.Z/dragonsecurity-opnsense-X.Y.Z.tar.gz
    type: url
```

`requirements.yml` is not templated, so the version cannot be written once and
spliced into that URL.

Releases are made by [release-please](https://github.com/googleapis/release-please):
it keeps a `chore(release): X.Y.Z` pull request open, built from the conventional
commit titles merged to `main` (`feat:` bumps the minor version before 1.0, `fix:`
the patch). Merging that pull request tags the release, and
`.github/workflows/release.yml` builds the collection and attaches it with its
`SHA256SUMS`. Never bump `galaxy.yml` or tag by hand.

## Connection options

Every module takes the same connection options. Set them once with the
`all` action group:

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/dragonsecurity.opnsense.all:
      firewall: "{{ opnsense_api_host }}"
      api_credential_file: "{{ playbook_dir }}/../.secret/opn.key"
      ssl_verify: true
```

| Option | Notes |
|---|---|
| `firewall` | hostname/IP of the web GUI |
| `api_port` | default `443` |
| `api_credential_file` | the `key=`/`secret=` file OPNsense offers when creating a key |
| `api_key` / `api_secret` | or `OPNSENSE_API_KEY` / `OPNSENSE_API_SECRET` |
| `ssl_verify`, `ssl_ca_file` | TLS verification |
| `api_timeout` | seconds per request, default `30` |

## Item modules

One module per kind of list item: `alias`, `firewall_filter_rule`,
`unbound_host_override`, `kea_dhcpv4_reservation`, `haproxy_backend`, ...

```yaml
- dragonsecurity.opnsense.unbound_host_override:
    hostname: nas
    domain: home.example
    server: 192.0.2.10

- dragonsecurity.opnsense.firewall_filter_rule:
    description: allow LAN to HTTPS      # identifies the rule
    interface: [LAN]                     # option key (lan) or display name
    action: pass
    protocol: TCP
    destination_port: '443'
    categories: [web]                    # related items by name
```

* **Identity.** Each module finds the existing item by its key options (see
  `match` in the module docs, and `docs/coverage.md`). Keys come from the
  model's uniqueness constraints, else `name`, else the description. Items with
  no natural identity (rules, cron jobs, ...) are matched on their description,
  so give each one a unique description. Override with `match: [opt, ...]`.
  Key options left unset fall back to their OPNsense default.
* **Partial management.** Only options you set are compared and written;
  everything else keeps its value on the firewall.
* **Option lists** accept either the option key or its exact display name
  (`LAN` or `lan`); relation fields accept the related item's name and the diff
  shows names, not UUIDs. Values not in the list are passed to OPNsense, whose
  validation reports anything invalid by option name.
* **Write-only secrets** (password fields OPNsense never returns) are sent on
  create; `update_secrets: always` sends them on every run, which then always
  reports a change. Sensitive values are hidden in logs and diffs.
* **Apply.** A change calls the page's apply endpoint (`reconfigure`/`apply`).
  In a loop, pass `reload: false` and apply once with the `reload` module as a
  handler:

  ```yaml
  handlers:
    - name: Apply Unbound
      dragonsecurity.opnsense.reload:
        target: unbound_host_override
  ```

## Settings modules

One module per settings page, with nested options that mirror the page's
sections. Only the leaves you set are compared and written.

```yaml
- dragonsecurity.opnsense.unbound_settings:
    general:
      port: 53
      dnssec: true
    advanced:
      hideversion: true
```

## Plugins

`plugin` installs or removes plugin packages through the firmware API and waits
for each job to finish, confirming the result against the installed list:

```yaml
- dragonsecurity.opnsense.plugin:
    name: [os-node_exporter, os-qemu-guest-agent]
```

Names are checked against the firmware's plugin list first, so a typo fails
before anything changes. `reboot_required` is returned when the firmware asks
for one; the module never reboots.

## Updates and snapshots

`firmware` updates OPNsense within its release series (26.7.11p1 to 26.7.11p2)
and waits for the update, and any reboot, to finish. An update that reboots
the firewall fails unless `reboot: true` is set. `snapshot` manages ZFS boot
environments, so a way back can be made first:

```yaml
- dragonsecurity.opnsense.snapshot:
    name: before-update
- dragonsecurity.opnsense.firmware:
    reboot: true
```

`state: checked` only reports what is available. Moving to the next series
(26.7 to 27.1) is left to a person; `upgrade_available` says when it is offered.

## Check mode, diff, connection check

All modules support check mode and diff. `ping` makes one read-only request,
so a playbook fails once, clearly, when the firewall is unreachable, the key is
rejected or the API user lacks a privilege:

```yaml
- dragonsecurity.opnsense.ping:
    path: firewall/alias/searchItem
    method: POST
```

## Limitations

* **No rule rollback.** OPNsense 26.7 removed the filter savepoint/rollback API,
  so a rule that cuts off the API cannot be undone automatically. Test rule
  changes with `--check --diff` and keep console access.
* **Tested live, all but three.** Every module has run against a 26.7.11
  firewall with its plugin installed: create, read back, update and delete for
  items, change and restore for settings pages. Not run: `interfaces_lagg` and
  `interfaces_wireless` (need spare or wireless network cards) and `bind_record`
  (needs a zone, which no module manages yet).
* **Plugin quirks the modules cannot fix.** os-nginx 26.7 leaves the old rows
  behind on every edit of an SNI forward or IP ACL, and they keep the upstream
  they name from being deleted. Some settings pages (Beats, Cloudflared) accept
  no empty value again once saved.
* **Some plugins have no API.** os-gdrive-backup is configured only through
  System > Configuration > Backups; os-cpu-microcode-*, os-debug, os-dmidecode
  and os-smart have nothing to configure. `plugin` installs them all.
* **Left out on purpose:** read-only/volatile fields (counters, timestamps),
  audit metadata, auto-numbered fields, item lists nested inside items, and
  action endpoints (diagnostics, series upgrades, service start/stop). See
  `docs/coverage.md`.

## Regenerating

```sh
tools/regenerate.sh            # release in tools/OPNSENSE_VERSION
```

fetches `opnsense/core` and `opnsense/plugins` at that tag into the git-ignored
`.scratch/upstream/` and rewrites every file marked `GENERATED`, plus
`meta/runtime.yml`, `plugins/module_utils/apply_targets.py`,
`tests/sanity/ignore-*.txt` and `docs/coverage.md`. Knowledge the source does
not state (keys for items without one, module names, custom field types) lives
in [`tools/overrides.yml`](tools/overrides.yml). Never edit a generated module;
change the overrides or the generator and regenerate. The generator runs in its
own virtualenv (`.scratch/venv`, from `tools/requirements.txt`) and parses the
downloaded upstream XML only with `defusedxml`.

## Development

```sh
# sanity and unit tests need the collection under ansible_collections/<ns>/<name>/
D=.scratch/ac/ansible_collections/dragonsecurity/opnsense
rm -rf .scratch/ac && mkdir -p $D && rsync -a --exclude .scratch --exclude tools ./ $D/
cd $D && git init -q . && git add -A
ansible-test sanity --python 3.14
ansible-test units --venv --requirements --python 3.14
```

## Licence

Apache License 2.0 (see `LICENSE`). This is a clean-room implementation written against the OPNsense API and
the OPNsense source (BSD-2-Clause). It contains no code from other OPNsense
collections.
