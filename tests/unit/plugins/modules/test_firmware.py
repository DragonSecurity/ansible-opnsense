# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import pytest

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import OPNsenseError
from ansible_collections.dragonsecurity.opnsense.plugins.modules import firmware


class FakeClient:
    """Answers each poll with the next (uptime, upgradestatus); None is an unreachable API."""

    def __init__(self, polls):
        self.polls = [('1 days, 00:00:00', None)] + polls
        self.status = None

    def get(self, path):
        if path == 'core/firmware/upgradestatus':
            return self.status
        poll = self.polls.pop(0)
        if poll is None:
            raise OPNsenseError('connection refused')
        uptime, self.status = poll
        return {'uptime': uptime}

    def post(self, path):
        return {'status': 'ok'}


UP = '1 days, 00:01:00'
STALE = (UP, {'status': 'done', 'log': '***GOT REQUEST TO CHECK***\n***DONE***'})
RUNNING = (UP, {'status': 'running', 'log': '***GOT REQUEST TO UPDATE***'})


def run(monkeypatch, polls):
    monkeypatch.setattr(firmware, 'POLL_SECONDS', 0)
    return firmware.Updater(FakeClient(polls), 60).update()


def test_update_ignores_the_previous_jobs_log_and_web_restart(monkeypatch):
    done = (UP, {'status': 'done', 'log': '***GOT REQUEST TO UPDATE***\n***DONE***'})
    assert run(monkeypatch, [STALE, RUNNING, None, RUNNING, done]) is False


def test_update_waits_until_the_firewall_is_back_from_a_reboot(monkeypatch):
    reboot = (UP, {'status': 'reboot', 'log': '***GOT REQUEST TO UPDATE***\n***REBOOT***'})
    assert run(monkeypatch, [RUNNING, reboot, reboot, None, None, ('00:00:40', None)]) is True


def test_update_reports_a_partial_failure(monkeypatch):
    failed = (UP, {'status': 'done', 'log': '***GOT REQUEST TO UPDATE***\nPartial update failure detected\n***DONE***'})
    with pytest.raises(OPNsenseError, match='Partial update failure'):
        run(monkeypatch, [failed])


@pytest.mark.parametrize('text, seconds', [
    ('00:01:05', 65), ('1 day, 00:00:01', 86401), ('3 days, 01:00:00', 262800), ('', None),
])
def test_uptime_seconds(text, seconds):
    assert firmware.uptime_seconds(text) == seconds


def test_package_list_accepts_php_empty_map():
    assert firmware.package_list({'all_packages': []}) == []
    assert firmware.package_list({'all_packages': {'a': {'name': 'a'}}}) == [{'name': 'a'}]
