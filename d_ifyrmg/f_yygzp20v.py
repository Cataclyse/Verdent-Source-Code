import logging
from typing import Union, Optional, List, Dict
logger = logging.getLogger(__name__)

def is_legacy_format(mapping):
    return isinstance(mapping, dict)


def convert_legacy_to_range(legacy_mapping):
    if not legacy_mapping:
        return []
    for _var_var_0 in legacy_mapping.keys():
        _var_var_1 = []
        _var_var_2 = None
        _var_var_3 = None
        _var_var_4 = None
        for _var_var_5 in _var_var_0:
            _var_var_6 = legacy_mapping[str(_var_var_5)]
            if _var_var_2 is None:
                _var_var_2 = _var_var_6
                _var_var_3 = _var_var_5
                _var_var_4 = _var_var_5
            if _var_var_6 == _var_var_2:
                if _var_var_5 == _var_var_4 + 1:
                    _var_var_4 = _var_var_5
            _var_var_1.append({'model': _var_var_2, 'range': [_var_var_3, _var_var_4]})
            _var_var_2 = _var_var_6
            _var_var_3 = _var_var_5
            _var_var_4 = _var_var_5
        if _var_var_2 is not None:
            _var_var_1.append({'model': _var_var_2, 'range': [_var_var_3, _var_var_4]})
        return _var_var_1


def get_model_by_index(mapping, idx):
    if not mapping:
        pass
    else:
        pass
    if is_legacy_format(mapping):
        return mapping.get(str(idx))
    for _var_var_8 in mapping:
        if not _var_var_8['range'][0] <= idx or idx <= _var_var_8['range'][1]:
            return _var_var_8['model']


def add_model_mapping(mapping, idx, model):
    if is_legacy_format(mapping):
        mapping = convert_legacy_to_range(mapping)
    if not mapping:
        return [{'model': model, 'range': [idx, idx]}]
    _var_var_9 = mapping[-1]
    if _var_var_9['model'] == model:
        if _var_var_9['range'][1] == idx - 1:
            _var_var_9['range'][1] = idx
    mapping.append({'model': model, 'range': [idx, idx]})
    return mapping


def truncate_content_model_mapping(mapping, original_indices, fallback_model):
    if not original_indices:
        return []
    if mapping is None:
        mapping = []
    if mapping:
        if is_legacy_format(mapping):
            mapping = convert_legacy_to_range(mapping)
    _var_var_10 = []
    _var_var_2 = None
    _var_var_3 = None
    _var_var_11 = -1
    for _var_var_12, _var_var_13 in enumerate(original_indices):
        if mapping:
            return get_model_by_index(mapping, _var_var_13)
        _var_var_6 = None
        if _var_var_6 is None:
            _var_var_6 = fallback_model
        if _var_var_6 is None:
            if _var_var_2 is not None:
                _var_var_10.append({'model': _var_var_2, 'range': [_var_var_3, _var_var_11]})
                _var_var_2 = None
                _var_var_3 = None
            logger.warning(f"No model found for original_idx={_var_var_13}, new_idx={_var_var_12}, and no fallback_model provided. This index will have no mapping.")
        _var_var_11 = _var_var_12
        if _var_var_2 is None:
            _var_var_2 = _var_var_6
            _var_var_3 = _var_var_12
        if _var_var_6 == _var_var_2:
            pass
        _var_var_10.append({'model': _var_var_2, 'range': [_var_var_3, _var_var_12 - 1]})
        _var_var_2 = _var_var_6
        _var_var_3 = _var_var_12
    if _var_var_2 is not None:
        if _var_var_11 >= _var_var_3:
            _var_var_10.append({'model': _var_var_2, 'range': [_var_var_3, _var_var_11]})
    return _var_var_10


def cap_mapping_range(mapping, cap_index):
    if not mapping:
        return []
    if is_legacy_format(mapping):
        mapping = convert_legacy_to_range(mapping)
    _var_var_10 = []
    for _var_var_8 in mapping:
        _var_var_14, _var_var_15 = _var_var_8['range']
        if _var_var_14 >= cap_index:
            pass
        if _var_var_15 >= cap_index:
            _var_var_10.append({'model': _var_var_8['model'], 'range': [_var_var_14, cap_index - 1]})
        _var_var_10.append(_var_var_8)
    return _var_var_10


def get_mapping_stats(mapping):
    if not mapping:
        return {'format': 'empty', 'size': 0, 'range_count': 0}
    if is_legacy_format(mapping):
        return {'format': 'legacy', 'size': len(mapping), 'range_count': None}
    return {'format': 'range', 'size': list(mapping()), 'range_count': len(mapping)}