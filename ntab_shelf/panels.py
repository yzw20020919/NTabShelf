# SPDX-License-Identifier: GPL-3.0-or-later
"""Session-only visibility filters for third-party 3D View sidebar panels."""

from collections import defaultdict
import traceback

import bpy


CATEGORY = "NTab Shelf"
_PROTECTED = {"", "Item", "Tool", "View", "Animation", CATEGORY}
_MISSING = object()
_hooks = {}
_hidden = set()
_failed = set()


def _registered(cls):
    return "bl_rna" in vars(cls) and cls.is_registered


def _panels():
    # A panel can derive from another panel, or inherit a registered class's
    # RNA without having been registered itself.
    todo = [bpy.types.Panel]
    seen = set()
    while todo:
        cls = todo.pop()
        if cls in seen:
            continue
        seen.add(cls)
        # Pop in definition order so re-registering siblings keeps that order.
        todo.extend(reversed(cls.__subclasses__()))
        if (_registered(cls) and getattr(cls, "bl_space_type", "") == 'VIEW_3D'
                and getattr(cls, "bl_region_type", "") == 'UI'):
            yield cls


def scan():
    tabs = defaultdict(list)
    children = defaultdict(list)
    protected = set(_PROTECTED)
    for cls in _panels():
        parent = getattr(cls, "bl_parent_id", "")
        if parent:
            children[parent].append(cls)
            continue
        name = getattr(cls, "bl_category", "")
        if not name or not isinstance(name, str):
            continue
        if cls.__module__.split('.')[0] in {'bl_ui', 'bpy', 'bpy_types'}:
            protected.add(name)
        else:
            tabs[name].append(cls)
    for name in protected:
        tabs.pop(name, None)
    return dict(tabs), children


def _branch(root, children):
    result = []
    seen = set()

    def visit(cls):
        if cls in seen:
            return
        seen.add(cls)
        result.append(cls)
        for child in children.get(cls.bl_rna.identifier, ()):
            visit(child)

    visit(root)
    return result


def _set_original(cls, value):
    if value is _MISSING:
        if 'poll' in vars(cls):
            delattr(cls, 'poll')
    else:
        cls.poll = value


def _owner(cls):
    explicit = getattr(cls, 'bl_owner_id', None)
    if explicit is not None:
        return explicit
    parts = cls.__module__.split('.')
    return '.'.join(parts[:3]) if parts[0] == 'bl_ext' else parts[0]


def _register(cls):
    # A panel registered outside its own add-on can lose its workspace
    # owner. Supply it during registration without changing the source.
    if hasattr(cls, "bl_owner_id"):
        bpy.utils.register_class(cls)
        return
    cls.bl_owner_id = _owner(cls)
    try:
        bpy.utils.register_class(cls)
    finally:
        del cls.bl_owner_id


def _rebind(root, children, value):
    # Blender allocates its optional poll callback at registration time.
    # Rebind only branches where the original panel has no callback.
    branch = _branch(root, children)
    if any(hasattr(p, 'register') or hasattr(p, 'unregister') for p in branch):
        raise RuntimeError("面板有自定义注册逻辑，已保留原样")
    previous = vars(root).get('poll', _MISSING)
    removed = []
    added = []
    try:
        for cls in reversed(branch):
            bpy.utils.unregister_class(cls)
            removed.append(cls)
        _set_original(root, value)
        for cls in branch:
            _register(cls)
            added.append(cls)
    except Exception:
        # Roll back the changed branch only. Never replace an unrelated class.
        for cls in reversed(added):
            if _registered(cls):
                bpy.utils.unregister_class(cls)
        _set_original(root, previous)
        for cls in reversed(removed):
            if not _registered(cls):
                try:
                    _register(cls)
                except Exception:
                    traceback.print_exc()
        raise


def _install(cls, children):
    own = vars(cls).get("poll", _MISSING)
    original = getattr(cls, "poll", None)

    def filtered(panel, context):
        if panel in _hidden:
            return False
        return True if original is None else original(context)

    guard = classmethod(filtered)
    if original is None:
        _rebind(cls, children, guard)
    else:
        cls.poll = guard
    _hooks[cls] = (own, guard, original is None)


def _release(cls, children):
    own, guard, rebind = _hooks[cls]
    _hidden.discard(cls)
    if vars(cls).get("poll") is guard:
        if rebind and _registered(cls):
            _rebind(cls, children, own)
        else:
            _set_original(cls, own)
    _hooks.pop(cls, None)


def apply(tabs, children, hidden, *, retry=False, restore=False):
    """Reconcile class identities, preserving changes made by other add-ons."""
    if retry or restore:
        _failed.clear()
    live = {cls for roots in tabs.values() for cls in roots}
    _failed.intersection_update(live)
    _hidden.clear()
    for cls in tuple(_hooks):
        if restore or cls not in live or vars(cls).get("poll") is not _hooks[cls][1]:
            try:
                _release(cls, children)
            except Exception:
                # Even if restoration failed, the pass-through callback is visible.
                _failed.add(cls)
                traceback.print_exc()
    for name, roots in tabs.items():
        if name not in hidden or restore:
            continue
        for cls in roots:
            if cls not in _hooks and cls not in _failed:
                try:
                    _install(cls, children)
                except Exception:
                    _failed.add(cls)
                    print("[NTab Shelf] 无法接管", cls.__name__)
                    traceback.print_exc()
        # Keep an incompatible category fully available.
        if all(cls in _hooks and cls not in _failed for cls in roots):
            _hidden.update(roots)
    return {name for name, roots in tabs.items() if _failed.intersection(roots)}


def restore_all():
    tabs, children = scan()
    apply(tabs, children, set(), restore=True)
    _failed.clear()
