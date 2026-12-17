# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

"""Minimal OPNsense REST API client built on ansible.module_utils.urls.

OPNsense API conventions this relies on:
  * URLs are /api/<module>/<controller>/<command>[/<param>...]
  * authentication is HTTP basic auth with the API key as user and the
    API secret as password
  * mutating calls are POST with a JSON body; read calls are GET
"""

from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import quote

from ansible.module_utils.basic import env_fallback
from ansible.module_utils.urls import open_url


API_ARGUMENT_SPEC = dict(
    firewall=dict(type='str', required=True),
    api_port=dict(type='int', default=443),
    api_key=dict(type='str', no_log=True, fallback=(env_fallback, ['OPNSENSE_API_KEY'])),
    api_secret=dict(type='str', no_log=True, fallback=(env_fallback, ['OPNSENSE_API_SECRET'])),
    api_credential_file=dict(type='path'),
    ssl_verify=dict(type='bool', default=True),
    ssl_ca_file=dict(type='path'),
    api_timeout=dict(type='int', default=30),
)

API_MUTUALLY_EXCLUSIVE = [
    ('api_credential_file', 'api_key'),
    ('api_credential_file', 'api_secret'),
]

API_REQUIRED_TOGETHER = [('api_key', 'api_secret')]


class OPNsenseError(Exception):
    pass


def read_credential_file(path: str) -> tuple[str, str]:
    """Parse the key file OPNsense offers for download (key=... / secret=...)."""
    values = {}
    try:
        with open(path, encoding='utf-8') as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                name, value = line.split('=', 1)
                values[name.strip().lower()] = value.strip()
    except OSError as err:
        raise OPNsenseError(f"cannot read api_credential_file '{path}': {err.strerror}") from err

    if not values.get('key') or not values.get('secret'):
        raise OPNsenseError(
            f"api_credential_file '{path}' must contain 'key=' and 'secret=' lines"
        )
    return values['key'], values['secret']


def error_text(body: str) -> str:
    """OPNsense's own message from an error response, else the body itself.

    Refusals such as deleting an alias that a rule still uses come back as
    HTTP 500 with {"errorMessage": "Cannot delete alias X. Currently in use
    by [...]"}: show that sentence, not the JSON around it.
    """
    try:
        data = json.loads(body)
    except ValueError:
        return body[:500]
    if isinstance(data, dict):
        for key in ('errorMessage', 'message'):
            if isinstance(data.get(key), str) and data[key].strip():
                return ' '.join(data[key].split())
    return body[:500]


class OPNsenseClient:
    def __init__(self, module):
        self.module = module
        params = module.params

        if params.get('api_credential_file'):
            self._key, self._secret = read_credential_file(params['api_credential_file'])
        elif params.get('api_key') and params.get('api_secret'):
            self._key, self._secret = params['api_key'], params['api_secret']
        else:
            raise OPNsenseError(
                'no API credentials: set api_credential_file, or api_key and api_secret '
                '(or OPNSENSE_API_KEY / OPNSENSE_API_SECRET)'
            )
        # Make sure a failing module never echoes them back.
        module.no_log_values.update((self._key, self._secret))

        host = params['firewall'].strip().rstrip('/')
        for prefix in ('https://', 'http://'):
            if host.startswith(prefix):
                host = host[len(prefix):]
        if ':' in host and not host.startswith('['):
            host = f'[{host}]'  # bare IPv6 literal
        self.base_url = f"https://{host}:{params['api_port']}/api"

        self._validate_certs = params['ssl_verify']
        self._ca_path = params.get('ssl_ca_file')
        if self._ca_path and not os.path.isfile(self._ca_path):
            raise OPNsenseError(f"ssl_ca_file '{self._ca_path}' does not exist")
        self._timeout = params['api_timeout']

    def url(self, path: str, *args: str) -> str:
        parts = [path.strip('/')] + [quote(str(a), safe='') for a in args]
        return f"{self.base_url}/{'/'.join(parts)}"

    def get(self, path: str, *args: str):
        return self._request('GET', self.url(path, *args))

    def post(self, path: str, *args: str, data: dict | None = None, timeout: int | None = None):
        return self._request('POST', self.url(path, *args), data if data is not None else {}, timeout)

    def _request(self, method: str, url: str, data: dict | None = None, timeout: int | None = None):
        headers = {'Accept': 'application/json'}
        body = None
        if data is not None:
            body = json.dumps(data)
            headers['Content-Type'] = 'application/json'

        try:
            response = open_url(
                url,
                method=method,
                data=body,
                headers=headers,
                url_username=self._key,
                url_password=self._secret,
                force_basic_auth=True,
                validate_certs=self._validate_certs,
                ca_path=self._ca_path,
                timeout=max(timeout or 0, self._timeout),
                follow_redirects='none',
            )
            raw = response.read()
        except HTTPError as err:
            detail = ''
            try:
                detail = err.read().decode('utf-8', 'replace')[:2000]
            except Exception:  # pylint: disable=broad-except
                pass
            detail = error_text(detail)
            hint = {
                401: ' (check the API key/secret)',
                403: ' (the API user lacks the privilege for this page)',
                404: ' (unknown endpoint: is the plugin installed / the version supported?)',
            }.get(err.code, '')
            raise OPNsenseError(f'{method} {url} -> HTTP {err.code}{hint}: {detail}') from err
        except URLError as err:
            raise OPNsenseError(f'{method} {url} failed: {err.reason}') from err
        except OSError as err:  # timeouts, connection resets
            raise OPNsenseError(f'{method} {url} failed: {err}') from err

        if not raw:
            return {}
        try:
            return json.loads(raw)
        except ValueError as err:
            raise OPNsenseError(
                f'{method} {url} returned non-JSON: {raw[:200]!r}'
            ) from err
