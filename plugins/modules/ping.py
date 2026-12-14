#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

DOCUMENTATION = r'''
module: ping
short_description: Check that the OPNsense API is reachable and the credentials work
version_added: 0.1.0
description:
  - Makes one read-only API request and fails with a single clear message if the
    firewall cannot be resolved or reached, TLS fails, the credentials are rejected,
    or the API user lacks the privilege for O(path).
  - Point O(path) at an endpoint the following tasks need, so a missing privilege is
    caught here too.
  - Never changes anything; runs in check mode as well.
extends_documentation_fragment:
  - dragonsecurity.opnsense.api
options:
  path:
    description:
      - API path below C(/api/) to request.
    type: str
    default: core/firmware/status
  method:
    description:
      - HTTP method. Use V(POST) for C(search*) endpoints; only read-only endpoints belong here.
    type: str
    choices: [GET, POST]
    default: GET
attributes:
  check_mode:
    support: full
    description: Nothing is changed in check mode.
  diff_mode:
    support: none
    description: Produces no diff.
author:
  - Dragon Security (@DragonSecurity)
'''

EXAMPLES = r'''
- name: Can we reach the API and read aliases?
  dragonsecurity.opnsense.ping:
    path: firewall/alias/searchItem
    method: POST

- name: Read the CPU type
  dragonsecurity.opnsense.ping:
    path: diagnostics/cpu_usage/getCPUType
  register: cpu
'''

RETURN = r'''
url:
  description: The URL that was requested.
  returned: always
  type: str
response:
  description: The decoded response, for reading a value such as the CPU type.
  returned: always
  type: raw
'''

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import (
    API_ARGUMENT_SPEC,
    API_MUTUALLY_EXCLUSIVE,
    API_REQUIRED_TOGETHER,
    OPNsenseClient,
    OPNsenseError,
)


def main():
    module = AnsibleModule(
        argument_spec=dict(
            API_ARGUMENT_SPEC,
            path=dict(type='str', default='core/firmware/status'),
            method=dict(type='str', choices=['GET', 'POST'], default='GET'),
        ),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    path = module.params['path']
    try:
        client = OPNsenseClient(module)
        if module.params['method'] == 'POST':
            response = client.post(path, data={'current': 1, 'rowCount': 1})
        else:
            response = client.get(path)
    except OPNsenseError as err:
        module.fail_json(msg=f'OPNsense API check failed: {err}')

    module.exit_json(changed=False, url=client.url(path), response=response)


if __name__ == '__main__':
    main()
