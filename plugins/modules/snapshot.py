#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

DOCUMENTATION = r'''
module: snapshot
short_description: Manage OPNsense system snapshots
version_added: 0.4.0
description:
  - Creates, activates and deletes snapshots (ZFS boot environments) of the whole system,
    the same way as System > Snapshots. Made before an update, one is a way back.
  - Needs a firewall installed on ZFS; the module fails on others.
extends_documentation_fragment:
  - dragonsecurity.opnsense.api
options:
  name:
    description:
      - Name of the snapshot. Letters, digits, V(-), V(_) and V(.) only.
    type: str
    required: true
  state:
    description:
      - Whether the snapshot should exist. An existing one is left as it is, not taken again.
      - OPNsense refuses to delete the snapshot that is running or that boots next.
    type: str
    choices: [present, absent]
    default: present
  note:
    description:
      - Note shown with the snapshot. Left alone when not set.
    type: str
  activate:
    description:
      - Makes this the snapshot the firewall boots next. It takes effect with a reboot,
        which this module does not do. Activate another snapshot to undo it.
    type: bool
    default: false
attributes:
  check_mode:
    support: full
    description: Reports what would change.
  diff_mode:
    support: none
    description: Produces no diff.
author:
  - Dragon Security (@DragonSecurity)
'''

EXAMPLES = r'''
- name: A way back before updating
  dragonsecurity.opnsense.snapshot:
    name: before-update
    note: Made by Ansible

- name: Return to it with the next reboot
  dragonsecurity.opnsense.snapshot:
    name: before-update
    activate: true
'''

RETURN = r'''
snapshot:
  description: The snapshot as OPNsense lists it; empty when absent or not yet created.
  returned: success
  type: dict
  sample: {"name": "before-update", "active": "-", "size": "8K", "created_str": "2026-12-17 10:00"}
'''

import re

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import (
    API_ARGUMENT_SPEC,
    API_MUTUALLY_EXCLUSIVE,
    API_REQUIRED_TOGETHER,
    OPNsenseClient,
    OPNsenseError,
)


def find(client, name: str) -> dict:
    for row in client.get('core/snapshots/search').get('rows', []):
        if row.get('name') == name:
            return row
    return {}


def boots_next(snapshot: dict) -> bool:
    """`active` is N (running now), R (after a reboot), NR (both) or -."""
    return 'R' in str(snapshot.get('active', ''))


def check_answer(resp, action: str):
    """The backend reports success in several ways, and failure as "failed" or an error status."""
    if isinstance(resp, dict) and str(resp.get('status', 'ok')).lower() not in ('ok', 'success'):
        detail = resp.get('validations', {}).get('name') or resp.get('msg') or resp
        raise OPNsenseError(f'{action} failed: {detail}')


def main():
    module = AnsibleModule(
        argument_spec=dict(
            API_ARGUMENT_SPEC,
            name=dict(type='str', required=True),
            state=dict(type='str', choices=['present', 'absent'], default='present'),
            note=dict(type='str'),
            activate=dict(type='bool', default=False),
        ),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    name, note = module.params['name'], module.params['note']
    activate = module.params['activate']
    if not re.fullmatch(r'[A-Za-z0-9_.-]+', name) or name in ('.', '..'):
        module.fail_json(msg=f"invalid snapshot name '{name}': use letters, digits, '-', '_' and '.'")
    if activate and module.params['state'] == 'absent':
        module.fail_json(msg='activate cannot be combined with state=absent')

    changed = False
    try:
        client = OPNsenseClient(module)
        if not client.get('core/snapshots/is_supported').get('supported'):
            raise OPNsenseError('this firewall does not support snapshots: it is not installed on ZFS')
        current = find(client, name)

        if module.params['state'] == 'absent':
            if current:
                changed = True
                if current.get('active', '-') != '-':
                    raise OPNsenseError(f"snapshot '{name}' is running or boots next, so it cannot be deleted")
                if not module.check_mode:
                    check_answer(client.post('core/snapshots/del', current['uuid']), 'deleting the snapshot')
                    if find(client, name):
                        raise OPNsenseError(f"snapshot '{name}' is still there after deleting it")
            current = {}
        else:
            if not current:
                changed = True
                if not module.check_mode:
                    check_answer(client.post('core/snapshots/add', data={'name': name, 'note': note or ''}),
                                 'creating the snapshot')
                    current = find(client, name)
                    if not current:
                        raise OPNsenseError(f"snapshot '{name}' was not created")
            elif note is not None and client.get('core/snapshots/get', current['uuid']).get('note', '') != note:
                changed = True
                if not module.check_mode:
                    check_answer(client.post('core/snapshots/set', current['uuid'],
                                             data={'name': name, 'note': note}), 'changing the note')
            if activate and not boots_next(current):
                changed = True
                if not module.check_mode:
                    check_answer(client.post('core/snapshots/activate', current['uuid']), 'activating the snapshot')
                    current = find(client, name)
                    if not boots_next(current):
                        raise OPNsenseError(f"snapshot '{name}' was not activated")
    except OPNsenseError as err:
        module.fail_json(msg=str(err))

    module.exit_json(changed=changed, snapshot=current)


if __name__ == '__main__':
    main()
