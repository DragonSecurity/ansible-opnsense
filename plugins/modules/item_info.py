#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

DOCUMENTATION = r'''
module: item_info
short_description: List the items of any item module, in that module's option form
version_added: 0.3.0
description:
  - Reads every item of one resource (aliases, filter rules, host overrides, ...) and
    returns each as a dict of the options of the module named in O(resource).
  - Entries can be fed back to that module unchanged, so the output works as an export of
    an existing firewall into inventory, and as the list of what exists, for example to
    find items that inventory does not manage.
  - Related items are given by name and option fields by key, as the modules accept them.
  - Never changes anything.
extends_documentation_fragment:
  - dragonsecurity.opnsense.api
options:
  resource:
    description:
      - Name of an item module of this collection, without the collection prefix, for
        example V(alias), V(firewall_filter_rule) or V(unbound_host_override).
      - Settings modules are not item modules; run them in check mode with diff instead.
    type: str
    required: true
  omit_defaults:
    description:
      - Leave out values equal to OPNsense's defaults for a new item, which keeps exports
        short. The options that identify an item are always included.
    type: bool
    default: true
  include_system:
    description:
      - Include items OPNsense maintains itself, whose id is not a uuid, such as the
        built-in aliases C(bogons), C(sshlockout) or C(__lan_network). They cannot be
        managed through inventory.
    type: bool
    default: false
  include_sensitive:
    description:
      - Include sensitive values (keys, passwords that OPNsense returns). Write-only
        secrets are never returned by OPNsense in the first place.
    type: bool
    default: false
attributes:
  check_mode:
    support: full
    description: Read-only; runs the same in check mode.
  diff_mode:
    support: none
    description: Produces no diff.
author:
  - Dragon Security (@DragonSecurity)
'''

EXAMPLES = r'''
- name: Export filter rules in the form roles and the module accept
  dragonsecurity.opnsense.item_info:
    resource: firewall_filter_rule
  register: rules

- name: Write them as inventory, without the uuids
  ansible.builtin.copy:
    content: >-
      {{ {'opnsense_filter_rules': rules.entries | map('dict2items')
          | map('rejectattr', 'key', 'equalto', 'uuid') | map('items2dict') | list} | to_nice_yaml }}
    dest: exports/filter_rules.yml
  delegate_to: localhost
'''

RETURN = r'''
entries:
  description:
    - One dict per item, keyed by the options of the module named in O(resource), plus
      C(uuid).
  returned: always
  type: list
  elements: dict
key:
  description: The options that identify an item of this resource.
  returned: always
  type: list
  elements: str
'''

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import (
    API_ARGUMENT_SPEC,
    API_MUTUALLY_EXCLUSIVE,
    API_REQUIRED_TOGETHER,
    OPNsenseError,
)
from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.catalog import CATALOG
from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.resource import (
    ModelResource,
    ResourceSpec,
    list_items,
)


def main():
    module = AnsibleModule(
        argument_spec=dict(
            API_ARGUMENT_SPEC,
            resource=dict(type='str', required=True),
            omit_defaults=dict(type='bool', default=True),
            include_sensitive=dict(type='bool', default=False),
            include_system=dict(type='bool', default=False),
        ),
        mutually_exclusive=API_MUTUALLY_EXCLUSIVE,
        required_together=API_REQUIRED_TOGETHER,
        supports_check_mode=True,
    )
    name = module.params['resource'].split('.')[-1]
    if name not in CATALOG:
        module.fail_json(msg=f"'{name}' is not an item module of this collection; "
                             f"item modules: {', '.join(sorted(CATALOG))}")
    spec = ResourceSpec.from_dict(CATALOG[name])
    try:
        resource = ModelResource(module, spec)
        hidden = resource.hidden_reason()
        if hidden:
            module.warn(hidden)
        items = list_items(resource, module.params['omit_defaults'],
                           module.params['include_sensitive'], module.params['include_system'])
    except OPNsenseError as err:
        module.fail_json(msg=str(err))
    module.exit_json(changed=False, entries=items, key=spec.key)


if __name__ == '__main__':
    main()
