"""Current authenticated application user for a single-user desktop process.

This is an application coordination mechanism, not a security boundary against
malicious code executing in the same Python process.
"""
from contextvars import ContextVar

_actor = ContextVar('employee_management_actor', default=None)


def set_actor(actor):
    if actor is None:
        _actor.set(None)
    elif isinstance(actor, dict) and {'id', 'role', 'username'} <= actor.keys():
        _actor.set(dict(actor))
    else:
        raise ValueError('Invalid authenticated user context.')


def get_actor():
    return _actor.get()


def clear_actor():
    _actor.set(None)
