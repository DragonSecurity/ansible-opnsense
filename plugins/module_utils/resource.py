# -*- coding: utf-8 -*-
# Copyright 2026 Dragon Security
# SPDX-License-Identifier: Apache-2.0

"""Generic create/update/delete for OPNsense MVC model items.

Most OPNsense pages are backed by an ApiMutableModelControllerBase which
exposes the same verbs for each item collection:

    POST  <ctrl>/search<Item>              list rows
    GET   <ctrl>/get<Item>[/<uuid>]        one item (no uuid: a blank template),
                                           list fields expanded to option maps
    POST  <ctrl>/add<Item>                 {"<root>": {...}}
    POST  <ctrl>/set<Item>/<uuid>          {"<root>": {...}}
    POST  <ctrl>/del<Item>/<uuid>
    POST  <apply>                          reconfigure / apply

A module describes the item once (a spec dict, normally generated from the
OPNsense model XML by tools/generate.py) and ModelResource does lookup,
idempotent comparison, check mode, diff and apply.

Field kinds:
  str          plain value
  bool         stored as "1"/"0"
  int, float   compared numerically
  list         free-form multi-value (BaseSetField AsList), joined with `sep`
  select       one key of an option list (BaseListField)
  multiselect  several keys of an option list, joined with ","
  records      rows of a sub-table, as a list of dicts of text values
select/multiselect accept either the option key or its exact display text;
with `relation` the diff shows display text instead of uuids.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from ansible_collections.dragonsecurity.opnsense.plugins.module_utils.api import (
    OPNsenseClient,
    OPNsenseError,
)


class ItemNotFound(OPNsenseError):
    """get<Item> has no item for this id.

    Search results can include rows that are not stored items: for filter rules
    26.7 lists its automatic rules (default deny, anti-lockout, ...) with
    pseudo-uuids, and get<Item> answers those with an empty list.
    """


LIST_KINDS = ('list', 'multiselect')
OPTION_KINDS = ('select', 'multiselect')


@dataclass(frozen=True)
class Field:
    path: str                   # dotted path inside the item, e.g. "content" or "option_data.domain_name"
    kind: str = 'str'
    sep: str = ','
    relation: bool = False      # select of other items (uuids)
    secret: bool = False        # write-only: the API does not return the stored value
    sensitive: bool = False     # hidden from logs and diffs
    default: str | None = None  # OPNsense default, used to identify an item when the option is unset
    assigned: bool = False      # chosen by OPNsense (gif0, bridge1): usable in `match`, never sent
    create_only: bool = False   # instruction for creating (key size, lifetime): not compared or sent later


@dataclass
class ResourceSpec:
    controller: str                     # e.g. 'unbound/settings'
    item: str = 'Item'                  # verb suffix: searchItem, getItem, ... ('' for plain verbs)
    root: str = ''                      # payload root key, e.g. 'host'
    key: list = field(default_factory=list)   # default identity: option names
    apply: str | None = None            # POSTed after a change; None = nothing to apply
    fields: dict = field(default_factory=dict)  # option name -> Field
    search: str | None = None           # search verb when not search<Item> (e.g. searchJobs)
    create_defaults: dict = field(default_factory=dict)  # option -> value sent on create when unset
    # Search leaves stored items out unless a setting has one of some values:
    # {'get': endpoint, 'path': dotted path, 'values': [...], 'hint': what to do}
    listed_when: dict | None = None
    on_update: dict = field(default_factory=dict)  # option -> value always sent on update
    # One module over several endpoints, picked by an option:
    # {'option': 'type', 'default': 'forward', 'items': {'forward': 'Forward', 'dot': 'Dot'}}
    # With 'verbs', only those verbs are per variant and the rest use `item`
    # (BIND: searchPrimaryDomain and addPrimaryDomain, but getDomain); lookups
    # then search every variant, so changing the option updates the item.
    variants: dict | None = None
    named_ids: bool = False             # ids are names (opt1), not uuids, for ordinary items too

    @classmethod
    def from_dict(cls, data: dict) -> 'ResourceSpec':
        data = dict(data)
        data['fields'] = {o: Field(**f) for o, f in data['fields'].items()}
        key = data.get('key') or []
        data['key'] = [key] if isinstance(key, str) else list(key)
        return cls(**data)


# --- value conversion -------------------------------------------------------

def _is_option_map(value) -> bool:
    return isinstance(value, dict) and bool(value) and all(
        isinstance(v, dict) and 'selected' in v for v in value.values()
    )


def _truthy(value) -> bool:
    return str(value).strip().lower() in ('1', 'true', 'yes', 'on')


def dig(data: dict, dotted: str):
    for part in dotted.split('.'):
        if not isinstance(data, dict):
            return None
        data = data.get(part)
    return data


def bury(data: dict, dotted: str, value):
    parts = dotted.split('.')
    for part in parts[:-1]:
        data = data.setdefault(part, {})
    data[parts[-1]] = value


def from_api(spec: Field, value):
    """Normalize a get<Item> value; returns (value, option map or None)."""
    options = None
    if spec.kind == 'records':
        return [{k: str(v) for k, v in row.items()} for row in value or [] if isinstance(row, dict)], None
    if isinstance(value, list) and all(isinstance(v, dict) and 'selected' in v for v in value) \
            and (value or spec.kind in OPTION_KINDS):
        # PHP serialises an option map whose keys are exactly 0..n-1 (or that is
        # empty) as a JSON array: the index is the option key.
        value = {str(i): v for i, v in enumerate(value)}
    if isinstance(value, dict):
        if _is_option_map(value):
            options = {k: str(v.get('value', k)) for k, v in value.items()}
            chosen = [k for k, v in value.items() if _truthy(v.get('selected', 0))]
        else:  # empty option list
            options, chosen = {}, []
        if spec.kind in LIST_KINDS:
            return [c for c in chosen if c != ''], options
        return (chosen[0] if chosen else ''), options

    if spec.kind in LIST_KINDS:
        if isinstance(value, list):
            return [str(v) for v in value if str(v) != ''], None
        sep = spec.sep if spec.kind == 'list' else ','
        return [v for v in str(value or '').split(sep) if v.strip() != ''], None
    if spec.kind == 'bool':
        return _truthy(value), None
    return ('' if value is None else str(value)), None


def from_param(spec: Field, value):
    if spec.kind == 'records':
        return [{k: str(v) for k, v in row.items()} for row in value]
    if spec.kind in LIST_KINDS:
        return [str(v) for v in value]
    if spec.kind == 'bool':
        return bool(value)
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return value if isinstance(value, str) else str(value)


def to_api(spec: Field, value):
    if spec.kind == 'records':
        return value
    if spec.kind == 'list':
        return spec.sep.join(value)
    if spec.kind == 'multiselect':
        return ','.join(value)
    if spec.kind == 'bool':
        return '1' if value else '0'
    return str(value)


def equal(spec: Field, current, desired) -> bool:
    if spec.kind in LIST_KINDS:
        return sorted(set(current or [])) == sorted(set(desired or []))
    if spec.kind in ('int', 'float'):
        try:
            return float(current) == float(desired)
        except (TypeError, ValueError):
            return str(current) == str(desired)
    if spec.kind == 'str' and '\n' in str(desired).strip():  # PEM blocks and scripts: outer whitespace is lost
        return str(current).strip() == str(desired).strip()
    return current == desired


def apply_config(client: OPNsenseClient, endpoint: str) -> dict:
    """POST a reconfigure/apply endpoint and raise unless it succeeded."""
    resp = client.post(endpoint)
    status = str(resp.get('status', '')).strip().lower() if isinstance(resp, dict) else ''
    if not status or status == 'done' or status.startswith('ok'):
        return resp
    # With the service switched off OPNsense stops it, and reports a failure when it was
    # not running in the first place (IPsec). That is the state we asked for.
    if 'failed to stop' in str(resp.get('status_msg', '')):
        state = client.get(endpoint.rsplit('/', 1)[0] + '/status')
        if isinstance(state, dict) and state.get('status') in ('disabled', 'stopped'):
            return resp
    raise OPNsenseError(f'{endpoint} returned: {resp}')


# --- resource ---------------------------------------------------------------

class ModelResource:
    def __init__(self, module, spec: ResourceSpec, client: OPNsenseClient | None = None,
                 match: list | None = None, update_secrets: str = 'on_create'):
        self.module = module
        self.spec = spec
        self.client = client or OPNsenseClient(module)
        self.match = list(match or spec.key)
        self.update_secrets = update_secrets
        self.item = spec.item
        self.variant = spec.item
        if spec.variants:
            chosen = module.params.get(spec.variants['option']) or spec.variants['default']
            self.variant = spec.variants['items'][chosen]
            if not spec.variants.get('verbs'):
                self.item = self.variant
        self.options = {}   # option name -> {key: display} from the last read
        self.result = dict(changed=False, diff=dict(before={}, after={}))

    def _path(self, verb: str, variant: str | None = None) -> str:
        if verb == 'search' and self.spec.search:
            return f'{self.spec.controller}/{self.spec.search}'
        if self.spec.variants and verb in self.spec.variants.get('verbs', ()):
            return f'{self.spec.controller}/{verb}{variant or self.variant}'
        return f'{self.spec.controller}/{verb}{variant or self.item}'

    def search_rows(self, every_variant: bool = False) -> list:
        """Search rows; of every variant when asked or when only some verbs vary."""
        variants = self.spec.variants
        if variants and (every_variant or variants.get('verbs')):
            names = list(dict.fromkeys(variants['items'].values()))
        else:
            names = [None]
        rows = []
        for name in names:
            rows += self.client.post(self._path('search', name),
                                     data={'current': 1, 'rowCount': -1}).get('rows', [])
        return rows

    # --- reads ---------------------------------------------------------------

    def read(self, uuid: str | None = None) -> dict:
        """Read one item (or, without uuid, the blank template)."""
        data = self.client.get(self._path('get'), *([uuid] if uuid else []))
        # A root may be dotted: the proxy PAC endpoints answer {"pac": {"match": {...}}}.
        item = dig(data, self.spec.root) if self.spec.root else data
        if not isinstance(item, dict) or not item:
            raise ItemNotFound(f"{self._path('get')}{'/' + uuid if uuid else ''} returned no item")
        current = {}
        for opt, f in self.spec.fields.items():
            value, options = from_api(f, dig(item, f.path))
            current[opt] = value
            if options is not None and f.kind in OPTION_KINDS:
                self.options[opt] = options
        return current

    def find(self) -> tuple[str | None, dict | None]:
        """Locate the item whose `match` fields equal the requested values."""
        if not self.match:
            raise OPNsenseError('this resource has no natural key: set `match` to the options '
                                'that identify an item')
        want = {}
        for opt in self.match:
            if opt not in self.spec.fields:
                raise OPNsenseError(f"match: '{opt}' is not an option of this module")
            value = self.module.params.get(opt)
            if value is None:
                value = self.spec.fields[opt].default
            if value is None:
                raise OPNsenseError(f"'{opt}' is required: it identifies the item (see `match`)")
            want[opt] = self._map_options(opt, from_param(self.spec.fields[opt], value))

        rows = self.search_rows()

        # Cheap pre-filter on plain text keys (search rows show display text for list fields).
        def row_may_match(row):
            for opt, value in want.items():
                f = self.spec.fields[opt]
                if f.kind == 'str' and '.' not in f.path and f.path in row and not self.options.get(opt):
                    if str(row[f.path]) != value:
                        return False
            return True

        found = []
        for row in filter(row_may_match, rows):
            try:
                current = self.read(row['uuid'])
            except ItemNotFound:
                continue  # not a stored item (e.g. an automatic filter rule)
            if all(equal(self.spec.fields[o], current.get(o), v) for o, v in want.items()):
                found.append((row['uuid'], current))
        if len(found) > 1:
            raise OPNsenseError(
                f"{len(found)} items match {want}; add options to `match` to tell them apart"
            )
        if not found:
            self.check_listed()
        return found[0] if found else (None, None)

    def hidden_reason(self) -> str | None:
        """Why search may leave stored items out right now, if it does."""
        cond = self.spec.listed_when
        if not cond:
            return None
        value = from_api(Field(path=cond['path'], kind='select'), dig(self.client.get(cond['get']), cond['path']))[0]
        if value in cond['values']:
            return None
        return f"OPNsense does not list these items while {cond['path'].split('.')[-1]} is '{value}'; {cond['hint']}"

    def check_listed(self):
        """Without this a stored but unlisted item looks absent and is added again on every run."""
        reason = self.hidden_reason()
        if reason:
            raise OPNsenseError(reason)

    # --- option-list mapping -------------------------------------------------

    def _map_options(self, opt: str, value):
        """Option keys pass as-is; an exact display name maps to its key.

        Anything else is sent unchanged: several option lists also accept free
        values (networks in rules, for example), and OPNsense's own validation
        reports what is invalid.
        """
        f = self.spec.fields[opt]
        options = self.options.get(opt)
        if f.kind not in OPTION_KINDS or not options:
            return value
        values = value if isinstance(value, list) else [value]
        out = []
        for v in values:
            keys = []
            if v not in options:
                keys = [k for k, display in options.items() if display == v]
                if not keys:  # composite names such as "%s %s" leave stray spaces
                    keys = [k for k, display in options.items() if ' '.join(display.split()) == ' '.join(str(v).split())]
            out.append(keys[0] if len(keys) == 1 else v)
        return out if isinstance(value, list) else out[0]

    def _display(self, opt: str, value):
        f = self.spec.fields[opt]
        options = self.options.get(opt) or {}
        if not f.relation:
            return value
        if isinstance(value, list):
            return [options.get(v, v) for v in value]
        return options.get(value, value)

    # --- writes --------------------------------------------------------------

    def desired(self, creating: bool) -> dict:
        out = {}
        for opt, f in self.spec.fields.items():
            value = self.module.params.get(opt)
            if value is None and creating:
                value = self.spec.create_defaults.get(opt)
            if value is None or f.assigned:
                continue
            if not creating and (f.create_only or (f.secret and self.update_secrets == 'on_create')):
                continue
            out[opt] = self._map_options(opt, from_param(f, value))
        return out

    def _whole(self, current: dict, changes: dict) -> dict:
        """The item as the web UI posts it: every current value, with the changes on top.

        Controllers rely on the whole form. Without it, changing the description of
        an interface group renames the group to nothing in the rules that use it, and
        changing a WireGuard peer removes it from its instances. Sensitive values stay
        out: they may come back masked or hashed.
        """
        keep = {o: v for o, v in current.items()
                if not (self.spec.fields[o].secret or self.spec.fields[o].sensitive
                        or self.spec.fields[o].assigned or self.spec.fields[o].create_only)}
        return {**keep, **self.spec.on_update, **changes}

    def _write(self, verb: str, values: dict, uuid: str | None = None) -> str | None:
        payload = {}
        for opt, value in values.items():
            f = self.spec.fields[opt]
            bury(payload, f.path, to_api(f, value))
        body = payload
        if self.spec.root:
            body = {}
            bury(body, self.spec.root, payload)
        resp = self.client.post(self._path(verb), *([uuid] if uuid else []), data=body)
        self._check(resp, verb)
        return resp.get('uuid', uuid)

    def _suffix(self) -> str:
        return self.item

    def _check(self, resp: dict, verb: str):
        if isinstance(resp, dict) and resp.get('result') in ('saved', 'deleted'):
            return
        validations = resp.get('validations') if isinstance(resp, dict) else None
        if validations:
            prefix = f"{self.spec.root.rsplit('.', 1)[-1]}." if self.spec.root else ''
            path_to_opt = {f.path: o for o, f in self.spec.fields.items()}
            msgs = []
            for name, msg in validations.items():
                short = name[len(prefix):] if name.startswith(prefix) else name
                if isinstance(msg, list):
                    msg = ' '.join(str(m) for m in msg)
                msgs.append(f'{path_to_opt.get(short, short)}: {msg}')
            raise OPNsenseError(f'{verb}{self._suffix()} rejected: ' + '; '.join(msgs))
        raise OPNsenseError(f'{verb}{self._suffix()} failed: {resp}')

    def _delete(self, uuid: str):
        resp = self.client.post(self._path('del'), uuid)
        # Some plugin controllers (os-wol 26.7) delete but forget to return the result:
        # an empty answer is accepted when the item is gone.
        if not resp and self.find()[0] is None:
            return
        self._check(resp, 'del')

    def apply(self):
        if self.spec.apply:
            apply_config(self.client, self.spec.apply)

    # --- desired-state logic -------------------------------------------------

    def _shown(self, values: dict) -> dict:
        return {o: ('<hidden>' if self.spec.fields[o].secret or self.spec.fields[o].sensitive
                    else self._display(o, v))
                for o, v in values.items()}

    def ensure(self, state: str = 'present', reload: bool = True) -> dict:
        check = self.module.check_mode
        blank = self.read()  # the empty form; also the option lists for mapping names to keys
        uuid, current = self.find()

        if state == 'absent':
            if uuid:
                self.result.update(changed=True, uuid=uuid)
                self.result['diff']['before'] = self._shown(current)
                if not check:
                    self._delete(uuid)
            return self._finish(reload)

        if uuid is None:
            want = self.desired(creating=True)
            self.result['changed'] = True
            self.result['diff']['after'] = self._shown(want)
            if not check:
                # The web UI posts the whole form; some models only validate because of it
                # (os-nginx defaults verify_client to "Off" where the option is "off").
                uuid = self._write('add', self._whole(blank, want))
            self.result['uuid'] = uuid
            return self._finish(reload)

        want = self.desired(creating=False)
        changes = {
            o: v for o, v in want.items()
            if self.spec.fields[o].secret or not equal(self.spec.fields[o], current.get(o), v)
        }
        self.result['uuid'] = uuid
        before = {o: current.get(o) for o in want}
        self.result['diff']['before'] = self._shown(before)
        self.result['diff']['after'] = self._shown(dict(before, **changes))
        if changes:
            self.result['changed'] = True
            if not check:
                self._write('set', self._whole(current, changes), uuid)
        return self._finish(reload)

    def _finish(self, reload: bool) -> dict:
        if self.result['changed'] and reload and not self.module.check_mode:
            self.apply()
        if not self.module._diff:
            self.result.pop('diff')
        return self.result


class SettingsResource(ModelResource):
    """Whole-model settings: GET <ctrl>/get, POST <ctrl>/set.

    Option names are dotted paths into the module's nested dict options
    (``general.port``); only leaves the user set are compared and written.
    """

    def __init__(self, module, spec: ResourceSpec, client: OPNsenseClient | None = None,
                 update_secrets: str = 'with_changes'):
        super().__init__(module, spec, client)
        self.update_secrets = update_secrets

    def _suffix(self) -> str:
        return ''  # settings have plain get/set

    def _leaf_params(self) -> dict:
        out = {}

        def walk(value, prefix):
            if isinstance(value, dict) and f'{prefix}' not in self.spec.fields:
                for k, v in value.items():
                    if v is not None:
                        walk(v, f'{prefix}.{k}' if prefix else k)
            elif value is not None and prefix in self.spec.fields:
                out[prefix] = value

        for top in {o.split('.')[0] for o in self.spec.fields}:
            if self.module.params.get(top) is not None:
                walk(self.module.params[top], top)
        return out

    def read_settings(self) -> dict:
        data = self.client.get(f'{self.spec.controller}/get')
        model = data.get(self.spec.root) if isinstance(data, dict) else None
        if not isinstance(model, dict):
            raise OPNsenseError(f'{self.spec.controller}/get returned no {self.spec.root!r} settings')
        current = {}
        for opt, f in self.spec.fields.items():
            value, options = from_api(f, dig(model, f.path))
            current[opt] = value
            if options is not None and f.kind in OPTION_KINDS:
                self.options[opt] = options
        return current

    def ensure_settings(self, reload: bool = True) -> dict:
        current = self.read_settings()
        want = {o: self._map_options(o, from_param(self.spec.fields[o], v))
                for o, v in self._leaf_params().items()}
        # Write-only values read back empty: they cannot be compared, so they go along
        # with other changes, or on every run with update_secrets=always.
        secrets = {o: v for o, v in want.items() if self.spec.fields[o].secret}
        changes = {o: v for o, v in want.items()
                   if o not in secrets and not equal(self.spec.fields[o], current.get(o), v)}
        if changes or self.update_secrets == 'always':
            changes.update(secrets)
        before = {o: current.get(o) for o in want}
        self.result['diff']['before'] = self._shown(before)
        self.result['diff']['after'] = self._shown(dict(before, **changes))
        if changes:
            self.result['changed'] = True
            if not self.module.check_mode:
                payload = {}
                for opt, value in changes.items():
                    f = self.spec.fields[opt]
                    bury(payload, f.path, to_api(f, value))
                resp = self.client.post(f'{self.spec.controller}/set', data={self.spec.root: payload})
                self._check(resp, 'set')
        return self._finish(reload)


_UUID = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.I)


def _plain(f: Field, value):
    """int/float fields as numbers, as a person would write them in YAML."""
    if f.kind in ('int', 'float') and isinstance(value, str) and value != '':
        try:
            number = float(value)
        except ValueError:
            return value
        return int(number) if f.kind == 'int' or number.is_integer() else number
    return value


def list_items(resource: ModelResource, omit_defaults: bool = True,
               include_sensitive: bool = False, include_system: bool = False) -> list:
    """Every item of a resource, as option dicts the module itself accepts.

    Relations are given by the related item's name and option fields by key,
    so an entry can be fed straight back to the module. With omit_defaults,
    values equal to a blank item's (OPNsense's defaults) are left out; key
    options are always kept. Sensitive and write-only values are never
    returned unless include_sensitive. Items OPNsense itself maintains, whose id
    is not a uuid (built-in aliases such as bogons or __lan_network), are left
    out unless include_system.
    """
    spec = resource.spec
    template = resource.read()  # blank item: OPNsense's defaults and all option lists
    rows = resource.search_rows(every_variant=True)
    items = []
    for row in rows:
        if not include_system and not spec.named_ids and not _UUID.match(str(row.get('uuid', ''))):
            continue
        try:
            current = resource.read(row['uuid'])
        except ItemNotFound:
            continue  # not a stored item (e.g. an automatic filter rule)
        entry = {}
        # identifying options first, then the rest in model order
        for opt, f in sorted(spec.fields.items(), key=lambda kv: kv[0] not in spec.key):
            if f.create_only or ((f.secret or f.sensitive) and not include_sensitive):
                continue
            value = current.get(opt)
            if opt not in spec.key and omit_defaults and equal(f, template.get(opt), value):
                continue
            entry[opt] = resource._display(opt, value) if f.relation else _plain(f, value)
        entry['uuid'] = row['uuid']
        items.append(entry)
    return items
