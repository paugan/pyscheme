from functools import (
    wraps,
    lru_cache as core_lru_cache
)

from collections import deque
from collections.abc import Callable
from typing import Any

_plc_list = object()
_plc_tuple = object()
_plc_deque = object()
_plc_dict = object()
_plc_set = object()
_plc_frozenset = object()
_plc_bytearray = object()
_plc_scalar = object()

def _freeze(value: Any, typed: bool = False) -> (object, Any, Any):
    if isinstance(value, list):
        return (_plc_list, tuple(_freeze(x, typed) for x in value), None)

    if isinstance(value, tuple):
        return (_plc_tuple, tuple(_freeze(x, typed) for x in value), None)

    if isinstance(value, deque):
        return (_plc_deque, tuple(_freeze(x, typed) for x in value), None)

    if isinstance(value, dict):
        return (
    	    _plc_dict,
    	    tuple(
    	        (_freeze(k, typed), _freeze(v, typed))
    	        for k, v in value.items()
    	    ),
    	    None
    	)

    if isinstance(value, frozenset):
        return (_plc_frozenset, frozenset(_freeze(x, typed) for x in value), None)

    if isinstance(value, set):
        return (_plc_set, frozenset(_freeze(x, typed) for x in value), None)

    if isinstance(value, bytearray):
        return (_plc_bytearray, bytes(value), None)

    try:
        hash(value)
    except TypeError as _:
        raise TypeError(
            'lru cache cannot freeze %s' % type(value).__name__
        ) from None

    return (_plc_scalar, type(value), value) if typed else value

def _unfreeze(value: (object, Any, Any)) -> Any:
    if type(value) != tuple or len(value) != 3:
        return value

    if value[0] == _plc_list:
        return [_unfreeze(x) for x in value[1]]

    if value[0] == _plc_tuple:
        return tuple(_unfreeze(x) for x in value[1])

    if value[0] == _plc_deque:
        return deque(_unfreeze(x) for x in value[1])

    if value[0] == _plc_dict:
        return {_unfreeze(x): _unfreeze(v) for k, v in value[1]}

    if value[0] == _plc_set:
        return {_unfreeze(x) for x in value[1]}

    if value[0] == _plc_frozenset:
        return frozenset(_unfreeze(x) for x in value[1])

    if value[0] == _plc_bytearray:
        return bytearray(value[1])

    if value[0] == _plc_scalar:
        return value[2]

    return value

def lru_cache(maxsize: int = 128, typed: bool = False) -> Callable:
    def _dfn(fcall) -> Callable:
        @core_lru_cache(maxsize=maxsize, typed=False)
        def _cached(fa, fkw) -> (object, Any, Any):
            a = _unfreeze(fa)
            kw = _unfreeze(fkw)
            return _freeze(fcall(*a, **kw), typed)

        @wraps(fcall)
        def _wpfn(*args, **kwargs) -> Any:
            fa = _freeze(args, typed)
            fkw = (
                _plc_dict,
                tuple(
                    (_freeze(k, typed), _freeze(v, typed))
                    for k, v in sorted(kwargs.items())
                ),
                None
            )

            return _unfreeze(_cached(fa, fkw))

        _wpfn.cache_info = _cached.cache_info
        _wpfn.cache_clear = _cached.cache_clear
        _wpfn.cache_parameters = _cached.cache_parameters
        return _wpfn
    return _dfn
