# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0
"""ModelResource / SettingsResource against an in-memory fake of the OPNsense API.

The fake reproduces the wire quirks seen on a live 26.7 firewall:
  * list fields come back from get<Item> as option maps {key: {value, selected}}
  * an option map whose keys are exactly 0..n-1 is a JSON array, an empty one is []
  * search rows show display text, not keys
"""

from __future__ import annotations

import copy
from dataclasses import replace

import pytest

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import OPNsenseError
from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.resource import (
    Field,
    ModelResource,
    ResourceSpec,
    SettingsResource,
    apply_config,
    equal,
    from_api,
    from_param,
    list_items,
    to_api,
)

UUID0 = '00000000-0000-4000-8000-000000000000'
CATEGORIES = {'c-uuid-1': 'web', 'c-uuid-2': 'dns', 'c-uuid-3': 'mail.example '}  # "%s %s" without port
INTERFACES = {'lan': 'LAN', 'wan': 'WAN'}
LEVELS = ['low', 'mid', 'high']  # keys 0..2 -> serialised as a JSON array

SPEC = ResourceSpec.from_dict({
    'controller': 'test/thing',
    'item': 'Item',
    'root': 'thing',
    'key': ['name', 'kind'],
    'apply': 'test/service/reconfigure',
    'create_defaults': {'enabled': True},
    'fields': {
        'name': {'path': 'name', 'kind': 'str'},
        'kind': {'path': 'kind', 'kind': 'select', 'default': 'a'},
        'enabled': {'path': 'enabled', 'kind': 'bool'},
        'hosts': {'path': 'hosts', 'kind': 'list', 'sep': '\n'},
        'interface': {'path': 'interface', 'kind': 'multiselect'},
        'categories': {'path': 'categories', 'kind': 'multiselect', 'relation': True},
        'level': {'path': 'level', 'kind': 'select'},
        'port': {'path': 'opts.port', 'kind': 'int'},
        'password': {'path': 'password', 'kind': 'str', 'secret': True, 'sensitive': True},
    },
})


def option_map(options: dict, selected: list[str]):
    return {k: {'value': v, 'selected': int(k in selected)} for k, v in options.items()}


class FakeClient:
    def __init__(self):
        self.items = {}
        self.settings = {'general': {'port': '53', 'mode': 'x'}}
        self.calls = []
        self.automatic = set()  # search rows get<Item> cannot return
        self.silent_delete = False  # delItem answers {} (os-wol)
        self.undeletable = None

    def _render(self, raw: dict) -> dict:
        level = raw.get('level', '')
        return {
            'name': raw.get('name', ''),
            'kind': option_map({'a': 'A', 'b': 'B'}, [raw.get('kind', 'a')]),
            'enabled': raw.get('enabled', '0'),
            'hosts': raw.get('hosts', ''),
            'interface': option_map(INTERFACES, raw.get('interface', '').split(',')),
            'categories': option_map(CATEGORIES, raw.get('categories', '').split(',')) or [],
            'level': [{'value': v, 'selected': int(str(i) == level)} for i, v in enumerate(LEVELS)],
            'opts': {'port': raw.get('opts', {}).get('port', '')},
            'password': '',  # write-only
        }

    def get(self, path, *args):
        self.calls.append(('GET', path, args))
        if path == 'test/settings/get':
            return {'testmodel': copy.deepcopy(self.settings)}
        if args:
            if args[0] in self.automatic:
                return []
            return {'thing': self._render(self.items[args[0]])}
        return {'thing': self._render({})}

    def post(self, path, *args, data=None):
        self.calls.append(('POST', path, args, copy.deepcopy(data)))
        verb = path.rsplit('/', 1)[1]
        if verb == 'searchItem':
            rows = [{'uuid': u, 'name': i.get('name'), 'kind': 'display text'}
                    for u, i in self.items.items()]
            return {'rows': rows + [{'uuid': u, 'name': 't1'} for u in self.automatic]}
        if verb == 'addItem':
            if data['thing'].get('name') == 'invalid':
                return {'result': 'failed', 'validations': {'thing.name': 'bad name'}}
            uuid = f'00000000-0000-4000-8000-{len(self.items):012d}'
            self.items[uuid] = data['thing']
            return {'result': 'saved', 'uuid': uuid}
        if verb == 'setItem':
            merged = self.items[args[0]]
            for k, v in data['thing'].items():
                merged[k] = dict(merged.get(k, {}), **v) if isinstance(v, dict) else v
            return {'result': 'saved'}
        if verb == 'delItem':
            if args[0] != self.undeletable:
                del self.items[args[0]]
            return {} if self.silent_delete else {'result': 'deleted'}
        if verb == 'set':
            for section, values in data['testmodel'].items():
                self.settings[section].update(values)
            return {'result': 'saved'}
        if verb == 'reconfigure':
            return {'status': 'ok'}
        raise AssertionError(f'unexpected call {path}')

    def posted(self, verb):
        return [c for c in self.calls if c[0] == 'POST' and c[1].endswith(verb)]


class FakeModule:
    def __init__(self, check_mode=False, **params):
        self.params = dict({o: None for o in SPEC.fields}, **params)
        self.check_mode = check_mode
        self._diff = True


def ensure(client, state='present', check=False, match=None, update_secrets='on_create', **params):
    module = FakeModule(check_mode=check, **params)
    return ModelResource(module, SPEC, client, match=match, update_secrets=update_secrets).ensure(state)


@pytest.fixture
def client():
    return FakeClient()


# --- value normalisation ---------------------------------------------------------

def test_array_encoded_option_map_reads_index_as_key():
    value, options = from_api(Field('level', kind='select'),
                              [{'value': 'low', 'selected': 0}, {'value': 'mid', 'selected': 1}])
    assert value == '1'
    assert options == {'0': 'low', '1': 'mid'}


def test_empty_array_is_an_empty_option_map():
    assert from_api(Field('categories', kind='multiselect'), []) == ([], {})
    assert from_api(Field('level', kind='select'), []) == ('', {})


def test_free_form_list_splits_on_separator():
    assert from_api(Field('hosts', kind='list', sep='\n'), 'a\nb\n') == (['a', 'b'], None)


# --- lifecycle --------------------------------------------------------------------

def test_create_sends_defaults_and_maps_display_names(client):
    r = ensure(client, name='t1', hosts=['10.0.0.1'], interface=['LAN'], categories=['web'], port=8080)
    assert r['changed'] and r['uuid'] == UUID0
    assert client.items[UUID0] == {  # the whole form, as the web UI posts it
        'name': 't1', 'kind': 'a', 'enabled': '1', 'hosts': '10.0.0.1', 'interface': 'lan',
        'categories': 'c-uuid-1', 'level': '', 'opts': {'port': '8080'},
    }
    assert r['diff']['after']['categories'] == ['web']  # relation shown by name
    assert client.posted('reconfigure')


def test_composite_display_names_ignore_stray_spaces(client):
    ensure(client, name='t1', categories=['mail.example', 'web'])
    assert client.items[UUID0]['categories'] == 'c-uuid-3,c-uuid-1'


def test_second_run_is_a_no_op(client):
    params = dict(name='t1', hosts=['b', 'a'], interface=['lan'], categories=['web'], port=8080)
    ensure(client, **params)
    n = len(client.posted('reconfigure'))
    reordered = dict(params)
    reordered['hosts'] = ['a', 'b', 'a']  # order and duplicates ignored
    r = ensure(client, **reordered)
    assert not r['changed']
    assert len(client.posted('reconfigure')) == n


def test_update_sends_the_whole_item_without_secrets(client):
    # Controllers expect the full form: a group posted without its name is renamed to
    # nothing in every rule that uses it.
    ensure(client, name='t1', hosts=['a'], port=1, password='s3cret', categories=['web'])
    r = ensure(client, name='t1', hosts=['a'], port=2)
    assert r['changed']
    assert client.posted('setItem')[-1][3] == {'thing': {
        'name': 't1', 'kind': 'a', 'enabled': '1', 'hosts': 'a', 'interface': '',
        'categories': 'c-uuid-1', 'level': '', 'opts': {'port': '2'},
    }}
    assert client.items[UUID0]['password'] == 's3cret'
    assert r['diff'] == {'before': {'name': 't1', 'hosts': ['a'], 'port': '1'},
                         'after': {'name': 't1', 'hosts': ['a'], 'port': '2'}}


def test_unset_key_option_uses_model_default(client):
    ensure(client, name='t1', kind='a')
    r = ensure(client, name='t1')  # kind defaults to 'a'
    assert not r['changed']


def test_key_distinguishes_items(client):
    ensure(client, name='t1', kind='a')
    r = ensure(client, name='t1', kind='b')
    assert r['changed'] and len(client.items) == 2


def test_check_mode_changes_nothing(client):
    r = ensure(client, check=True, name='t1')
    assert r['changed'] and 'uuid' in r and r['uuid'] is None
    assert not client.items and not client.posted('addItem')


def test_delete_and_absent_again(client):
    ensure(client, name='t1')
    assert ensure(client, state='absent', name='t1')['changed']
    assert not client.items
    assert not ensure(client, state='absent', name='t1')['changed']


def test_silent_delete_is_checked_by_looking(client):
    ensure(client, name='t1')
    client.silent_delete = True
    assert ensure(client, state='absent', name='t1')['changed']
    ensure(client, name='t1')
    client.undeletable = UUID0
    with pytest.raises(OPNsenseError, match='delItem failed'):
        ensure(client, state='absent', name='t1')


def test_write_only_secret_sent_on_create_only(client):
    ensure(client, name='t1', password='s3cret')
    assert client.items[UUID0]['password'] == 's3cret'
    r = ensure(client, name='t1', password='other')
    assert not r['changed']  # on_create: not compared, not sent
    r = ensure(client, name='t1', password='other', update_secrets='always')
    assert r['changed'] and r['diff']['after']['password'] == '<hidden>'


def test_validation_errors_name_the_option(client):
    with pytest.raises(OPNsenseError, match='addItem rejected: name: bad name'):
        ensure(client, name='invalid')


def test_ambiguous_match_is_an_error(client):
    ensure(client, name='t1', kind='a')
    ensure(client, name='t1', kind='b')
    with pytest.raises(OPNsenseError, match='2 items match'):
        ensure(client, name='t1', match=['name'])


def test_missing_key_value_is_an_error(client):
    with pytest.raises(OPNsenseError, match="'name' is required"):
        ensure(client, hosts=['a'])


# --- settings ---------------------------------------------------------------------

SETTINGS = ResourceSpec.from_dict({
    'controller': 'test/settings',
    'root': 'testmodel',
    'apply': 'test/service/reconfigure',
    'fields': {
        'general.port': {'path': 'general.port', 'kind': 'int'},
        'general.mode': {'path': 'general.mode', 'kind': 'str'},
        'general.key': {'path': 'general.key', 'kind': 'str', 'secret': True, 'sensitive': True},
    },
})


def settings(client, check=False, update_secrets='with_changes', **params):
    module = FakeModule(check_mode=check, **params)
    return SettingsResource(module, SETTINGS, client, update_secrets=update_secrets).ensure_settings()


def test_settings_partial_update_and_idempotence(client):
    r = settings(client, general={'port': 5353, 'mode': None})
    assert r['changed']
    assert client.posted('/set')[-1][3] == {'testmodel': {'general': {'port': '5353'}}}
    assert client.settings['general'] == {'port': '5353', 'mode': 'x'}
    assert not settings(client, general={'port': 5353})['changed']


def test_settings_write_only_value_goes_along_with_changes(client):
    # the key never reads back, so comparing it would report a change on every run
    r = settings(client, general={'port': 5353, 'key': 's3cret'})
    assert r['changed'] and client.posted('/set')[-1][3]['testmodel']['general']['key'] == 's3cret'
    assert not settings(client, general={'port': 5353, 'key': 's3cret'})['changed']
    r = settings(client, update_secrets='always', general={'port': 5353, 'key': 'other'})
    assert r['changed'] and r['diff']['after']['general.key'] == '<hidden>'
    assert client.posted('/set')[-1][3] == {'testmodel': {'general': {'key': 'other'}}}


def test_settings_check_mode(client):
    r = settings(client, check=True, general={'mode': 'y'})
    assert r['changed'] and r['diff']['after'] == {'general.mode': 'y'}
    assert client.settings['general']['mode'] == 'x'


# --- rows that are not stored items --------------------------------------------

def test_lookup_skips_rows_get_cannot_return(client):
    client.automatic.add('auto-1')  # same name as the managed item, like 26.7's automatic rules
    assert ensure(client, name='t1')['changed']
    assert not ensure(client, name='t1')['changed']


def test_list_items_in_module_form(client):
    client.automatic.add('auto-1')
    ensure(client, name='t1', hosts=['10.0.0.1'], categories=['web'], password='s3cret', port=8080)
    client.items['bogons'] = {'name': 'bogons'}  # built-in item: id is not a uuid
    module = FakeModule()
    entries = list_items(ModelResource(module, SPEC, client))
    assert entries == [{'name': 't1', 'kind': 'a', 'enabled': True, 'hosts': ['10.0.0.1'],
                        'categories': ['web'], 'port': 8080, 'uuid': UUID0}]
    assert [e['name'] for e in list_items(ModelResource(module, SPEC, client), include_system=True)] == ['t1', 'bogons']
    full = list_items(ModelResource(module, SPEC, client), omit_defaults=False)
    assert 'password' not in full[0] and 'level' in full[0]


# --- values OPNsense chooses, rows, items hidden from search ----------------------

def test_assigned_option_is_matched_but_never_sent(client):
    fields = dict(SPEC.fields, hosts=Field(path='hosts', kind='str', assigned=True))
    spec = replace(SPEC, fields=fields)
    module = FakeModule(name='t1', hosts='gif7')
    ModelResource(module, spec, client).ensure()
    assert 'hosts' not in client.items[UUID0]
    assert not ModelResource(module, spec, client).ensure()['changed']  # not a difference either
    client.items[UUID0]['hosts'] = 'gif0'
    module = FakeModule(hosts='gif0', enabled=False)
    r = ModelResource(module, spec, client, match=['hosts']).ensure()
    assert r['changed'] and r['uuid'] == UUID0
    assert 'hosts' not in client.posted('setItem')[-1][3]['thing']


def test_items_hidden_by_a_setting_are_an_error_not_a_duplicate(client):
    spec = replace(SPEC, listed_when={'get': 'test/settings/get', 'path': 'testmodel.general.mode',
                                      'values': ['manual'], 'hint': 'set it first'})
    with pytest.raises(OPNsenseError, match="while mode is 'x'; set it first"):
        ModelResource(FakeModule(name='t1'), spec, client).ensure()
    assert not client.items
    client.settings['general']['mode'] = 'manual'
    assert ModelResource(FakeModule(name='t1'), spec, client).ensure()['changed']


def test_records_are_compared_and_sent_as_rows():
    f = Field(path='data', kind='records')
    rows, options = from_api(f, [{'network': '192.0.2.0/24', 'action': 'allow'}])
    assert options is None and rows == from_param(f, [{'network': '192.0.2.0/24', 'action': 'allow'}])
    assert to_api(f, rows) == rows
    assert from_api(f, '') == ([], None)


def test_named_ids_are_not_mistaken_for_built_in_items(client):
    client.items['opt1'] = {'name': 'guest'}
    spec = replace(SPEC, named_ids=True)
    assert [e['uuid'] for e in list_items(ModelResource(FakeModule(), spec, client))] == ['opt1']


def test_create_only_options_are_not_compared_or_sent_later(client):
    fields = dict(SPEC.fields, level=Field(path='level', kind='select', create_only=True))
    spec = replace(SPEC, fields=fields, on_update={'kind': 'a'})
    ModelResource(FakeModule(name='t1', level='1'), spec, client).ensure()
    assert client.items[UUID0]['level'] == '1'
    assert not ModelResource(FakeModule(name='t1', level='2'), spec, client).ensure()['changed']
    ModelResource(FakeModule(name='t1', port=9), spec, client).ensure()
    sent = client.posted('setItem')[-1][3]['thing']
    assert 'level' not in sent and sent['kind'] == 'a'


def test_variant_option_picks_the_endpoint(client):
    spec = replace(SPEC, variants={'option': 'kind', 'default': 'a', 'items': {'a': 'Item', 'b': 'Dot'}})
    assert ModelResource(FakeModule(name='t1'), spec, client)._path('add') == 'test/thing/addItem'
    assert ModelResource(FakeModule(name='t1', kind='b'), spec, client)._path('add') == 'test/thing/addDot'


class TypedClient(FakeClient):
    """BIND zones: search and add per type (searchA, addB), get/set/del shared."""

    def post(self, path, *args, data=None):
        verb = path.rsplit('/', 1)[1]
        if verb in ('searchA', 'searchB'):
            self.calls.append(('POST', path, args, data))
            return {'rows': [{'uuid': u, 'name': i.get('name')} for u, i in self.items.items()
                             if i.get('kind', 'a') == verb[-1].lower()]}
        if verb in ('addA', 'addB'):
            data = copy.deepcopy(data)
            data['thing']['kind'] = verb[-1].lower()  # the endpoint decides the type
            return super().post(path[:-len(verb)] + 'addItem', *args, data=data)
        return super().post(path, *args, data=data)


TYPED = replace(SPEC, key=['name'], variants={
    'option': 'kind', 'default': 'a', 'verbs': ['search', 'add'], 'items': {'a': 'A', 'b': 'B'}})


def test_variant_verbs_vary_only_those_endpoints(client):
    r = ModelResource(FakeModule(name='t1', kind='b'), TYPED, client)
    assert (r._path('add'), r._path('get'), r._path('set')) == (
        'test/thing/addB', 'test/thing/getItem', 'test/thing/setItem')


def test_changing_the_variant_converts_the_item_in_place():
    client = TypedClient()
    created = ModelResource(FakeModule(name='t1'), TYPED, client).ensure()
    assert created['changed'] and client.items[UUID0]['kind'] == 'a'
    changed = ModelResource(FakeModule(name='t1', kind='b'), TYPED, client).ensure()
    assert changed['changed'] and list(client.items) == [UUID0]
    assert client.items[UUID0]['kind'] == 'b'
    assert not ModelResource(FakeModule(name='t1', kind='b'), TYPED, client).ensure()['changed']
    assert not ModelResource(FakeModule(name='t1'), TYPED, client).ensure()['changed']  # type left alone
    assert [e['name'] for e in list_items(ModelResource(FakeModule(), TYPED, client))] == ['t1']


def test_outer_whitespace_of_multiline_text_is_not_a_change():
    f = Field(path='crt', kind='str')
    assert equal(f, '-----BEGIN-----\nx\n', '-----BEGIN-----\nx')
    assert not equal(f, '-----BEGIN-----\ny', '-----BEGIN-----\nx')
    assert not equal(f, 'a ', 'a')


class ApplyClient:
    def __init__(self, resp, status):
        self.resp, self.state = resp, status

    def post(self, path):
        return self.resp

    def get(self, path):
        assert path == 'ipsec/service/status'
        return {'status': self.state}


def test_apply_accepts_a_disabled_service_that_was_not_running():
    resp = {'status': 'failed', 'status_msg': 'Service "ipsec" failed to stop.'}
    assert apply_config(ApplyClient(resp, 'disabled'), 'ipsec/service/reconfigure') == resp
    with pytest.raises(OPNsenseError, match='failed to stop'):
        apply_config(ApplyClient(resp, 'running'), 'ipsec/service/reconfigure')
    with pytest.raises(OPNsenseError, match='failed to start'):
        apply_config(ApplyClient({'status': 'failed', 'status_msg': 'failed to start'}, 'disabled'), 'x/service/reconfigure')
