# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

"""Entry point shared by every model-item module.

A module only declares SPEC (and its documentation); argument spec, lookup,
comparison, check mode, diff and apply all come from here, so every module
behaves the same way.
"""

from __future__ import annotations

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import (
    API_ARGUMENT_SPEC,
    API_MUTUALLY_EXCLUSIVE,
    API_REQUIRED_TOGETHER,
    OPNsenseError,
)
from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.resource import (
    LIST_KINDS,
    ModelResource,
    ResourceSpec,
    SettingsResource,
)

ARG_TYPES = {'bool': 'bool', 'int': 'int', 'float': 'float'}


def _arg_type(kind: str) -> dict:
    if kind == 'records':
        return {'type': 'list', 'elements': 'dict'}
    return {'type': 'list', 'elements': 'str'} if kind in LIST_KINDS else {'type': ARG_TYPES.get(kind, 'str')}


def _leaf_arg(spec: dict, opt: str, f: dict) -> dict:
    arg = _arg_type(f.get('kind', 'str'))
    if spec.get('choices', {}).get(opt):
        arg['choices'] = spec['choices'][opt]
    arg['no_log'] = bool(f.get('sensitive') or f.get('secret'))
    return arg


def settings_argument_spec(spec: dict) -> dict:
    """Nested dict options from dotted field names (general.port -> general: {port})."""
    args = dict(API_ARGUMENT_SPEC)
    tree = {}
    for opt, f in spec['fields'].items():
        node = tree
        parts = opt.split('.')
        for part in parts[:-1]:
            node = node.setdefault(part, {'type': 'dict', 'options': {}})['options']
        node[parts[-1]] = _leaf_arg(spec, opt, f)
    args.update(tree)
    args['reload'] = dict(type='bool', default=True)
    if any(f.get('secret') for f in spec['fields'].values()):
        args['update_secrets'] = dict(type='str', choices=['always', 'with_changes'], default='with_changes')
    return args


def run_settings(spec: dict):
    module = AnsibleModule(
        argument_spec=settings_argument_spec(spec),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    resource_spec = ResourceSpec.from_dict(
        {k: v for k, v in spec.items() if k not in ('choices', 'kind')}
    )
    try:
        resource = SettingsResource(module, resource_spec,
                                    update_secrets=module.params.get('update_secrets') or 'with_changes')
        result = resource.ensure_settings(module.params['reload'])
    except OPNsenseError as err:
        module.fail_json(msg=str(err))
    module.exit_json(**result)


def argument_spec(spec: dict) -> dict:
    """Ansible argument spec for a SPEC dict (see tools/generate.py)."""
    args = dict(API_ARGUMENT_SPEC)
    has_secret = False
    for opt, f in spec['fields'].items():
        arg = _arg_type(f.get('kind', 'str'))
        if spec.get('choices', {}).get(opt):
            arg['choices'] = spec['choices'][opt]
        arg['no_log'] = bool(f.get('sensitive') or f.get('secret'))
        if f.get('secret'):
            has_secret = True
        args[opt] = arg
    key = spec.get('key') or []
    args.update(
        state=dict(type='str', choices=['present', 'absent'], default='present'),
        match=dict(type='list', elements='str', default=list(key) if key else None),
        reload=dict(type='bool', default=True),
    )
    if has_secret:
        args['update_secrets'] = dict(type='str', choices=['always', 'on_create'], default='on_create')
    return args


def run(spec: dict):
    module = AnsibleModule(
        argument_spec=argument_spec(spec),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    resource_spec = ResourceSpec.from_dict(
        {k: v for k, v in spec.items() if k not in ('choices',)}
    )
    p = module.params
    try:
        resource = ModelResource(
            module, resource_spec,
            match=p['match'],
            update_secrets=p.get('update_secrets') or 'on_create',
        )
        result = resource.ensure(p['state'], p['reload'])
    except OPNsenseError as err:
        module.fail_json(msg=str(err))
    module.exit_json(**result)
