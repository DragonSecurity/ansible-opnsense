# Changelog

## Unreleased

### Added

- `item_info`: lists every item of any item module (aliases, filter rules, host
  overrides, ...) in that module's own option form, with related items by name,
  defaults omitted, and OPNsense's built-in items and sensitive values left out.
  Its output can be fed straight back to the module, so it doubles as an export
  of an existing firewall into inventory.

### Fixed

- Looking up an item no longer fails when the search also lists rows that are
  not stored items. In 26.7 filter rule search includes the automatic rules
  (default deny, anti-lockout, sshlockout, ...); a managed rule with the same
  description as one of them made the lookup crash instead of skipping them.

## 0.2.0 (2026-12-15)

### Added

- `sequence` on `firewall_filter_rule` and on every NAT rule module
  (`firewall_dnat_rule`, `firewall_source_nat_rule`, `firewall_one_to_one_rule`,
  `firewall_npt_rule`), so playbooks can place rules. Without it OPNsense appends
  a new rule (highest existing sequence + 100). (#8)
- Every other auto-numbered field the generator used to skip is now an optional
  integer option, assigned by OPNsense when unset: `dnsmasq_domain` sequence,
  Kea `subnet_id`, interface `deviceId` (loopback, tap, VXLAN), WireGuard
  `instance`, captive portal `zoneid` and the Caddy layer4 `Sequence`. (#8)
- Releases: a `vX.Y.Z` tag on `main` publishes the built collection and its
  `SHA256SUMS` as a GitHub release. (#5)

## 0.1.0 (2026-12-14)

First release: 270 modules generated from the OPNsense 26.7.11 core and plugins
source (item CRUD and settings pages), plus the hand-written `plugin`, `ping`
and `reload` modules. Targets OPNsense 26.7 and ansible-core 2.20+.
