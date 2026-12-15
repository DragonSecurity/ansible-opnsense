# Changelog

## [0.3.0](https://github.com/DragonSecurity/ansible-opnsense/compare/v0.2.0...v0.3.0) (2026-12-15)


### Added

* item_info lists every item of any item module in its option form, for export and inventory adoption ([68c4719](https://github.com/DragonSecurity/ansible-opnsense/commit/68c4719c7f9e4cfe67cf8a58ca32ee0c1870f977))


### Fixed

* rule lookups skip search rows that are not stored items (26.7 automatic filter rules) instead of crashing ([68c4719](https://github.com/DragonSecurity/ansible-opnsense/commit/68c4719c7f9e4cfe67cf8a58ca32ee0c1870f977))


### Documentation

* show the release tarball URL as a pattern ([#13](https://github.com/DragonSecurity/ansible-opnsense/issues/13)) ([4605e74](https://github.com/DragonSecurity/ansible-opnsense/commit/4605e74987c7aa0fa0527bba751d6da68bc6bf2f))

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
