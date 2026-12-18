#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

DOCUMENTATION = r'''
module: firmware
short_description: Update OPNsense within its release series
version_added: 0.4.0
description:
  - Asks the configured mirror for updates and installs them, the same way as
    System > Firmware > Updates, for example from 26.7.11p1 to 26.7.11p2.
  - Waits until the firmware log reports the end of the update and, when the firewall
    reboots, until its API answers again. Then checks that nothing is left to update.
  - Never moves to another release series (26.7 to 27.1); RV(upgrade_available) tells when
    one is offered.
extends_documentation_fragment:
  - dragonsecurity.opnsense.api
options:
  state:
    description:
      - V(latest) installs what is available.
      - V(checked) only looks for updates and reports them.
    type: str
    choices: [latest, checked]
    default: latest
  reboot:
    description:
      - Allows an update that makes the firewall reboot. OPNsense reboots by itself
        when the kernel or base system changes, so with V(false) the module fails
        before installing such an update.
    type: bool
    default: false
  job_timeout:
    description:
      - Seconds to wait for an update to finish, the reboot included.
    type: int
    default: 1800
attributes:
  check_mode:
    support: full
    description: Looks for updates and reports them without installing any.
  diff_mode:
    support: none
    description: Produces no diff.
notes:
  - Looking for updates refreshes the firewall's own record of available updates, also
    in check mode.
  - The API is briefly away while the web interface restarts, which happens on every update.
seealso:
  - module: dragonsecurity.opnsense.snapshot
  - module: dragonsecurity.opnsense.plugin
author:
  - Dragon Security (@DragonSecurity)
'''

EXAMPLES = r'''
- name: Which updates are there?
  dragonsecurity.opnsense.firmware:
    state: checked
  register: updates

- name: Update, with a reboot if it needs one
  dragonsecurity.opnsense.firmware:
    reboot: true
'''

RETURN = r'''
version_before:
  description: Version when the module started.
  returned: success
  type: str
version:
  description: Version now.
  returned: success
  type: str
packages:
  description: Packages updated (or that would be), as reported by the first check.
  returned: success
  type: list
  elements: dict
  sample: [{"name": "opnsense", "old": "26.7.11p1", "new": "26.7.11p2", "reason": "upgrade", "repository": "OPNsense"}]
reboot_required:
  description: Whether installing the available updates reboots the firewall.
  returned: success
  type: bool
rebooted:
  description: Whether the firewall rebooted during this run.
  returned: success
  type: bool
upgrade_available:
  description: The next release series, when one is offered; empty otherwise.
  returned: success
  type: str
message:
  description: OPNsense's own summary of the last check.
  returned: success
  type: str
'''

import re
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
CHECK_TIMEOUT = 300  # the check is synchronous and talks to the mirror
MAX_ROUNDS = 3  # an update of the updater itself can reveal more updates
STARTED = 'GOT REQUEST TO UPDATE'
PARTIAL = 'Partial update failure'


def uptime_seconds(text) -> int | None:
    """'1 days, 02:03:04' or '02:03:04' -> seconds; None when unreadable."""
    match = re.search(r'(?:(\d+)\s+days?,?\s+)?(\d+):(\d+):(\d+)', str(text or ''))
    if not match:
        return None
    days, hours, minutes, seconds = (int(g or 0) for g in match.groups())
    return ((days * 24 + hours) * 60 + minutes) * 60 + seconds


def package_list(status) -> list:
    """The packages of a check result; PHP sends an empty map as a list."""
    packages = status.get('all_packages') or {}
    return list(packages.values()) if isinstance(packages, dict) else list(packages)


class Updater:
    def __init__(self, client, job_timeout):
        self.client = client
        self.job_timeout = job_timeout

    def check(self) -> dict:
        if self.client.get('core/firmware/running').get('status') != 'ready':
            raise OPNsenseError('another firmware job is running on the firewall; try again when it is done')
        status = self.client.post('core/firmware/status', timeout=CHECK_TIMEOUT)
        if status.get('status') == 'error' or not status.get('product'):
            raise OPNsenseError(f"looking for updates failed: {status.get('status_msg', status)}")
        if status['product'].get('product_check') is None:
            raise OPNsenseError('looking for updates gave no result; see the firmware log on the firewall')
        return status

    def uptime(self) -> int:
        seconds = uptime_seconds(self.client.get('diagnostics/system/system_time').get('uptime'))
        if seconds is None:
            raise OPNsenseError('cannot read the uptime of the firewall, which is how a reboot is recognised')
        return seconds

    def update(self) -> bool:
        """Run one update to its end. Returns whether the firewall rebooted."""
        before, start = self.uptime(), time.monotonic()
        resp = self.client.post('core/firmware/update')
        if resp.get('status') != 'ok':
            raise OPNsenseError(f'the update was refused: {resp}')

        log, problem, rebooting = '', '', False
        while time.monotonic() - start < self.job_timeout:
            time.sleep(POLL_SECONDS)
            try:
                # Unreachable while the web interface restarts and during a reboot.
                if self.uptime() < before:
                    return True
                if rebooting:
                    continue
                status = self.client.get('core/firmware/upgradestatus')
            except OPNsenseError as err:
                problem = str(err)
                continue
            problem = ''
            # Until the job has started, the log is that of the check before it.
            if STARTED not in str(status.get('log', '')):
                continue
            log = str(status['log'])
            if PARTIAL in log:
                raise OPNsenseError(f'the update failed: {log[-1500:].strip()}')
            if status.get('status') == 'done':
                return False
            rebooting = status.get('status') == 'reboot'
        raise OPNsenseError(
            f"the update did not finish within {self.job_timeout}s"
            f"{' (the firewall is rebooting)' if rebooting else ''}; "
            f"{f'last problem: {problem}; ' if problem else ''}last log: {log[-1500:].strip()}"
        )


def main():
    module = AnsibleModule(
        argument_spec=dict(
            API_ARGUMENT_SPEC,
            state=dict(type='str', choices=['latest', 'checked'], default='latest'),
            reboot=dict(type='bool', default=False),
            job_timeout=dict(type='int', default=1800),
        ),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    result = dict(changed=False, rebooted=False)

    def report(status):
        result.update(
            version=status['product'].get('product_version', ''),
            upgrade_available=str(status.get('upgrade_major_version') or ''),
            message=status.get('status_msg', ''),
        )

    try:
        updater = Updater(OPNsenseClient(module), module.params['job_timeout'])
        status = updater.check()
        report(status)
        result.update(
            version_before=result['version'],
            packages=package_list(status),
            # status "upgrade" is about the next series, so not about this update
            reboot_required=status.get('status') == 'update' and str(status.get('status_reboot')) == '1',
        )
        if module.params['state'] == 'latest':
            rounds = 0
            while status.get('status') == 'update':
                if rounds == MAX_ROUNDS:
                    raise OPNsenseError(f"updates are still left after {rounds} rounds: {result['message']}")
                if str(status.get('status_reboot')) == '1' and not module.params['reboot']:
                    raise OPNsenseError(f"{result['message']} Set reboot=true to allow it.")
                result['changed'] = True
                if module.check_mode:
                    break
                result['rebooted'] = updater.update() or result['rebooted']
                rounds += 1
                status = updater.check()
                report(status)
    except OPNsenseError as err:
        module.fail_json(msg=str(err), **result)

    module.exit_json(**result)


if __name__ == '__main__':
    main()
