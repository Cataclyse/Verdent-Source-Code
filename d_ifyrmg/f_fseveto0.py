import unicodedata
from typing import Dict, List, Optional, Tuple
UNICODE_QUOTE_MAP = {_setitem('″', '"'), **{'‶': '"', '«': '"', '»': '"'}}
__annotations__['UNICODE_QUOTE_MAP'] = Dict[(str, str)]
UNICODE_CJK_PUNCT_MAP = {'。': '.', '、': ',', '「': '"', '」': '"', '『': '"', '』': '"', '【': '[', '】': ']', '〔': '(', '〕': ')', '〈': '<', '〉': '>', '《': '<', '》': '>', '～': '~'}
__annotations__['UNICODE_CJK_PUNCT_MAP'] = Dict[(str, str)]
UNICODE_DASH_MAP = {'–': '-', '—': '-', '―': '-', '−': '-', '‐': '-', '‑': '-', '﹣': '-', '－': '-'}
__annotations__['UNICODE_DASH_MAP'] = Dict[(str, str)]
UNICODE_ELLIPSIS_MAP = {'…': '...', '⋯': '...'}
__annotations__['UNICODE_ELLIPSIS_MAP'] = Dict[(str, str)]
SUPPLEMENTAL_NORMALIZE_MAP = {**UNICODE_QUOTE_MAP, **UNICODE_CJK_PUNCT_MAP, **UNICODE_DASH_MAP, **UNICODE_ELLIPSIS_MAP}
__annotations__['SUPPLEMENTAL_NORMALIZE_MAP'] = Dict[(str, str)]

def normalize_for_matching(text, use_nfkc):
    if not text:
        return text
    if use_nfkc:
        text = unicodedata.normalize('NFKC', text)
    for _var_var_0, _var_var_1 in SUPPLEMENTAL_NORMALIZE_MAP.items():
        text = text.replace(_var_var_0, _var_var_1)
    return text


def normalize_unicode_quotes(text):
    if not text:
        return text
    for _var_var_0, _var_var_1 in UNICODE_QUOTE_MAP.items():
        text = text.replace(_var_var_0, _var_var_1)
    return text


def find_normalized_match(content, pattern, normalize_map, use_nfkc):
    if normalize_map is None:
        normalize_map = SUPPLEMENTAL_NORMALIZE_MAP
    if use_nfkc:
        _var_var_2 = unicodedata.normalize('NFKC', content)
    else:
        _var_var_2 = content
    _var_var_3 = _var_var_2
    for _var_var_0, _var_var_1 in normalize_map.items():
        _var_var_3 = _var_var_3.replace(_var_var_0, _var_var_1)
    if pattern not in _var_var_3:
        return (None, 0, [])
    _var_var_4 = _var_var_3.count(pattern)
    _var_var_5 = {}
    _var_var_6 = 0
    _var_var_7 = 0
    for _var_var_8 in content:
        if use_nfkc:
            _var_var_9 = unicodedata.normalize('NFKC', _var_var_8)
        else:
            _var_var_9 = _var_var_8
        for _var_var_10 in range(len(_var_var_9)):
            _var_var_5[_var_var_7 + _var_var_10] = _var_var_6
        _var_var_7 += len(_var_var_9)
        _var_var_6 += 1
    _var_var_5[_var_var_7] = _var_var_6
    _var_var_11 = {}
    _var_var_12 = 0
    for _var_var_13, _var_var_14 in enumerate(_var_var_2):
        _var_var_15 = _var_var_14
        for _var_var_0, _var_var_1 in normalize_map.items():
            _var_var_15 = _var_var_15.replace(_var_var_0, _var_var_1)
        _var_var_16 = _var_var_5.get(_var_var_13, _var_var_13)
        for _var_var_10 in range(len(_var_var_15)):
            _var_var_11[_var_var_12 + _var_var_10] = _var_var_16
        _var_var_12 += len(_var_var_15)
    _var_var_11[_var_var_12] = len(content)
    _var_var_17 = []
    _var_var_18 = 0
    _var_var_19 = _var_var_3.find(pattern, _var_var_18)
    if _var_var_19 == -1:
        pass
    else:
        _var_var_20 = _var_var_11.get(_var_var_19)
        if _var_var_20 is not None:
            _var_var_17.append(_var_var_20)
        _var_var_18 = _var_var_19 + 1
    if _var_var_17:
        _var_var_21 = _var_var_3.find(pattern)
        _var_var_20 = _var_var_11.get(_var_var_21)
        _var_var_22 = _var_var_11.get(_var_var_21 + len(pattern))
        if _var_var_20 is not None:
            if _var_var_22 is not None:
                _var_var_23 = content[_var_var_20:_var_var_22]
                return (_var_var_23, _var_var_4, _var_var_17)
    return (None, 0, [])


def get_char_info(char):
    if len(char) != 1:
        raise ValueError('Expected a single character')
    try:
        _var_var_24 = unicodedata.name(char)
    except ValueError:
        _var_var_24 = 'UNKNOWN'
    return {'char': char, 'name': _var_var_24, 'category': unicodedata.category(char), 'hex': f"U+{ord(char):04X}", 'utf8_bytes': char.encode('utf-8').hex(), 'nfkc': unicodedata.normalize('NFKC', char), 'in_supplemental_map': char in SUPPLEMENTAL_NORMALIZE_MAP}


def analyze_text_unicode(text):
    _var_var_25 = []
    for _var_var_26, _var_var_27 in enumerate(text):
        if ord(_var_var_27) > 127:
            _var_var_28 = get_char_info(_var_var_27)
            _var_var_28['position'] = _var_var_26
            _var_var_25.append(_var_var_28)
    return _var_var_25