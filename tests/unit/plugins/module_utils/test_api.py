# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import error_text


def test_opnsense_error_message_is_extracted_and_flattened():
    body = ('{"errorMessage":"Cannot delete alias PURGE_PROBE. Currently in use by \\n'
            '[OPNsense.Firewall.Filter.rules.rule.2/destination_net] "}')
    assert error_text(body) == ('Cannot delete alias PURGE_PROBE. Currently in use by '
                                '[OPNsense.Firewall.Filter.rules.rule.2/destination_net]')


def test_message_key_and_non_json_bodies():
    assert error_text('{"status":401,"message":"Authentication Failed"}') == 'Authentication Failed'
    assert error_text('<html>bad gateway</html>') == '<html>bad gateway</html>'
    assert error_text('{"result":"failed"}') == '{"result":"failed"}'
