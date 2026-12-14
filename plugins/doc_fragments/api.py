# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations


class ModuleDocFragment:
    DOCUMENTATION = r'''
options:
  firewall:
    description:
      - Hostname or IP address of the OPNsense web GUI / API.
    type: str
    required: true
  api_port:
    description:
      - TCP port of the web GUI / API.
    type: int
    default: 443
  api_key:
    description:
      - API key. Can also be set with the E(OPNSENSE_API_KEY) environment variable.
      - Mutually exclusive with O(api_credential_file).
    type: str
  api_secret:
    description:
      - API secret. Can also be set with the E(OPNSENSE_API_SECRET) environment variable.
      - Mutually exclusive with O(api_credential_file).
    type: str
  api_credential_file:
    description:
      - Path to the key file downloaded from System > Access > Users when creating an API key.
      - The file contains C(key=...) and C(secret=...) lines.
      - A relative path is resolved against the directory C(ansible-playbook) was started from.
        Prefer an absolute path such as C({{ playbook_dir }}/../.secret/opn.key).
    type: path
  ssl_verify:
    description:
      - Verify the TLS certificate of the firewall.
    type: bool
    default: true
  ssl_ca_file:
    description:
      - CA bundle used to verify the firewall certificate.
    type: path
  api_timeout:
    description:
      - Timeout in seconds for a single API request.
    type: int
    default: 30
notes:
  - "The modules talk to the API from the controller. Run them with C(connection: local)
    or C(delegate_to: localhost)."
'''
