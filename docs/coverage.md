# Coverage (OPNsense 26.7.11)

270 modules generated. Hand-written: ping, plugin, reload.

| Module | Endpoint | Identified by | Applied with |
|---|---|---|---|
| `acmeclient_settings` | `acmeclient/settings/get+set` | _settings_ | `acmeclient/service/reconfigure` |
| `alias` | `firewall/alias/*Item` | name | `firewall/alias/reconfigure` |
| `alias_settings` | `firewall/alias/get+set` | _settings_ | `firewall/alias/reconfigure` |
| `apcupsd_settings` | `apcupsd/settings/get+set` | _settings_ | `apcupsd/service/reconfigure` |
| `auth_group` | `auth/group/*` | name | `-` |
| `auth_user` | `auth/user/*` | name | `-` |
| `beats_settings` | `beats/settings/get+set` | _settings_ | `beats/service/reconfigure` |
| `bind_acl` | `bind/acl/*Acl` | name | `bind/service/reconfigure` |
| `bind_dnsbl_settings` | `bind/dnsbl/get+set` | _settings_ | `bind/service/reconfigure` |
| `bind_record` | `bind/record/*Record` | name | `bind/service/reconfigure` |
| `bind_settings` | `bind/general/get+set` | _settings_ | `bind/service/reconfigure` |
| `caddy_reverse_proxy_access_list` | `caddy/reverse_proxy/*AccessList` | description | `caddy/service/reconfigure` |
| `caddy_reverse_proxy_basic_auth` | `caddy/reverse_proxy/*BasicAuth` | description | `caddy/service/reconfigure` |
| `caddy_reverse_proxy_handle` | `caddy/reverse_proxy/*Handle` | description | `caddy/service/reconfigure` |
| `caddy_reverse_proxy_header` | `caddy/reverse_proxy/*Header` | description | `caddy/service/reconfigure` |
| `caddy_reverse_proxy_layer4` | `caddy/reverse_proxy/*Layer4` | description | `caddy/service/reconfigure` |
| `caddy_reverse_proxy_layer4_openvpn` | `caddy/reverse_proxy/*Layer4Openvpn` | description | `caddy/service/reconfigure` |
| `caddy_reverse_proxy_reverse_proxy` | `caddy/reverse_proxy/*ReverseProxy` | description | `caddy/service/reconfigure` |
| `caddy_reverse_proxy_subdomain` | `caddy/reverse_proxy/*Subdomain` | description | `caddy/service/reconfigure` |
| `caddy_settings` | `caddy/general/get+set` | _settings_ | `caddy/service/reconfigure` |
| `captiveportal_zone` | `captiveportal/settings/*Zone` | description | `captiveportal/service/reconfigure` |
| `chrony_settings` | `chrony/general/get+set` | _settings_ | `chrony/service/reconfigure` |
| `cicap_antivirus_settings` | `cicap/antivirus/get+set` | _settings_ | `cicap/service/reconfigure` |
| `cicap_settings` | `cicap/general/get+set` | _settings_ | `cicap/service/reconfigure` |
| `clamav_settings` | `clamav/general/get+set` | _settings_ | `clamav/service/reconfigure` |
| `clamav_url` | `clamav/url/*Url` | name | `clamav/service/reconfigure` |
| `cloudflared_settings` | `cloudflared/settings/get+set` | _settings_ | `cloudflared/service/reconfigure` |
| `cron_job` | `cron/settings/*Job` | description | `cron/service/reconfigure` |
| `crowdsec_settings` | `crowdsec/general/get+set` | _settings_ | `crowdsec/service/reconfigure` |
| `dhcrelay_dest` | `dhcrelay/settings/*Dest` | name | `dhcrelay/service/reconfigure` |
| `dhcrelay_relay` | `dhcrelay/settings/*Relay` | interface | `dhcrelay/service/reconfigure` |
| `diagnostics_live_view_template` | `diagnostics/lvtemplate/*Item` | name | `-` |
| `dnscryptproxy_cloak` | `dnscryptproxy/cloak/*Cloak` | name | `dnscryptproxy/service/reconfigure` |
| `dnscryptproxy_dnsbl_settings` | `dnscryptproxy/dnsbl/get+set` | _settings_ | `dnscryptproxy/service/reconfigure` |
| `dnscryptproxy_forward` | `dnscryptproxy/forward/*Forward` | domain | `dnscryptproxy/service/reconfigure` |
| `dnscryptproxy_server` | `dnscryptproxy/server/*Server` | name | `dnscryptproxy/service/reconfigure` |
| `dnscryptproxy_settings` | `dnscryptproxy/general/get+set` | _settings_ | `dnscryptproxy/service/reconfigure` |
| `dnscryptproxy_whitelist` | `dnscryptproxy/whitelist/*Whitelist` | name | `dnscryptproxy/service/reconfigure` |
| `dnsmasq_boot` | `dnsmasq/settings/*Boot` | description | `dnsmasq/service/reconfigure` |
| `dnsmasq_domain` | `dnsmasq/settings/*Domain` | domain, ip | `dnsmasq/service/reconfigure` |
| `dnsmasq_host` | `dnsmasq/settings/*Host` | host, domain | `dnsmasq/service/reconfigure` |
| `dnsmasq_option` | `dnsmasq/settings/*Option` | description | `dnsmasq/service/reconfigure` |
| `dnsmasq_range` | `dnsmasq/settings/*Range` | interface, start_addr | `dnsmasq/service/reconfigure` |
| `dnsmasq_settings` | `dnsmasq/settings/get+set` | _settings_ | `dnsmasq/service/reconfigure` |
| `dnsmasq_tag` | `dnsmasq/settings/*Tag` | tag | `dnsmasq/service/reconfigure` |
| `dyndns_accounts` | `dyndns/accounts/*Item` | description | `dyndns/service/reconfigure` |
| `dyndns_settings` | `dyndns/settings/get+set` | _settings_ | `dyndns/service/reconfigure` |
| `firewall_category` | `firewall/category/*Item` | name | `-` |
| `firewall_dnat_rule` | `firewall/d_nat/*Rule` | descr | `firewall/d_nat/apply` |
| `firewall_filter_rule` | `firewall/filter/*Rule` | description | `firewall/filter/apply` |
| `firewall_group` | `firewall/group/*Item` | ifname | `firewall/group/reconfigure` |
| `firewall_npt_rule` | `firewall/npt/*Rule` | description | `firewall/npt/apply` |
| `firewall_one_to_one_rule` | `firewall/one_to_one/*Rule` | description | `firewall/one_to_one/apply` |
| `firewall_source_nat_rule` | `firewall/source_nat/*Rule` | description | `firewall/source_nat/apply` |
| `freeradius_avpair` | `freeradius/avpair/*Avpair` | name | `freeradius/service/reconfigure` |
| `freeradius_dhcp` | `freeradius/dhcp/*Dhcp` | _`match` required_ | `freeradius/service/reconfigure` |
| `freeradius_ldap_settings` | `freeradius/ldap/get+set` | _settings_ | `freeradius/service/reconfigure` |
| `freeradius_lease` | `freeradius/lease/*Lease` | mac | `freeradius/service/reconfigure` |
| `frr_bfd_neighbor` | `quagga/bfd/*Neighbor` | description | `quagga/service/reconfigure` |
| `frr_bfd_settings` | `quagga/bfd/get+set` | _settings_ | `quagga/service/reconfigure` |
| `frr_bgp_aspath` | `quagga/bgp/*Aspath` | description | `quagga/service/reconfigure` |
| `frr_bgp_communitylist` | `quagga/bgp/*Communitylist` | description | `quagga/service/reconfigure` |
| `frr_bgp_neighbor` | `quagga/bgp/*Neighbor` | description | `quagga/service/reconfigure` |
| `frr_bgp_peergroup` | `quagga/bgp/*Peergroup` | name | `quagga/service/reconfigure` |
| `frr_bgp_prefixlist` | `quagga/bgp/*Prefixlist` | name | `quagga/service/reconfigure` |
| `frr_bgp_redistribution` | `quagga/bgp/*Redistribution` | description | `quagga/service/reconfigure` |
| `frr_bgp_routemap` | `quagga/bgp/*Routemap` | name | `quagga/service/reconfigure` |
| `frr_bgp_settings` | `quagga/bgp/get+set` | _settings_ | `quagga/service/reconfigure` |
| `frr_ospf6_area` | `quagga/ospf6settings/*Area` | id | `quagga/service/reconfigure` |
| `frr_ospf6_interface` | `quagga/ospf6settings/*Interface` | interfacename | `quagga/service/reconfigure` |
| `frr_ospf6_prefixlist` | `quagga/ospf6settings/*Prefixlist` | name | `quagga/service/reconfigure` |
| `frr_ospf6_redistribution` | `quagga/ospf6settings/*Redistribution` | description | `quagga/service/reconfigure` |
| `frr_ospf6_routemap` | `quagga/ospf6settings/*Routemap` | name | `quagga/service/reconfigure` |
| `frr_ospf6_settings` | `quagga/ospf6settings/get+set` | _settings_ | `quagga/service/reconfigure` |
| `frr_ospf_area` | `quagga/ospfsettings/*Area` | id | `quagga/service/reconfigure` |
| `frr_ospf_interface` | `quagga/ospfsettings/*Interface` | interfacename | `quagga/service/reconfigure` |
| `frr_ospf_neighbor` | `quagga/ospfsettings/*Neighbor` | description | `quagga/service/reconfigure` |
| `frr_ospf_network` | `quagga/ospfsettings/*Network` | ipaddr, netmask | `quagga/service/reconfigure` |
| `frr_ospf_prefixlist` | `quagga/ospfsettings/*Prefixlist` | name | `quagga/service/reconfigure` |
| `frr_ospf_redistribution` | `quagga/ospfsettings/*Redistribution` | description | `quagga/service/reconfigure` |
| `frr_ospf_routemap` | `quagga/ospfsettings/*Routemap` | name | `quagga/service/reconfigure` |
| `frr_ospf_settings` | `quagga/ospfsettings/get+set` | _settings_ | `quagga/service/reconfigure` |
| `frr_rip_settings` | `quagga/rip/get+set` | _settings_ | `quagga/service/reconfigure` |
| `frr_settings` | `quagga/general/get+set` | _settings_ | `quagga/service/reconfigure` |
| `frr_static_route` | `quagga/static/*Route` | network, gateway | `quagga/service/reconfigure` |
| `frr_static_settings` | `quagga/static/get+set` | _settings_ | `quagga/service/reconfigure` |
| `gateway` | `routing/settings/*Gateway` | name | `routing/settings/reconfigure` |
| `gateway_group` | `routing/group_settings/*` | name | `routing/group_settings/reconfigure` |
| `haproxy_acl` | `haproxy/settings/*Acl` | name | `haproxy/service/reconfigure` |
| `haproxy_action` | `haproxy/settings/*Action` | name | `haproxy/service/reconfigure` |
| `haproxy_backend` | `haproxy/settings/*Backend` | name | `haproxy/service/reconfigure` |
| `haproxy_cpu` | `haproxy/settings/*Cpu` | name | `haproxy/service/reconfigure` |
| `haproxy_errorfile` | `haproxy/settings/*Errorfile` | name | `haproxy/service/reconfigure` |
| `haproxy_fcgi` | `haproxy/settings/*Fcgi` | name | `haproxy/service/reconfigure` |
| `haproxy_frontend` | `haproxy/settings/*Frontend` | name | `haproxy/service/reconfigure` |
| `haproxy_group` | `haproxy/settings/*Group` | name | `haproxy/service/reconfigure` |
| `haproxy_healthcheck` | `haproxy/settings/*Healthcheck` | name | `haproxy/service/reconfigure` |
| `haproxy_lua` | `haproxy/settings/*Lua` | name | `haproxy/service/reconfigure` |
| `haproxy_mailer` | `haproxy/settings/*mailer` | name | `haproxy/service/reconfigure` |
| `haproxy_mapfile` | `haproxy/settings/*Mapfile` | name | `haproxy/service/reconfigure` |
| `haproxy_resolver` | `haproxy/settings/*resolver` | name | `haproxy/service/reconfigure` |
| `haproxy_server` | `haproxy/settings/*Server` | name | `haproxy/service/reconfigure` |
| `haproxy_settings` | `haproxy/settings/get+set` | _settings_ | `haproxy/service/reconfigure` |
| `haproxy_user` | `haproxy/settings/*User` | name | `haproxy/service/reconfigure` |
| `hasync_settings` | `core/hasync/get+set` | _settings_ | `core/hasync/reconfigure` |
| `hostdiscovery_settings` | `hostdiscovery/settings/get+set` | _settings_ | `hostdiscovery/service/reconfigure` |
| `hwprobe_settings` | `hwprobe/general/get+set` | _settings_ | `hwprobe/service/reconfigure` |
| `ids_policy` | `ids/settings/*Policy` | description | `ids/service/reconfigure` |
| `ids_policy_rule` | `ids/settings/*PolicyRule` | sid | `ids/service/reconfigure` |
| `ids_settings` | `ids/settings/get+set` | _settings_ | `ids/service/reconfigure` |
| `ids_user_rule` | `ids/settings/*UserRule` | description | `ids/service/reconfigure` |
| `interfaces_assignment` | `interfaces/assignment/*Item` | descr | `interfaces/assignment/reconfigure` |
| `interfaces_bridge` | `interfaces/bridge_settings/*Item` | bridgeif | `interfaces/bridge_settings/reconfigure` |
| `interfaces_gif` | `interfaces/gif_settings/*Item` | gifif | `interfaces/gif_settings/reconfigure` |
| `interfaces_gre` | `interfaces/gre_settings/*Item` | greif | `interfaces/gre_settings/reconfigure` |
| `interfaces_lagg` | `interfaces/lagg_settings/*Item` | laggif | `interfaces/lagg_settings/reconfigure` |
| `interfaces_loopback` | `interfaces/loopback_settings/*Item` | description | `interfaces/loopback_settings/reconfigure` |
| `interfaces_neighbor` | `interfaces/neighbor_settings/*Item` | ipaddress | `interfaces/neighbor_settings/reconfigure` |
| `interfaces_settings` | `interfaces/settings/get+set` | _settings_ | `interfaces/settings/reconfigure` |
| `interfaces_tap` | `interfaces/tap_settings/*Item` | description | `interfaces/tap_settings/reconfigure` |
| `interfaces_vip` | `interfaces/vip_settings/*Item` | interface, network | `interfaces/vip_settings/reconfigure` |
| `interfaces_vlan` | `interfaces/vlan_settings/*Item` | tag, if | `interfaces/vlan_settings/reconfigure` |
| `interfaces_vxlan` | `interfaces/vxlan_settings/*Item` | vxlanid | `interfaces/vxlan_settings/reconfigure` |
| `interfaces_wireless` | `interfaces/wireless_settings/*Item` | descr | `interfaces/wireless_settings/reconfigure` |
| `ipsec_child` | `ipsec/connections/*Child` | description | `ipsec/service/reconfigure` |
| `ipsec_connection` | `ipsec/connections/*Connection` | description | `ipsec/service/reconfigure` |
| `ipsec_key_pair` | `ipsec/key_pairs/*Item` | name | `ipsec/service/reconfigure` |
| `ipsec_local_auth` | `ipsec/connections/*Local` | connection, round | `ipsec/service/reconfigure` |
| `ipsec_manual_spd` | `ipsec/manual_spd/*` | description | `ipsec/service/reconfigure` |
| `ipsec_pool` | `ipsec/pools/*` | name | `ipsec/service/reconfigure` |
| `ipsec_pre_shared_key` | `ipsec/pre_shared_keys/*Item` | ident, remote_ident | `ipsec/service/reconfigure` |
| `ipsec_remote_auth` | `ipsec/connections/*Remote` | connection, round | `ipsec/service/reconfigure` |
| `ipsec_settings` | `ipsec/settings/get+set` | _settings_ | `ipsec/service/reconfigure` |
| `ipsec_vti` | `ipsec/vti/*` | reqid | `ipsec/service/reconfigure` |
| `kea_ctrl_agent_settings` | `kea/ctrl_agent/get+set` | _settings_ | `kea/service/reconfigure` |
| `kea_ddns_settings` | `kea/ddns/get+set` | _settings_ | `kea/service/reconfigure` |
| `kea_dhcpv4_option` | `kea/dhcpv4/*Option` | description | `kea/service/reconfigure` |
| `kea_dhcpv4_peer` | `kea/dhcpv4/*Peer` | name | `kea/service/reconfigure` |
| `kea_dhcpv4_reservation` | `kea/dhcpv4/*Reservation` | ip_address | `kea/service/reconfigure` |
| `kea_dhcpv4_settings` | `kea/dhcpv4/get+set` | _settings_ | `kea/service/reconfigure` |
| `kea_dhcpv4_subnet` | `kea/dhcpv4/*Subnet` | subnet | `kea/service/reconfigure` |
| `kea_dhcpv6_option` | `kea/dhcpv6/*Option` | description | `kea/service/reconfigure` |
| `kea_dhcpv6_pd_pool` | `kea/dhcpv6/*PdPool` | subnet, prefix | `kea/service/reconfigure` |
| `kea_dhcpv6_peer` | `kea/dhcpv6/*Peer` | name | `kea/service/reconfigure` |
| `kea_dhcpv6_reservation` | `kea/dhcpv6/*Reservation` | ip_address | `kea/service/reconfigure` |
| `kea_dhcpv6_settings` | `kea/dhcpv6/get+set` | _settings_ | `kea/service/reconfigure` |
| `kea_dhcpv6_subnet` | `kea/dhcpv6/*Subnet` | subnet | `kea/service/reconfigure` |
| `lldpd_settings` | `lldpd/general/get+set` | _settings_ | `lldpd/service/reconfigure` |
| `maltrail_sensor_settings` | `maltrail/sensor/get+set` | _settings_ | `maltrail/service/reconfigure` |
| `maltrail_server_settings` | `maltrail/server/get+set` | _settings_ | `maltrail/serverservice/reconfigure` |
| `maltrail_settings` | `maltrail/general/get+set` | _settings_ | `maltrail/service/reconfigure` |
| `mdnsrepeater_settings` | `mdnsrepeater/settings/get+set` | _settings_ | `mdnsrepeater/service/reconfigure` |
| `monit_alert` | `monit/settings/*Alert` | recipient | `monit/service/reconfigure` |
| `monit_service` | `monit/settings/*Service` | name | `monit/service/reconfigure` |
| `monit_settings` | `monit/settings/get+set` | _settings_ | `monit/service/reconfigure` |
| `monit_test` | `monit/settings/*Test` | name | `monit/service/reconfigure` |
| `muninnode_settings` | `muninnode/general/get+set` | _settings_ | `muninnode/service/reconfigure` |
| `ndpproxy_alias` | `ndpproxy/general/*Alias` | description | `ndpproxy/service/reconfigure` |
| `ndpproxy_settings` | `ndpproxy/general/get+set` | _settings_ | `ndpproxy/service/reconfigure` |
| `netbird_authentication_settings` | `netbird/authentication/get+set` | _settings_ | `netbird/service/reconfigure` |
| `netbird_settings` | `netbird/settings/get+set` | _settings_ | `netbird/service/reconfigure` |
| `netdata_settings` | `netdata/general/get+set` | _settings_ | `netdata/service/reconfigure` |
| `netflector_reflector` | `netflector/settings/*Reflector` | name | `netflector/service/reconfigure` |
| `netflector_settings` | `netflector/settings/get+set` | _settings_ | `netflector/service/reconfigure` |
| `netsnmp_settings` | `netsnmp/general/get+set` | _settings_ | `netsnmp/service/reconfigure` |
| `netsnmp_user` | `netsnmp/user/*User` | username | `netsnmp/service/reconfigure` |
| `nginx_cache_path` | `nginx/settings/*cachePath` | path | `nginx/service/reconfigure` |
| `nginx_credential` | `nginx/settings/*credential` | username | `nginx/service/reconfigure` |
| `nginx_custompolicy` | `nginx/settings/*custompolicy` | name | `nginx/service/reconfigure` |
| `nginx_errorpage` | `nginx/settings/*errorpage` | name | `nginx/service/reconfigure` |
| `nginx_httprewrite` | `nginx/settings/*httprewrite` | description | `nginx/service/reconfigure` |
| `nginx_httpserver` | `nginx/settings/*httpserver` | _`match` required_ | `nginx/service/reconfigure` |
| `nginx_ipacl` | `nginx/settings/*ipacl` | description | `nginx/service/reconfigure` |
| `nginx_limit_request_connection` | `nginx/settings/*limitRequestConnection` | description | `nginx/service/reconfigure` |
| `nginx_limit_zone` | `nginx/settings/*limitZone` | description | `nginx/service/reconfigure` |
| `nginx_location` | `nginx/settings/*location` | description | `nginx/service/reconfigure` |
| `nginx_naxsirule` | `nginx/settings/*naxsirule` | name | `nginx/service/reconfigure` |
| `nginx_proxy_cache_valid` | `nginx/settings/*proxyCacheValid` | description | `nginx/service/reconfigure` |
| `nginx_resolver` | `nginx/settings/*resolver` | description | `nginx/service/reconfigure` |
| `nginx_security_header` | `nginx/settings/*securityHeader` | description | `nginx/service/reconfigure` |
| `nginx_settings` | `nginx/settings/get+set` | _settings_ | `nginx/service/reconfigure` |
| `nginx_snifwd` | `nginx/settings/*snifwd` | description | `nginx/service/reconfigure` |
| `nginx_streamserver` | `nginx/settings/*streamserver` | _`match` required_ | `nginx/service/reconfigure` |
| `nginx_syslog_target` | `nginx/settings/*syslogTarget` | description | `nginx/service/reconfigure` |
| `nginx_tls_fingerprint` | `nginx/settings/*tlsFingerprint` | description | `nginx/service/reconfigure` |
| `nginx_upstream` | `nginx/settings/*upstream` | description | `nginx/service/reconfigure` |
| `nginx_upstreamserver` | `nginx/settings/*upstreamserver` | description | `nginx/service/reconfigure` |
| `nginx_userlist` | `nginx/settings/*userlist` | name | `nginx/service/reconfigure` |
| `nodeexporter_settings` | `nodeexporter/general/get+set` | _settings_ | `nodeexporter/service/reconfigure` |
| `nrpe_command` | `nrpe/command/*Command` | name | `nrpe/service/reconfigure` |
| `nrpe_settings` | `nrpe/general/get+set` | _settings_ | `nrpe/service/reconfigure` |
| `ntopng_settings` | `ntopng/general/get+set` | _settings_ | `ntopng/service/reconfigure` |
| `nut_settings` | `nut/settings/get+set` | _settings_ | `nut/service/reconfigure` |
| `openconnect_settings` | `openconnect/general/get+set` | _settings_ | `openconnect/service/reconfigure` |
| `openvpn_client_overwrite` | `openvpn/client_overwrites/*` | common_name | `openvpn/service/reconfigure` |
| `openvpn_instance` | `openvpn/instances/*` | description | `openvpn/service/reconfigure` |
| `openvpn_static_key` | `openvpn/instances/*StaticKey` | description | `openvpn/service/reconfigure` |
| `postfix_address` | `postfix/address/*Address` | from | `postfix/service/reconfigure` |
| `postfix_antispam_settings` | `postfix/antispam/get+set` | _settings_ | `postfix/service/reconfigure` |
| `postfix_domain` | `postfix/domain/*Domain` | domainname | `postfix/service/reconfigure` |
| `postfix_header_check` | `postfix/headerchecks/*Headercheck` | expression | `postfix/service/reconfigure` |
| `postfix_recipient` | `postfix/recipient/*Recipient` | address | `postfix/service/reconfigure` |
| `postfix_recipient_bcc` | `postfix/recipientbcc/*Recipientbcc` | from | `postfix/service/reconfigure` |
| `postfix_sender` | `postfix/sender/*Sender` | address | `postfix/service/reconfigure` |
| `postfix_sender_bcc` | `postfix/senderbcc/*Senderbcc` | from | `postfix/service/reconfigure` |
| `postfix_sender_canonical` | `postfix/sendercanonical/*Sendercanonical` | from | `postfix/service/reconfigure` |
| `postfix_settings` | `postfix/general/get+set` | _settings_ | `postfix/service/reconfigure` |
| `proxy_acl_custom_policy` | `proxy/acl/*CustomPolicy` | description | `proxy/acl/apply` |
| `proxy_acl_policy` | `proxy/acl/*Policy` | description | `proxy/acl/apply` |
| `proxy_pac_match` | `proxy/settings/*PacMatch` | name | `proxy/service/reconfigure` |
| `proxy_pac_proxy` | `proxy/settings/*PacProxy` | name | `proxy/service/reconfigure` |
| `proxy_remote_blacklist` | `proxy/settings/*RemoteBlacklist` | filename | `proxy/service/reconfigure` |
| `proxy_settings` | `proxy/settings/get+set` | _settings_ | `proxy/service/reconfigure` |
| `proxysso_settings` | `proxysso/settings/get+set` | _settings_ | `-` |
| `puppetagent_settings` | `puppetagent/settings/get+set` | _settings_ | `puppetagent/service/reconfigure` |
| `qemuguestagent_settings` | `qemuguestagent/settings/get+set` | _settings_ | `qemuguestagent/service/reconfigure` |
| `qfeeds_settings` | `qfeeds/settings/get+set` | _settings_ | `qfeeds/settings/reconfigure` |
| `radsecproxy_clients` | `radsecproxy/clients/*Item` | identifier | `radsecproxy/service/reconfigure` |
| `radsecproxy_realms` | `radsecproxy/realms/*Item` | realm | `radsecproxy/service/reconfigure` |
| `radsecproxy_rewrites` | `radsecproxy/rewrites/*Item` | name | `radsecproxy/service/reconfigure` |
| `radsecproxy_servers` | `radsecproxy/servers/*Item` | identifier | `radsecproxy/service/reconfigure` |
| `radsecproxy_settings` | `radsecproxy/general/get+set` | _settings_ | `radsecproxy/service/reconfigure` |
| `radsecproxy_tls` | `radsecproxy/tls/*Item` | name | `radsecproxy/service/reconfigure` |
| `radvd_entry` | `radvd/settings/*Entry` | interface | `radvd/service/reconfigure` |
| `redis_settings` | `redis/settings/get+set` | _settings_ | `redis/service/reconfigure` |
| `route` | `routes/routes/*route` | network | `routes/routes/reconfigure` |
| `rspamd_settings` | `rspamd/settings/get+set` | _settings_ | `rspamd/service/reconfigure` |
| `shadowsocks_local_settings` | `shadowsocks/local/get+set` | _settings_ | `shadowsocks/localservice/reconfigure` |
| `shadowsocks_settings` | `shadowsocks/general/get+set` | _settings_ | `shadowsocks/service/reconfigure` |
| `stunnel_services` | `stunnel/services/*Item` | description | `stunnel/service/reconfigure` |
| `stunnel_services_settings` | `stunnel/services/get+set` | _settings_ | `stunnel/service/reconfigure` |
| `syslog_destination` | `syslog/settings/*Destination` | description | `syslog/service/reconfigure` |
| `syslog_settings` | `syslog/settings/get+set` | _settings_ | `syslog/service/reconfigure` |
| `tailscale_authentication_settings` | `tailscale/authentication/get+set` | _settings_ | `tailscale/service/reconfigure` |
| `tailscale_settings` | `tailscale/settings/get+set` | _settings_ | `tailscale/service/reconfigure` |
| `tailscale_subnet` | `tailscale/settings/*Subnet` | description | `tailscale/service/reconfigure` |
| `tayga_mapping_staticmapping` | `tayga/mapping/*Staticmapping` | description | `tayga/service/reconfigure` |
| `tayga_settings` | `tayga/general/get+set` | _settings_ | `tayga/service/reconfigure` |
| `telegraf_key` | `telegraf/key/*Key` | name | `telegraf/service/reconfigure` |
| `tftp_settings` | `tftp/general/get+set` | _settings_ | `tftp/service/reconfigure` |
| `tor_exitacl_acl` | `tor/exitacl/*acl` | _`match` required_ | `tor/service/reconfigure` |
| `tor_hidden_service_auth` | `tor/general/*hidservauth` | onion_service | `tor/service/reconfigure` |
| `tor_hiddenservice_service` | `tor/hiddenservice/*service` | name | `tor/service/reconfigure` |
| `tor_hiddenserviceacl_acl` | `tor/hiddenserviceacl/*acl` | _`match` required_ | `tor/service/reconfigure` |
| `tor_relay_settings` | `tor/relay/get+set` | _settings_ | `tor/service/reconfigure` |
| `tor_socksacl_acl` | `tor/socksacl/*acl` | _`match` required_ | `tor/service/reconfigure` |
| `trafficshaper_pipe` | `trafficshaper/settings/*Pipe` | description | `trafficshaper/service/reconfigure` |
| `trafficshaper_queue` | `trafficshaper/settings/*Queue` | description | `trafficshaper/service/reconfigure` |
| `trafficshaper_rule` | `trafficshaper/settings/*Rule` | description | `trafficshaper/service/reconfigure` |
| `trust_ca` | `trust/ca/*` | descr | `-` |
| `trust_cert` | `trust/cert/*` | descr | `-` |
| `trust_settings` | `trust/settings/get+set` | _settings_ | `trust/settings/reconfigure` |
| `tunable` | `core/tunables/*Item` | tunable | `core/tunables/reconfigure` |
| `turnserver_settings` | `turnserver/settings/get+set` | _settings_ | `turnserver/service/reconfigure` |
| `unbound_acl` | `unbound/settings/*Acl` | name | `unbound/service/reconfigure` |
| `unbound_dnsbl` | `unbound/settings/*Dnsbl` | description | `unbound/service/reconfigure` |
| `unbound_forward` | `unbound/settings/*Forward` | domain, server, port | `unbound/service/reconfigure` |
| `unbound_host_alias` | `unbound/settings/*HostAlias` | hostname, domain | `unbound/service/reconfigure` |
| `unbound_host_override` | `unbound/settings/*HostOverride` | hostname, domain, rr | `unbound/service/reconfigure` |
| `unbound_settings` | `unbound/settings/get+set` | _settings_ | `unbound/service/reconfigure` |
| `vnstat_settings` | `vnstat/general/get+set` | _settings_ | `vnstat/service/reconfigure` |
| `wazuhagent_settings` | `wazuhagent/settings/get+set` | _settings_ | `wazuhagent/service/reconfigure` |
| `wireguard_instance` | `wireguard/server/*Server` | name | `wireguard/service/reconfigure` |
| `wireguard_peer` | `wireguard/client/*Client` | name | `wireguard/service/reconfigure` |
| `wireguard_settings` | `wireguard/general/get+set` | _settings_ | `wireguard/service/reconfigure` |
| `wol_host` | `wol/wol/*Host` | descr | `-` |
| `zabbixagent_alias` | `zabbixagent/settings/*Alias` | key | `zabbixagent/service/reconfigure` |
| `zabbixagent_settings` | `zabbixagent/settings/get+set` | _settings_ | `zabbixagent/service/reconfigure` |
| `zabbixagent_user_parameter` | `zabbixagent/settings/*Userparameter` | key | `zabbixagent/service/reconfigure` |
| `zabbixproxy_settings` | `zabbixproxy/general/get+set` | _settings_ | `zabbixproxy/service/reconfigure` |

## Not generated

| Endpoint | What | Why |
|---|---|---|
| `acmeclient/settings/BindPluginStatus` | skipped | no search/add/set/del endpoint |
| `acmeclient/settings/GcloudPluginStatus` | skipped | no search/add/set/del endpoint |
| `auth/priv/Item` | skipped | no search/add/del endpoint |
| `auth/user/-` | field skipped | group_memberships: volatile |
| `auth/user/-` | field skipped | scrambled_password: volatile |
| `bind/domain/Domain` | skipped | no search/add endpoint |
| `caddy/reverse_proxy/AccessList` | note | identified by description (no natural key in the model) |
| `caddy/reverse_proxy/AllReverseDomains` | skipped | no search/add/set/del endpoint |
| `caddy/reverse_proxy/BasicAuth` | note | identified by description (no natural key in the model) |
| `caddy/reverse_proxy/Handle` | note | identified by description (no natural key in the model) |
| `caddy/reverse_proxy/Header` | note | identified by description (no natural key in the model) |
| `caddy/reverse_proxy/Layer4` | field skipped | Sequence: auto-numbered |
| `caddy/reverse_proxy/Layer4` | note | identified by description (no natural key in the model) |
| `caddy/reverse_proxy/ReverseProxy` | note | identified by description (no natural key in the model) |
| `caddy/reverse_proxy/Subdomain` | note | identified by description (no natural key in the model) |
| `captiveportal/settings/Zone` | field skipped | zoneid: auto-numbered |
| `captiveportal/template/Template` | skipped | no add/set endpoint |
| `core/firmware/Options` | skipped | no search/add/set/del endpoint |
| `core/tunables/Item` | field skipped | default_value: volatile |
| `core/tunables/Item` | field skipped | type: volatile |
| `diagnostics/systemhealth/Interfaces` | skipped | no search/add/set/del endpoint |
| `diagnostics/systemhealth/RrdList` | skipped | no search/add/set/del endpoint |
| `diagnostics/systemhealth/SystemHealth` | skipped | no search/add/set/del endpoint |
| `dnsmasq/settings` | field skipped | dns_port: volatile |
| `dnsmasq/settings/Domain` | field skipped | sequence: auto-numbered |
| `dnsmasq/settings/TagList` | skipped | no search/add/set/del endpoint |
| `dyndns/accounts/Item` | field skipped | current_ip: volatile |
| `dyndns/accounts/Item` | field skipped | current_mtime: volatile |
| `dyndns/accounts/Item` | note | identified by description (no natural key in the model) |
| `firewall/alias/AliasUUID` | skipped | no search/add/set/del endpoint |
| `firewall/alias/GeoIP` | skipped | no search/add/del endpoint |
| `firewall/alias/Item` | field skipped | current_items: volatile |
| `firewall/alias/Item` | field skipped | eval_match: volatile |
| `firewall/alias/Item` | field skipped | eval_nomatch: volatile |
| `firewall/alias/Item` | field skipped | in_block_b: volatile |
| `firewall/alias/Item` | field skipped | in_block_p: volatile |
| `firewall/alias/Item` | field skipped | in_pass_b: volatile |
| `firewall/alias/Item` | field skipped | in_pass_p: volatile |
| `firewall/alias/Item` | field skipped | last_updated: volatile |
| `firewall/alias/Item` | field skipped | out_block_b: volatile |
| `firewall/alias/Item` | field skipped | out_block_p: volatile |
| `firewall/alias/Item` | field skipped | out_pass_b: volatile |
| `firewall/alias/Item` | field skipped | out_pass_p: volatile |
| `firewall/alias/TableSize` | skipped | no search/add/set/del endpoint |
| `firewall/d_nat/Rule` | field skipped | audit: read-only audit metadata |
| `firewall/d_nat/Rule` | field skipped | categories: volatile |
| `firewall/d_nat/Rule` | field skipped | created: volatile |
| `firewall/d_nat/Rule` | field skipped | destination.address: volatile |
| `firewall/d_nat/Rule` | field skipped | sequence: auto-numbered |
| `firewall/d_nat/Rule` | field skipped | source.address: volatile |
| `firewall/filter/InterfaceList` | skipped | no search/add/set/del endpoint |
| `firewall/filter/Rule` | field skipped | audit: read-only audit metadata |
| `firewall/filter/Rule` | field skipped | prio_group: volatile |
| `firewall/filter/Rule` | field skipped | sequence: auto-numbered |
| `firewall/filter/Rule` | field skipped | sort_order: volatile |
| `firewall/npt/Rule` | field skipped | audit: read-only audit metadata |
| `firewall/npt/Rule` | field skipped | prio_group: volatile |
| `firewall/npt/Rule` | field skipped | sequence: auto-numbered |
| `firewall/npt/Rule` | field skipped | sort_order: volatile |
| `firewall/one_to_one/Rule` | field skipped | audit: read-only audit metadata |
| `firewall/one_to_one/Rule` | field skipped | prio_group: volatile |
| `firewall/one_to_one/Rule` | field skipped | sequence: auto-numbered |
| `firewall/one_to_one/Rule` | field skipped | sort_order: volatile |
| `firewall/source_nat/Rule` | field skipped | audit: read-only audit metadata |
| `firewall/source_nat/Rule` | field skipped | prio_group: volatile |
| `firewall/source_nat/Rule` | field skipped | sequence: auto-numbered |
| `firewall/source_nat/Rule` | field skipped | sort_order: volatile |
| `freeradius/client/Client` | skipped | could not read the model path from the controller |
| `freeradius/dhcp/Dhcp` | note | no natural key: the module requires `match` |
| `freeradius/ldapgroup/Ldapgroup` | skipped | could not read the model path from the controller |
| `freeradius/proxy/Homeserver` | skipped | could not read the model path from the controller |
| `freeradius/proxy/Homeserverpool` | skipped | could not read the model path from the controller |
| `freeradius/proxy/Realm` | skipped | could not read the model path from the controller |
| `freeradius/user/User` | skipped | could not read the model path from the controller |
| `ids/settings/PolicyRule` | field skipped | msg: volatile |
| `ids/settings/PolicyRule` | field skipped | source: volatile |
| `ids/settings/RuleInfo` | skipped | no search/add/set/del endpoint |
| `ids/settings/Ruleset` | skipped | no search/add/del endpoint |
| `ids/settings/Rulesetproperties` | skipped | no search/add/del endpoint |
| `interfaces/assignment/Item` | field skipped | icon: volatile |
| `interfaces/assignment/Item` | field skipped | optgroup: volatile |
| `interfaces/gif_settings/IfOptions` | skipped | no search/add/set/del endpoint |
| `interfaces/gif_settings/Item` | field skipped | local-addr: volatile |
| `interfaces/gre_settings/IfOptions` | skipped | no search/add/set/del endpoint |
| `interfaces/gre_settings/Item` | field skipped | local-addr: volatile |
| `interfaces/loopback_settings/Item` | field skipped | deviceId: auto-numbered |
| `interfaces/neighbor_settings/Item` | field skipped | origin: volatile |
| `interfaces/tap_settings/Item` | field skipped | deviceId: auto-numbered |
| `interfaces/tap_settings/Item` | field skipped | deviceName: volatile |
| `interfaces/vip_settings/Item` | field skipped | address: volatile |
| `interfaces/vip_settings/Item` | field skipped | vhid_txt: volatile |
| `interfaces/vip_settings/UnusedVhid` | skipped | no search/add/set/del endpoint |
| `interfaces/vxlan_settings/Item` | field skipped | deviceId: auto-numbered |
| `ipsec/connections/Connection` | field skipped | local_ts: volatile |
| `ipsec/connections/Connection` | field skipped | remote_ts: volatile |
| `ipsec/manual_spd/-` | field skipped | origin: volatile |
| `ipsec/vti/-` | field skipped | origin: volatile |
| `kea/dhcpv4/Subnet` | field skipped | subnet_id: auto-numbered |
| `kea/dhcpv6/Subnet` | field skipped | subnet_id: auto-numbered |
| `monit/settings/General` | skipped | no search/add/set/del endpoint |
| `ndpproxy/general/Alias` | note | identified by description (no natural key in the model) |
| `nginx/settings/httprewrite` | note | identified by description (no natural key in the model) |
| `nginx/settings/httpserver` | note | no natural key: the module requires `match` |
| `nginx/settings/ipacl` | note | identified by description (no natural key in the model) |
| `nginx/settings/limitRequestConnection` | note | identified by description (no natural key in the model) |
| `nginx/settings/limitZone` | note | identified by description (no natural key in the model) |
| `nginx/settings/location` | note | identified by description (no natural key in the model) |
| `nginx/settings/proxyCacheValid` | note | identified by description (no natural key in the model) |
| `nginx/settings/resolver` | note | identified by description (no natural key in the model) |
| `nginx/settings/securityHeader` | note | identified by description (no natural key in the model) |
| `nginx/settings/snifwd` | note | identified by description (no natural key in the model) |
| `nginx/settings/streamserver` | note | no natural key: the module requires `match` |
| `nginx/settings/syslogTarget` | note | identified by description (no natural key in the model) |
| `nginx/settings/tlsFingerprint` | note | identified by description (no natural key in the model) |
| `nginx/settings/upstream` | note | identified by description (no natural key in the model) |
| `nginx/settings/upstreamserver` | note | identified by description (no natural key in the model) |
| `proxy/acl/CustomPolicy` | note | identified by description (no natural key in the model) |
| `proxy/acl/Policy` | note | identified by description (no natural key in the model) |
| `proxy/settings/PacRule` | skipped | no add endpoint |
| `quagga/bfd/Neighbor` | note | identified by description (no natural key in the model) |
| `quagga/bgp/Aspath` | note | identified by description (no natural key in the model) |
| `quagga/bgp/Communitylist` | note | identified by description (no natural key in the model) |
| `quagga/bgp/Neighbor` | note | identified by description (no natural key in the model) |
| `quagga/bgp/Redistribution` | note | identified by description (no natural key in the model) |
| `quagga/general` | field skipped | daemons: volatile |
| `quagga/ospf6settings/Redistribution` | note | identified by description (no natural key in the model) |
| `quagga/ospfsettings/Neighbor` | note | identified by description (no natural key in the model) |
| `quagga/ospfsettings/Redistribution` | note | identified by description (no natural key in the model) |
| `siproxd/domain/Domain` | skipped | could not read the model path from the controller |
| `siproxd/user/User` | skipped | could not read the model path from the controller |
| `stunnel/services/Item` | note | identified by description (no natural key in the model) |
| `tailscale/settings/Subnet` | note | identified by description (no natural key in the model) |
| `tayga/mapping/Staticmapping` | note | identified by description (no natural key in the model) |
| `tinc/settings/Host` | skipped | no add endpoint |
| `tinc/settings/Network` | skipped | no add endpoint |
| `tor/exitacl/acl` | note | no natural key: the module requires `match` |
| `tor/hiddenserviceacl/acl` | note | no natural key: the module requires `match` |
| `tor/socksacl/acl` | note | no natural key: the module requires `match` |
| `trust/ca/-` | field skipped | action: volatile |
| `trust/ca/-` | field skipped | city: volatile |
| `trust/ca/-` | field skipped | commonname: volatile |
| `trust/ca/-` | field skipped | country: volatile |
| `trust/ca/-` | field skipped | crt_payload: volatile |
| `trust/ca/-` | field skipped | digest: volatile |
| `trust/ca/-` | field skipped | email: volatile |
| `trust/ca/-` | field skipped | key_type: volatile |
| `trust/ca/-` | field skipped | lifetime: volatile |
| `trust/ca/-` | field skipped | name: volatile |
| `trust/ca/-` | field skipped | ocsp_uri: volatile |
| `trust/ca/-` | field skipped | organization: volatile |
| `trust/ca/-` | field skipped | organizationalunit: volatile |
| `trust/ca/-` | field skipped | prv_payload: volatile |
| `trust/ca/-` | field skipped | refcount: volatile |
| `trust/ca/-` | field skipped | state: volatile |
| `trust/ca/-` | field skipped | valid_from: volatile |
| `trust/ca/-` | field skipped | valid_to: volatile |
| `trust/cert/-` | field skipped | action: volatile |
| `trust/cert/-` | field skipped | altnames_dns: volatile |
| `trust/cert/-` | field skipped | altnames_email: volatile |
| `trust/cert/-` | field skipped | altnames_ip: volatile |
| `trust/cert/-` | field skipped | altnames_uri: volatile |
| `trust/cert/-` | field skipped | cert_type: volatile |
| `trust/cert/-` | field skipped | city: volatile |
| `trust/cert/-` | field skipped | commonname: volatile |
| `trust/cert/-` | field skipped | country: volatile |
| `trust/cert/-` | field skipped | crt_payload: volatile |
| `trust/cert/-` | field skipped | csr_payload: volatile |
| `trust/cert/-` | field skipped | digest: volatile |
| `trust/cert/-` | field skipped | email: volatile |
| `trust/cert/-` | field skipped | in_use: volatile |
| `trust/cert/-` | field skipped | is_user: volatile |
| `trust/cert/-` | field skipped | key_type: volatile |
| `trust/cert/-` | field skipped | lifetime: volatile |
| `trust/cert/-` | field skipped | name: volatile |
| `trust/cert/-` | field skipped | ocsp_uri: volatile |
| `trust/cert/-` | field skipped | organization: volatile |
| `trust/cert/-` | field skipped | organizationalunit: volatile |
| `trust/cert/-` | field skipped | private_key_location: volatile |
| `trust/cert/-` | field skipped | prv_payload: volatile |
| `trust/cert/-` | field skipped | rfc3280_purpose: volatile |
| `trust/cert/-` | field skipped | state: volatile |
| `trust/cert/-` | field skipped | valid_from: volatile |
| `trust/cert/-` | field skipped | valid_to: volatile |
| `udpbroadcastrelay/settings/Relay` | skipped | could not read the model path from the controller |
| `unbound/settings/HostOverride` | field skipped | aliases: volatile |
| `unbound/settings/Nameservers` | skipped | no search/add/set/del endpoint |
| `wireguard/client/Client` | field skipped | endpoint: volatile |
| `wireguard/client/Client` | field skipped | servers: volatile |
| `wireguard/client/ClientBuilder` | skipped | no search/set/del endpoint |
| `wireguard/client/ServerInfo` | skipped | no search/add/set/del endpoint |
| `wireguard/server/Server` | field skipped | cnfFilename: volatile |
| `wireguard/server/Server` | field skipped | instance: auto-numbered |
| `wireguard/server/Server` | field skipped | interface: volatile |
| `wireguard/server/Server` | field skipped | statFilename: volatile |
| `wol/wol/Host` | note | identified by descr (no natural key in the model) |
| `wol/wol/HostStatus` | skipped | no search/add/set/del endpoint |
| `wol/wol/wake` | skipped | no search/add/set/del endpoint |
| `zerotier/network/-` | skipped | could not read the model path from the controller |
