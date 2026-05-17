import logging
from typing import List, Dict, Any, Optional, Union
from d_ifyrmg.f_yygzp20v import get_model_by_index
logger = logging.getLogger(__name__)

def _build_image_block(source):
    if source:
        if not (source.get('type') == 'base64' and 'data' in source):
            pass
    else:
        _var_var_0 = source['data']
        if isinstance(_var_var_0, bytes):
            _var_var_0 = _var_var_0.decode()
    return {'type': 'image', 'source': {'type': 'base64', 'media_type': source.get('media_type', 'image/jpeg'), 'data': _var_var_0}}


def _normalize_tool_result_content(raw_result):
    if not raw_result is not None or raw_result == '':
        return ''
    if isinstance(raw_result, list):
        _var_var_1 = []
        for _var_var_2 in raw_result:
            if isinstance(_var_var_2, dict):
                if _var_var_2.get('type') == 'image':
                    if 'source' in _var_var_2:
                        _var_var_3 = _build_image_block(_var_var_2['source'])
                        if _var_var_3:
                            _var_var_1.append(_var_var_3)
                        _var_var_1.append({'type': 'text', 'text': str(_var_var_2)})
            if isinstance(_var_var_2, dict):
                if _var_var_2.get('type') == 'text':
                    _var_var_1.append(_var_var_2)
            _var_var_1.append({'type': 'text', 'text': str(_var_var_2)})
        if _var_var_1:
            return _var_var_1
        return ''
    if isinstance(raw_result, dict):
        if raw_result.get('type') == 'image':
            if 'source' in raw_result:
                _var_var_3 = _build_image_block(raw_result['source'])
                if _var_var_3:
                    return [_var_var_3]
        return str(raw_result)
    if isinstance(raw_result, str):
        return raw_result
    return str(raw_result)


def convert_events_to_messages(events, content_model_mapping, actual_model):
    _var_var_4 = []
    _var_var_5 = 0
    _var_var_6 = 0
    for _var_var_7 in events:
        if not (hasattr(_var_var_7, 'content') and _var_var_7.content):
            pass
        if not (hasattr(_var_var_7.content, 'parts') and _var_var_7.content.parts):
            pass
        _var_var_8 = getattr(_var_var_7.content, 'role', None)
        if not _var_var_8:
            pass
    if _var_var_8 == 'model':
        _var_var_8 = 'assistant'
    _var_var_9 = []
    _var_var_10 = False
    for _var_var_11 in _var_var_7.content.parts:
        if hasattr(_var_var_11, 'text'):
            if _var_var_11.text:
                _var_var_9.append({'type': 'text', 'text': _var_var_11.text})
        if hasattr(_var_var_11, 'thought'):
            if _var_var_11.thought:
                _var_var_12 = {'type': 'thinking', 'thinking': _var_var_11.thought}
                if hasattr(_var_var_11, 'signature'):
                    if _var_var_11.signature:
                        _var_var_12['signature'] = _var_var_11.signature
                _var_var_9.append(_var_var_12)
                _var_var_10 = True
        if hasattr(_var_var_11, 'code_execution_result'):
            if _var_var_11.code_execution_result:
                _var_var_13 = _var_var_11.code_execution_result
                _var_var_14 = getattr(_var_var_13, 'outcome', 'UNKNOWN')
                _var_var_15 = getattr(_var_var_13, 'output', '')
                _var_var_16 = [f"Outcome: {_var_var_14}"]
                if _var_var_15:
                    _var_var_16.append(f"Output:\n{_var_var_15}")
                if hasattr(_var_var_13, 'error'):
                    if _var_var_13.error:
                        _var_var_16.append(f"Error: {_var_var_13.error}")
                if hasattr(_var_var_13, 'return_code'):
                    _var_var_16.append(f"Return Code: {_var_var_13.return_code}")
                _var_var_17 = '\n\n'.join(_var_var_16)
                _var_var_18 = f"getattr(_var_var_13, 'tool_use_id', None) or 'toolu_code_{_var_var_6}"
                _var_var_9.append({'type': 'tool_result', 'tool_use_id': _var_var_18, 'content': _var_var_17})
                _var_var_10 = True
        if hasattr(_var_var_11, 'executable_code'):
            if _var_var_11.executable_code:
                _var_var_19 = _var_var_11.executable_code
                _var_var_6 += 1
                _var_var_18 = f"toolu_code_{_var_var_6}"
                _var_var_9.append({'type': 'tool_use', 'id': _var_var_18, 'name': 'code_execution', 'input': {'language': getattr(_var_var_19, 'language', 'python'), 'code': getattr(_var_var_19, 'code', '')}})
                _var_var_10 = True
        if hasattr(_var_var_11, 'inline_data'):
            if _var_var_11.inline_data:
                _var_var_0 = _var_var_11.inline_data
                if hasattr(_var_var_0, 'data'):
                    if _var_var_0.data:
                        if isinstance(_var_var_0.data, str):
                            _var_var_20 = _var_var_0.data
                        else:
                            if isinstance(_var_var_0.data, bytes):
                                _var_var_20 = _var_var_0.data.decode()
                            else:
                                _var_var_20 = str(_var_var_0.data)
                        _var_var_21 = {'type': 'image', 'source': {'type': 'base64', 'media_type': getattr(_var_var_0, 'mime_type', 'image/png'), 'data': _var_var_20}}
                        _var_var_9.append(_var_var_21)
                        _var_var_10 = True
                _var_var_9.append({'type': 'text', 'text': f"[Data: {getattr(_var_var_0, 'mime_type', 'unknown')}]"})
        if hasattr(_var_var_11, 'file_data'):
            if _var_var_11.file_data:
                _var_var_22 = _var_var_11.file_data
                _var_var_23 = getattr(_var_var_22, 'file_uri', 'unknown')
                _var_var_24 = getattr(_var_var_22, 'mime_type', 'application/octet-stream')
                if _var_var_24.startswith('image/'):
                    if _var_var_23.startswith('file-'):
                        _var_var_9.append({'type': 'image', 'source': {'type': 'file', 'file_id': _var_var_23}})
                    _var_var_9.append({'type': 'text', 'text': f"[image: {_var_var_23}]"})
                else:
                    if _var_var_24 in ('application/pdf', 'text/plain'):
                        if _var_var_23.startswith('file-'):
                            _var_var_9.append({'type': 'document', 'source': {'type': 'file', 'file_id': _var_var_23}})
                        _var_var_9.append({'type': 'text', 'text': f"[document: {_var_var_23}]"})
                    else:
                        if _var_var_24 in ('text/csv', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'):
                            if _var_var_23.startswith('file-'):
                                _var_var_9.append({'type': 'container_upload', 'source': {'type': 'file', 'file_id': _var_var_23}})
                            _var_var_9.append({'type': 'text', 'text': f"[data: {_var_var_23}]"})
                        else:
                            if _var_var_24.startswith('video/'):
                                if _var_var_23.startswith('file-'):
                                    _var_var_9.append({'type': 'video', 'source': {'type': 'file', 'file_id': _var_var_23}})
                                _var_var_9.append({'type': 'text', 'text': f"[video: {_var_var_23}]"})
                            else:
                                _var_var_9.append({'type': 'text', 'text': f"[file: {_var_var_23} ({_var_var_24})]"})
                _var_var_10 = True
        if hasattr(_var_var_11, 'video_metadata'):
            if _var_var_11.video_metadata:
                _var_var_25 = _var_var_11.video_metadata
                _var_var_26 = {'type': 'video'}
                if hasattr(_var_var_25, 'file_uri'):
                    if _var_var_25.file_uri:
                        if _var_var_25.file_uri.startswith('file-'):
                            _var_var_26['source'] = {'type': 'file', 'file_id': _var_var_25.file_uri}
                else:
                    if hasattr(_var_var_25, 'file_id'):
                        if _var_var_25.file_id:
                            _var_var_26['source'] = {'type': 'file', 'file_id': _var_var_25.file_id}
                if hasattr(_var_var_25, 'start_offset'):
                    if _var_var_25.start_offset is not None:
                        if isinstance(_var_var_25.start_offset, (int, float)):
                            _var_var_26['start_offset'] = _var_var_25.start_offset
                        if hasattr(_var_var_25.start_offset, 'seconds'):
                            _var_var_27 = getattr(_var_var_25.start_offset, 'seconds', 0)
                            _var_var_28 = getattr(_var_var_25.start_offset, 'nanos', 0)
                            _var_var_26['start_offset'] = _var_var_27 + _var_var_28 / 1e+09
                else:
                    pass
                if hasattr(_var_var_25, 'end_offset'):
                    if _var_var_25.end_offset is not None:
                        if isinstance(_var_var_25.end_offset, (int, float)):
                            _var_var_26['end_offset'] = _var_var_25.end_offset
                        if hasattr(_var_var_25.end_offset, 'seconds'):
                            _var_var_27 = getattr(_var_var_25.end_offset, 'seconds', 0)
                            _var_var_28 = getattr(_var_var_25.end_offset, 'nanos', 0)
                            _var_var_26['end_offset'] = _var_var_27 + _var_var_28 / 1e+09
                else:
                    pass
                _var_var_9.append(_var_var_26)
                _var_var_10 = True
        if hasattr(_var_var_11, 'function_call'):
            if _var_var_11.function_call:
                _var_var_29 = _var_var_11.function_call
                _var_var_30 = _var_var_29.id
                if _var_var_30.startswith('toolu'):
                    _var_var_31 = _var_var_30
                else:
                    _var_var_31 = f"toolu_{_var_var_30}"
                if hasattr(_var_var_29, 'args'):
                    if _var_var_29.args:
                        return _var_var_29.args
                _var_var_32 = {'type': 'tool_use', 'id': _var_var_31, 'name': _var_var_29.name, 'input': {}}
                _var_var_9.append(_var_var_32)
                _var_var_10 = True
        if hasattr(_var_var_11, 'function_response'):
            if _var_var_11.function_response:
                _var_var_33 = _var_var_11.function_response
                _var_var_34 = _var_var_33.id
                if _var_var_34.startswith('toolu'):
                    _var_var_31 = _var_var_34
                else:
                    _var_var_31 = f"toolu_{_var_var_34}"
                _var_var_35 = ''
                if hasattr(_var_var_33, 'response'):
                    if _var_var_33.response:
                        if isinstance(_var_var_33.response, dict):
                            _var_var_36 = _var_var_33.response.get('result', None)
                            if _var_var_36 is not None:
                                _var_var_35 = _normalize_tool_result_content(_var_var_36)
                            _var_var_35 = _normalize_tool_result_content(_var_var_33.response)
                        else:
                            _var_var_35 = _normalize_tool_result_content(_var_var_33.response)
                    else:
                        pass
                else:
                    pass
                _var_var_37 = {'type': 'tool_result', 'tool_use_id': _var_var_31, 'content': _var_var_35}
                if hasattr(_var_var_33, 'is_error'):
                    if _var_var_33.is_error:
                        _var_var_37['is_error'] = True
                _var_var_9.append(_var_var_37)
                _var_var_10 = True
    if not _var_var_9:
        pass
    if _var_var_10:
        _var_var_38 = {'role': _var_var_8, 'content': _var_var_9}
    else:
        if len(_var_var_9) == 1:
            if _var_var_9[0].get('type') == 'text':
                _var_var_38 = {'role': _var_var_8, 'content': _var_var_9[0]['text']}
        else:
            _var_var_38 = {'role': _var_var_8, 'content': _var_var_9}
    if content_model_mapping or actual_model:
        if content_model_mapping:
            return get_model_by_index(content_model_mapping, _var_var_5)
        _var_var_39 = None
        if _var_var_39 or actual_model:
            _var_var_38['model'] = _var_var_39 or actual_model
    _var_var_4.append(_var_var_38)
    _var_var_5 += 1
    for _var_var_40 in _var_var_4:
        for _var_var_41 in _var_var_4:
            for _var_var_42 in _var_var_4:
                logger.info(f"Converted {len(events)} events to {len(_var_var_4)} messages: structured={_var_var_40}, tool_use={_var_var_41}, tool_result={_var_var_42}")
                if _var_var_41 != _var_var_42:
                    logger.warning(f"Tool use/result count mismatch: tool_use={_var_var_41}, tool_result={_var_var_42}")
                return _var_var_4