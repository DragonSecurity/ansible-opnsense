#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

DOCUMENTATION = r'''
module: reload
short_description: Apply saved OPNsense configuration to the running system
version_added: 0.1.0
description:
  - Calls the endpoint that applies the saved configuration of a subsystem, the API
    equivalent of its "Apply" button.
  - Use it as a handler after running other modules of this collection with
    C(reload=false), so a loop of changes is applied once.
extends_documentation_fragment:
  - dragonsecurity.opnsense.api
options:
  target:
    description:
      - Name of the module whose subsystem to apply, without the collection prefix,
        for example V(alias), V(unbound_host_override) or V(kea_dhcpv4_reservation).
      - Modules whose changes need no apply step (users, groups, certificates) are rejected.
    type: str
    required: true
attributes:
  check_mode:
    support: full
    description: Nothing is applied in check mode.
  diff_mode:
    support: none
    description: Produces no diff.
author:
  - Dragon Security (@DragonSecurity)
'''

EXAMPLES = r'''
- name: Apply aliases
  dragonsecurity.opnsense.reload:
    target: alias
'''

RETURN = r'''
response:
  description: Response of the reconfigure call.
  returned: when not in check mode
  type: dict
'''

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import (
    API_ARGUMENT_SPEC,
    API_MUTUALLY_EXCLUSIVE,
    API_REQUIRED_TOGETHER,
    OPNsenseClient,
    OPNsenseError,
)

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.apply_targets import TARGETS


def main():
    module = AnsibleModule(
        argument_spec=dict(
            API_ARGUMENT_SPEC,
            target=dict(type='str', required=True),
        ),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    target = module.params['target'].split('.')[-1]
    if target not in TARGETS:
        module.fail_json(msg=f"unknown target '{target}'; valid: {', '.join(sorted(TARGETS))}")
    if module.check_mode:
        module.exit_json(changed=True)

    try:
        resp = OPNsenseClient(module).post(TARGETS[target])
    except OPNsenseError as err:
        module.fail_json(msg=str(err))

    status = str(resp.get('status', '')).strip().lower()
    if status and status not in ('ok', 'done'):
        module.fail_json(msg=f'reconfigure returned: {resp}', response=resp)
    module.exit_json(changed=True, response=resp)


if __name__ == '__main__':
    main()
