#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

DOCUMENTATION = r'''
module: plugin
short_description: Install or remove OPNsense plugins
version_added: 0.1.0
description:
  - Installs or removes plugins (C(os-*) packages) through the firmware API, the same
    way as System > Firmware > Plugins.
  - Only plugins whose state differs are touched, one at a time; each job is followed
    until the firmware log reports it finished, then the result is confirmed against
    the installed package list.
  - Plugin names are checked against the firmware's plugin list first, so a typo fails
    before anything is changed.
extends_documentation_fragment:
  - dragonsecurity.opnsense.api
options:
  name:
    description:
      - Plugin package names, for example V(os-node_exporter).
    type: list
    elements: str
    required: true
  state:
    description:
      - Whether the plugins should be installed.
    type: str
    choices: [present, absent]
    default: present
  job_timeout:
    description:
      - Seconds to wait for one install or remove job to finish.
    type: int
    default: 900
attributes:
  check_mode:
    support: full
    description: Reports which plugins would be installed or removed.
  diff_mode:
    support: none
    description: Produces no diff.
notes:
  - Installing a plugin can pull in package upgrades. When the firmware asks for a
    reboot, RV(reboot_required) is set; this module never reboots.
author:
  - Dragon Security (@DragonSecurity)
'''

EXAMPLES = r'''
- name: Baseline plugins
  dragonsecurity.opnsense.plugin:
    name: [os-node_exporter, os-qemu-guest-agent]

- name: Remove a troubleshooting plugin
  dragonsecurity.opnsense.plugin:
    name: os-debug
    state: absent
'''

RETURN = r'''
installed:
  description: Plugins installed by this run (or that would be, in check mode).
  returned: always
  type: list
  elements: str
removed:
  description: Plugins removed by this run (or that would be, in check mode).
  returned: always
  type: list
  elements: str
reboot_required:
  description: Whether the firmware reported that a reboot is needed.
  returned: always
  type: bool
'''

import time

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import (
    API_ARGUMENT_SPEC,
    API_MUTUALLY_EXCLUSIVE,
    API_REQUIRED_TOGETHER,
    OPNsenseClient,
    OPNsenseError,
)

POLL_SECONDS = 3
DONE_POLLS = 5  # "done" this often in a row without the wanted result: the job failed


def plugin_states(client) -> dict:
    """Plugin name -> installed (bool), from the firmware's plugin list."""
    info = client.get('core/firmware/info')
    return {p['name']: str(p.get('installed')) == '1' for p in info.get('plugin', [])}


def run_job(module, client, verb: str, name: str, want_installed: bool) -> bool:
    """Start install/remove of one plugin and wait until it is in the wanted state.

    Returns whether the firmware asked for a reboot.
    """
    resp = client.post(f'core/firmware/{verb}/{name}')
    if str(resp.get('status')) != 'ok':
        raise OPNsenseError(f'{verb} {name} was refused: {resp}')

    deadline = time.monotonic() + module.params['job_timeout']
    log, reboot, idle = '', False, 0
    while time.monotonic() < deadline:
        time.sleep(POLL_SECONDS)
        status = client.get('core/firmware/upgradestatus')
        log = str(status.get('log', ''))
        state = status.get('status')
        if state == 'error':
            raise OPNsenseError(f'{verb} {name} failed: {log[-1500:]}')
        if state in ('done', 'reboot'):
            reboot = reboot or state == 'reboot'
            # The status of the previous job reads "done" too: trust the package list.
            if plugin_states(client).get(name) == want_installed:
                return reboot
            # Refusals ("Installation out of date. The update to ... is required.") also end
            # as "done", so a job that is over without the result has failed.
            idle += 1
            if idle >= DONE_POLLS:
                raise OPNsenseError(f'{verb} {name} ended without success: {log[-1500:].strip()}')
        else:
            idle = 0
    raise OPNsenseError(
        f'{verb} {name} did not finish within {module.params["job_timeout"]}s; last log: {log[-1500:]}'
    )


def main():
    module = AnsibleModule(
        argument_spec=dict(
            API_ARGUMENT_SPEC,
            name=dict(type='list', elements='str', required=True),
            state=dict(type='str', choices=['present', 'absent'], default='present'),
            job_timeout=dict(type='int', default=900),
        ),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    names = list(dict.fromkeys(n.strip() for n in module.params['name'] if n.strip()))
    want_installed = module.params['state'] == 'present'
    result = dict(changed=False, installed=[], removed=[], reboot_required=False)

    try:
        client = OPNsenseClient(module)
        states = plugin_states(client)
        unknown = [n for n in names if n not in states]
        if unknown:
            module.fail_json(msg=f"unknown plugins: {', '.join(unknown)} (not in the firmware's "
                                 'plugin list; check the name, or the repository settings)', **result)
        todo = [n for n in names if states[n] != want_installed]
        result['installed' if want_installed else 'removed'] = todo
        result['changed'] = bool(todo)
        if not module.check_mode:
            for name in todo:
                reboot = run_job(module, client, 'install' if want_installed else 'remove',
                                 name, want_installed)
                result['reboot_required'] = result['reboot_required'] or reboot
    except OPNsenseError as err:
        module.fail_json(msg=str(err), **result)

    module.exit_json(**result)


if __name__ == '__main__':
    main()
