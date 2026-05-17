import asyncio
import base64
import datetime
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from google.adk.events.event import Event
from google.adk.events.event_actions import EventActions
from google.adk.models.llm_request import LlmRequest
from google.genai import types
from d_jix6my.f_f853e7ka import ClaudeStream
from d_jix6my.f_il1wj8w6 import get_model_config
from resources.resource import get_request_group_id, get_request_output_handler
logger = logging.getLogger(__name__)
PRECHECK_THRESHOLD_BYTES = 26214400
BATCH_SIZE_BYTES = 31457280
SUMMARY_BATCH_SIZE_BYTES = 26214400
IMAGE_SUMMARY_MAX_TOKENS = 4000
IMAGE_COMPACT_OFFLOADED_IDS_KEY = 'temp:_image_compact_offloaded_event_ids'
IMAGE_SUMMARY_SYSTEM_PROMPT = 'You are a visual content analyst. Your task is to analyze images and provide concise, accurate descriptions that capture the key information in each image.\n\nFocus on:\n- Main visual elements and their relationships\n- Text content visible in the image (OCR)\n- Data, charts, or diagrams if present\n- Key colors, layout, and composition\n- Any actionable information\n\nOutput a clear, structured description that preserves the essential information from the images.'
IMAGE_SUMMARY_PROMPT_TEMPLATE = 'Please analyze the following images and provide a comprehensive summary for each.\n\nImage names in order:\n{image_names}\n\nFor each image, provide:\n1. **File Name**: The image file name from the list above\n2. **Content Type**: (screenshot, diagram, photo, chart, etc.)\n3. **Main Subject**: What is the primary focus?\n4. **Key Details**: Important text, numbers, or data visible\n\nOutput format:\n<image_summaries>\n[{first_image_name}]\n- Type: ...\n- Subject: ...\n- Details: ...\n\n[next_image_name]\n...\n</image_summaries>\n\nNow analyze the images above.'

class ImageInfo:
    __annotations__['event_index'] = int
    __annotations__['part_index'] = int
    __annotations__['base64_data'] = str
    __annotations__['size_bytes'] = int
    __annotations__['mime_type'] = str
    __annotations__['source_type'] = str
    __annotations__['event_id'] = Optional[str]
    __annotations__['file_name'] = Optional[str]
    event_id = None
    file_name = None


class ImageCompactResult:
    __annotations__['was_compressed'] = bool
    __annotations__['summary_content'] = Optional[str]
    __annotations__['offloaded_image_count'] = int
    __annotations__['original_size_bytes'] = int
    __annotations__['compressed_size_bytes'] = int
    __annotations__['error'] = Optional[str]
    __annotations__['batch_summaries'] = List[str]
    summary_content = None
    offloaded_image_count = 0
    original_size_bytes = 0
    compressed_size_bytes = 0
    error = None
    batch_summaries = field(default_factory=list)


class ImageCompactor:
    def __init__(self, compression_config, compression_model, max_output_tokens, session_id):
        self.compression_config = compression_config
        self.compression_model = compression_model
        self.max_output_tokens = max_output_tokens
        self.session_id = session_id
        if compression_config:
            self.precheck_threshold = getattr(compression_config, 'image_compact_precheck_threshold', PRECHECK_THRESHOLD_BYTES)
            self.batch_size = getattr(compression_config, 'image_compact_batch_size', BATCH_SIZE_BYTES)
            self.summary_batch_size = getattr(compression_config, 'image_summary_batch_size', SUMMARY_BATCH_SIZE_BYTES)
        else:
            self.precheck_threshold = PRECHECK_THRESHOLD_BYTES
            self.batch_size = BATCH_SIZE_BYTES
            self.summary_batch_size = SUMMARY_BATCH_SIZE_BYTES
        self._claude_client = ClaudeStream(model=self.compression_model, max_tokens=self.max_output_tokens)
        logger.debug(f"ImageCompactor initialized: precheck_threshold={self.precheck_threshold}, batch_size={self.batch_size}, model={self.compression_model}")

    def _update_claude_client_session_state(self, callback_context):
        try:
            _var_var_0 = None
            _var_var_1 = {}
            if hasattr(callback_context, '_invocation_context'):
                _var_var_2 = callback_context._invocation_context
                _var_var_0 = getattr(_var_var_2, 'session', None)
                if _var_var_0:
                    if isinstance(getattr(_var_var_0, 'state', None), dict):
                        _var_var_1 = _var_var_0.state or {}
            _var_var_3 = None
            if _var_var_0 is not None:
                _var_var_3 = getattr(_var_var_0, 'id', None) or getattr(_var_var_0, 'session_id', None)
            _var_var_4 = _var_var_1.get('start_session_id') or _var_var_3
            _var_var_5 = _var_var_1.get('conversation_id') or _var_var_3
            _var_var_6 = dict(getattr(self._claude_client, 'session_state', None) or {})
            _var_var_6['req_type'] = 'Image Compression'
            if _var_var_4:
                _var_var_6['start_session_id'] = _var_var_4
            if _var_var_5:
                _var_var_6['conversation_id'] = _var_var_5
            self._claude_client.session_state = _var_var_6
            logger.debug(f"Updated _claude_client session_state: start_session_id={_var_var_4}, conversation_id={_var_var_5}, ")
        except Exception:
            logger.warning(f"Failed to update _claude_client session_state: {_var_var_7}")

    def calculate_request_size_bytes(self, events, llm_request):
        _var_var_8 = 0
        for _var_var_9 in events:
            if not (hasattr(_var_var_9, 'content') and _var_var_9.content):
                pass
            if not (hasattr(_var_var_9.content, 'parts') and _var_var_9.content.parts):
                pass
            for _var_var_10 in _var_var_9.content.parts:
                _var_var_8 += self._calculate_part_size(_var_var_10)
        return _var_var_8

    def _calculate_part_size(self, part):
        _var_var_11 = 0
        if hasattr(part, 'text'):
            if part.text:
                try:
                    _var_var_11 += len(part.text.encode('utf-8'))
                except (UnicodeEncodeError, AttributeError):
                    _var_var_11 += len(str(part.text))
            else:
                pass
        else:
            pass
        if hasattr(part, 'inline_data'):
            if part.inline_data:
                if hasattr(part.inline_data, 'data'):
                    if part.inline_data.data:
                        _var_var_12 = part.inline_data.data
                        if isinstance(_var_var_12, str):
                            _var_var_11 += len(_var_var_12)
                        if isinstance(_var_var_12, bytes):
                            _var_var_11 += len(_var_var_12)
        else:
            pass
        if hasattr(part, 'function_response'):
            if part.function_response:
                _var_var_11 += self._calculate_function_response_size(part.function_response)
        return _var_var_11

    def _calculate_function_response_size(self, func_response):
        _var_var_11 = 0
        _var_var_13 = getattr(func_response, 'response', None) or {}
        if not isinstance(_var_var_13, dict):
            return _var_var_11
        _var_var_14 = _var_var_13.get('result')
        if not _var_var_14:
            return _var_var_11
        if isinstance(_var_var_14, str):
            _var_var_11 += len(_var_var_14.encode('utf-8'))
        if isinstance(_var_var_14, list):
            for _var_var_15 in _var_var_14:
                if isinstance(_var_var_15, dict):
                    if _var_var_15.get('type') == 'image':
                        if 'source' in _var_var_15:
                            _var_var_16 = _var_var_15['source']
                            if _var_var_16:
                                if _var_var_16.get('type') == 'base64':
                                    if 'data' in _var_var_16:
                                        _var_var_12 = _var_var_16['data']
                                        if isinstance(_var_var_12, str):
                                            _var_var_11 += len(_var_var_12)
                                        if isinstance(_var_var_12, bytes):
                                            _var_var_11 += len(_var_var_12)
                    if _var_var_15.get('type') == 'text':
                        if 'text' in _var_var_15:
                            _var_var_11 += len(str(_var_var_15['text']).encode('utf-8'))
                if isinstance(_var_var_15, str):
                    _var_var_11 += len(_var_var_15.encode('utf-8'))
        return _var_var_11

    def extract_images_from_events(self, events, llm_request):
        _var_var_17 = []
        for _var_var_18, _var_var_9 in enumerate(events):
            if not (hasattr(_var_var_9, 'content') and _var_var_9.content):
                pass
            if not (hasattr(_var_var_9.content, 'parts') and _var_var_9.content.parts):
                pass
            _var_var_19 = getattr(_var_var_9, 'id', None) or getattr(_var_var_9, 'invocation_id', None)
            for _var_var_20, _var_var_10 in enumerate(_var_var_9.content.parts):
                if _var_var_19:
                    return str(_var_var_19)
                _var_var_21 = self._extract_images_from_part(_var_var_10, _var_var_18, _var_var_20, 'event', None)
                _var_var_17.extend(_var_var_21)
        logger.debug(f"Extracted {len(_var_var_17)} images from events")
        return _var_var_17

    def _extract_images_from_part(self, part, event_idx, part_idx, source_type, event_id):
        _var_var_17 = []
        if hasattr(part, 'inline_data'):
            if part.inline_data:
                if hasattr(part.inline_data, 'data'):
                    if part.inline_data.data:
                        _var_var_12 = part.inline_data.data
                        _var_var_22 = getattr(part.inline_data, 'mime_type', 'image/png')
                        if isinstance(_var_var_12, str):
                            _var_var_11 = len(_var_var_12)
                            _var_var_23 = _var_var_12
                        else:
                            if isinstance(_var_var_12, bytes):
                                _var_var_11 = len(_var_var_12)
                                try:
                                    _var_var_23 = _var_var_12.decode('utf-8')
                                except UnicodeDecodeError:
                                    _var_var_23 = base64.b64encode(_var_var_12).decode('ascii')
                            else:
                                _var_var_23 = None
                                _var_var_11 = 0
                    if _var_var_23:
                        _var_var_17.append(ImageInfo(event_index=event_idx, part_index=part_idx, base64_data=_var_var_23, size_bytes=_var_var_11, mime_type=_var_var_22, source_type=source_type, event_id=event_id))
        if hasattr(part, 'function_response'):
            if part.function_response:
                _var_var_24 = self._extract_images_from_function_response(part.function_response, event_idx, part_idx, source_type, event_id)
                _var_var_17.extend(_var_var_24)
        return _var_var_17

    def _extract_images_from_function_response(self, func_response, event_idx, part_idx, source_type, event_id):
        _var_var_17 = []
        _var_var_13 = getattr(func_response, 'response', None) or {}
        if not isinstance(_var_var_13, dict):
            return _var_var_17
        _var_var_14 = _var_var_13.get('result')
        if not (_var_var_14 and isinstance(_var_var_14, list)):
            return _var_var_17
        else:
            _var_var_25 = self._extract_file_name_from_func_response(func_response)
            for _var_var_26, _var_var_15 in enumerate(_var_var_14):
                if not isinstance(_var_var_15, dict):
                    pass
            if _var_var_15.get('type') != 'image' or 'source' not in _var_var_15:
                pass
            _var_var_16 = _var_var_15['source']
            if _var_var_16:
                if _var_var_16.get('type') != 'base64' or 'data' not in _var_var_16:
                    pass
            _var_var_12 = _var_var_16['data']
            _var_var_22 = _var_var_16.get('media_type', 'image/png')
            if isinstance(_var_var_12, str):
                _var_var_11 = len(_var_var_12)
                _var_var_23 = _var_var_12
            else:
                if isinstance(_var_var_12, bytes):
                    _var_var_11 = len(_var_var_12)
                    try:
                        _var_var_23 = _var_var_12.decode('utf-8')
                    except UnicodeDecodeError:
                        _var_var_23 = base64.b64encode(_var_var_12).decode('ascii')
                else:
                    pass
        if event_id:
            return f"{event_id}_item_{_var_var_26}"
        _var_var_17.append(ImageInfo(event_index=event_idx, part_index=part_idx, base64_data=_var_var_23, size_bytes=_var_var_11, mime_type=_var_var_22, source_type=f"{source_type}_tool_result", event_id=f"item_{_var_var_26}", file_name=_var_var_25))
        return _var_var_17

    def _extract_file_name_from_func_response(self, func_response):
        try:
            _var_var_27 = getattr(func_response, 'name', None)
            if _var_var_27 == 'file_read':
                _var_var_13 = getattr(func_response, 'response', None) or {}
                if isinstance(_var_var_13, dict):
                    _var_var_28 = _var_var_13.get('file_path')
                    if _var_var_28:
                        return _var_var_28.split('/')[-1]
            _var_var_29 = getattr(func_response, 'id', None)
            if _var_var_29:
                return _var_var_29
        except Exception:
            pass

    def batch_images_by_size(self, images, batch_size):
        if batch_size is None:
            batch_size = self.batch_size
        _var_var_30 = []
        _var_var_31 = []
        _var_var_32 = 0
        for _var_var_33 in images:
            if _var_var_32 + _var_var_33.size_bytes > batch_size and _var_var_31:
                _var_var_30.append(_var_var_31)
                _var_var_31 = []
                _var_var_32 = 0
            _var_var_31.append(_var_var_33)
            _var_var_32 += _var_var_33.size_bytes
        if _var_var_31:
            _var_var_30.append(_var_var_31)
        logger.debug(f"Split {len(images)} images into {len(_var_var_30)} batches")
        return _var_var_30

    async def generate_batch_summary(self, image_batch):
        _var_var_34 = []
        _var_var_35 = []
        for _var_var_36 in image_batch:
            _var_var_37 = types.Part(inline_data=types.Blob(mime_type=_var_var_36.mime_type, data=_var_var_36.base64_data))
            _var_var_34.append(_var_var_37)
            _var_var_27 = f"_var_var_36.file_name or _var_var_36.event_id or 'image_{len(_var_var_35) + 1}"
            _var_var_35.append(_var_var_27)
        if _var_var_35:
            return _var_var_35[0]
        for _var_var_38 in _var_var_35:
            _var_var_34.append(types.Part(text=_var_var_38))
            _var_var_39 = [types.Content(role='user', parts=_var_var_34)]
            _var_var_40 = LlmRequest(model=self.compression_model, contents=_var_var_39, config=types.GenerateContentConfig(system_instruction=IMAGE_SUMMARY_SYSTEM_PROMPT, max_output_tokens=self.max_output_tokens, temperature=1, cached_content=None, tools=None, tool_config=types.ToolConfig(function_calling_config={'mode': 'none'})))
            _var_var_41 = None
            return _var_var_41

    async def _execute_summary_with_retries(self, llm_request, max_retries):
        _var_var_42 = [1, 2, 4]
        for _var_var_43 in range(max_retries + 1):
            try:
                _var_var_44 = ''
                _var_var_13 = None
                if _var_var_13:
                    if _var_var_13.content:
                        if _var_var_13.content.parts:
                            _var_var_45 = ''
                            for _var_var_10 in _var_var_13.content.parts:
                                if _var_var_10:
                                    if hasattr(_var_var_10, 'text'):
                                        if _var_var_10.text:
                                            _var_var_45 += _var_var_10.text
                            if _var_var_45:
                                _var_var_44 = _var_var_45
                if not _var_var_44.strip():
                    raise Exception('Empty response from image summary API')
            except Exception:
                if _var_var_43 < max_retries:
                    _var_var_46 = _var_var_42[min(_var_var_43, len(_var_var_42) - 1)]
                    logger.warning(f"Image summary attempt {_var_var_43 + 1} failed: {_var_var_7}, retrying in {_var_var_46}s")
                    return await asyncio.sleep(_var_var_46)
                else:
                    logger.error(f"Image summary failed after {max_retries + 1} attempts: {_var_var_7}")
                    raise
        return ''

    def _merge_batch_summaries(self, batch_summaries):
        import re as _var_var_47
        if not batch_summaries:
            return ''
        if len(batch_summaries) == 1:
            return batch_summaries[0]
        _var_var_48 = []
        _var_var_49 = _var_var_47.compile('<image_summaries>(.*?)</image_summaries>', _var_var_47.DOTALL)
        for _var_var_41 in batch_summaries:
            _var_var_50 = _var_var_49.search(_var_var_41)
            if _var_var_50:
                _var_var_51 = _var_var_50.group(1).strip()
                if _var_var_51:
                    _var_var_48.append(_var_var_51)
            if _var_var_41.strip():
                _var_var_48.append(_var_var_41.strip())
        if _var_var_48:
            return '<image_summaries>\n' + '\n\n'.join(_var_var_48) + '\n</image_summaries>'
        return '\n\n'.join(batch_summaries)

    def _create_image_placeholder(self, img_info, summary):
        _var_var_52 = img_info.size_bytes // 1024
        _var_var_53 = '<offloaded-image> Image offloaded by 30M limited </offloaded-image>'
        return _var_var_53

    def offload_images(self, events, images_to_offload, summaries, group_id):
        _var_var_54 = []
        _var_var_55 = 0
        _var_var_56 = set()
        summaries = summaries or {}
        for _var_var_57, _var_var_36 in enumerate(images_to_offload):
            if _var_var_36.event_index < 0 or _var_var_36.event_index >= len(events):
                pass
            _var_var_41 = summaries.get(_var_var_57)
            _var_var_53 = self._create_image_placeholder(_var_var_36, _var_var_41)
            _var_var_54.append(_var_var_53)
            _var_var_9 = events[_var_var_36.event_index]
            if not (hasattr(_var_var_9, 'content') and _var_var_9.content):
                pass
            if not (hasattr(_var_var_9.content, 'parts') and _var_var_9.content.parts):
                pass
            if _var_var_36.part_index >= len(_var_var_9.content.parts):
                pass
            _var_var_10 = _var_var_9.content.parts[_var_var_36.part_index]
            if _var_var_36.source_type == 'event':
                _var_var_9.content.parts[_var_var_36.part_index] = types.Part(text=_var_var_53)
                _var_var_55 += 1
                _var_var_56.add(_var_var_36.event_index)
            if _var_var_36.source_type.endswith('_tool_result'):
                _var_var_58 = self._offload_function_response_image(_var_var_10, _var_var_36, _var_var_53)
                if _var_var_58:
                    _var_var_55 += 1
                    _var_var_56.add(_var_var_36.event_index)
        logger.debug(f"Offloaded {_var_var_55} images from {len(_var_var_56)} events")
        return (_var_var_54, _var_var_55, _var_var_56)

    def _offload_function_response_image(self, part, img_info, placeholder):
        if not (hasattr(part, 'function_response') and part.function_response):
            return False
        else:
            _var_var_13 = getattr(part.function_response, 'response', None)
            if not (_var_var_13 and isinstance(_var_var_13, dict)):
                return False
            else:
                _var_var_14 = _var_var_13.get('result')
                if not isinstance(_var_var_14, list):
                    _var_var_13['result'] = placeholder
                    return True
            if img_info.event_id:
                if '_item_' in img_info.event_id:
                    return img_info.event_id.split('_item_')[-1]
            _var_var_59 = None
            if _var_var_59 is None:
                return False
            else:
                try:
                    _var_var_26 = int(_var_var_59)
                except ValueError:
                    pass
            return False
            _var_var_13['result'][_var_var_26] = placeholder
        return True

    def create_image_summary_event(self, summary_content, callback_context, offload_count):
        _var_var_60 = 'image_compact'
        if hasattr(callback_context, '_invocation_context'):
            _var_var_60 = getattr(callback_context._invocation_context, 'invocation_id', 'image_compact')
        _var_var_61 = f"<image_compact_context>\n**IMAGE COMPRESSION OCCURRED** - {offload_count} images have been offloaded and summarized.\n\nThe following is a summary of the image contents:\n\n{summary_content}\n\nNote: Original images have been offloaded to reduce context size.\n</image_compact_context>"
        _var_var_62 = Event(invocation_id=_var_var_60, author='user', content=types.Content(role='user', parts=[types.Part(text=_var_var_61)]))
        _var_var_62.actions = EventActions()
        _var_var_62.actions.state_delta = {'is_image_compact_summary': True, 'image_compact_info': {'timestamp': datetime.datetime.now().isoformat(), 'offloaded_count': offload_count}}
        _var_var_62.custom_metadata = {'is_image_compact_summary': True}
        logger.debug(f"Created image compact summary event: {len(_var_var_61)} chars")
        return _var_var_62

    def _rebind_llm_request_contents(self, llm_request, callback_context, events):
        if llm_request is None:
            return False
        else:
            try:
                _var_var_2 = getattr(callback_context, '_invocation_context', None)
                _var_var_64 = getattr(_var_var_2, 'branch', None)
                _var_var_65 = getattr(_var_var_2, 'agent', None)
                _var_var_66 = getattr(_var_var_65, 'name', '') or ''
                _var_var_67 = events
                if _var_var_2:
                    return getattr(_var_var_2, 'session', None)
                else:
                    pass
                _var_var_0 = None
                if _var_var_0 is not None:
                    if hasattr(_var_var_0, 'events'):
                        _var_var_67 = _var_var_0.events
                from google.adk.flows.llm_flows.contents import _get_contents
                llm_request.contents = _get_contents(_var_var_64, _var_var_67, _var_var_66)
                logger.debug(f"Rebound llm_request.contents from session events (count={len(llm_request.contents)})")
                return True
            except Exception:
                logger.warning(f"Failed to rebind llm_request.contents via _get_contents: {_var_var_7}; falling back to direct per-event copy")
                try:
                    _var_var_2 = getattr(callback_context, '_invocation_context', None)
                    if _var_var_2:
                        return getattr(_var_var_2, 'session', None)
                    else:
                        pass
                    _var_var_0 = None
                    if _var_var_0 is not None:
                        if hasattr(_var_var_0, 'events'):
                            return _var_var_0.events
                    else:
                        pass
                    _var_var_69 = events
                    _var_var_63 = copy
                    llm_request.contents = _var_var_69()
                    return True
                except Exception:
                    for _var_var_70 in _var_var_69:
                        logger.error(f"Fallback llm_request.contents rebind also failed: {_var_var_70}")
                return False

    def _store_offloaded_event_ids(self, callback_context, events, modified_event_indices):
        if not (callback_context and hasattr(callback_context, 'state')):
            pass
        else:
            _var_var_72 = []
            for _var_var_57 in modified_event_indices:
                if _var_var_57 < len(events):
                    _var_var_19 = getattr(events[_var_var_57], 'id', None)
                    if _var_var_19:
                        _var_var_72.append(_var_var_19)
            if _var_var_72:
                _var_var_73 = callback_context.state.get(IMAGE_COMPACT_OFFLOADED_IDS_KEY, []) or []
                _var_var_74 = list(dict.fromkeys(list(_var_var_73) + _var_var_72))
                callback_context.state[IMAGE_COMPACT_OFFLOADED_IDS_KEY] = _var_var_74
                logger.debug(f"Stored {len(_var_var_72)} offloaded event IDs for DB persistence (total tracked={len(_var_var_74)})")
            return

    async def check_and_compact_if_needed(self, events, llm_request, callback_context):
        _var_var_75 = self.calculate_request_size_bytes(events, llm_request)
        if _var_var_75 <= self.precheck_threshold:
            logger.debug(f"Image compact precheck: size={_var_var_75} bytes <= threshold={self.precheck_threshold}, skipping")
            return (False, None)
        logger.info(f"Image compact triggered: size={_var_var_75} bytes > threshold={self.precheck_threshold}")
        _var_var_14 = None
        return (True, _var_var_14)

    async def compact_on_error_fallback(self, events, llm_request, callback_context, error):
        logger.warning(f"Image compact fallback triggered due to error: {error}")

    async def execute_image_compact(self, events, llm_request, callback_context):
        _var_var_76 = get_request_output_handler()
        self._update_claude_client_session_state(callback_context)
        try:
            _var_var_17 = self.extract_images_from_events(events, llm_request)
            if not _var_var_17:
                logger.info('No images found in events, skipping image compact')
                return ImageCompactResult(was_compressed=False, error='No images found')
        for _var_var_77 in _var_var_17:
            logger.info(f"Found {len(_var_var_17)} images, total size: {_var_var_77} bytes")
            if _var_var_76:
                _var_var_78 = _var_var_77 / 1048576
                _var_var_76.output_working_info(f"Image compressing: {len(_var_var_17)} images ({_var_var_78:.1f}MB)...")
            _var_var_79 = self.batch_images_by_size(_var_var_17, self.summary_batch_size)
            _var_var_80 = []
            _var_var_81 = 0
            for _var_var_82, _var_var_83 in enumerate(_var_var_79):
                for _var_var_84 in _var_var_83:
                    logger.info(f"Processing summary batch {_var_var_82 + 1}/{len(_var_var_79)}: {len(_var_var_83)} images, {_var_var_84} bytes")
                    if _var_var_76:
                        if len(_var_var_79) > 1:
                            _var_var_76.output_working_info(f"Summarizing image batch {_var_var_82 + 1}/{len(_var_var_79)}...")
                    try:
                        _var_var_41 = None
                        _var_var_80.append(_var_var_41)
                        logger.debug(f"Summary batch {_var_var_82 + 1} summary: {len(_var_var_41)} chars")
                    except Exception:
                        _var_var_7 = await self.generate_batch_summary(_var_var_83)
                        logger.warning(f"Failed to generate summary for batch {_var_var_82 + 1}: {_var_var_7}")
                        _var_var_80.append(f"[Summary generation failed for batch {_var_var_82 + 1}]")
                        _var_var_81 += 1
                if _var_var_79:
                    if _var_var_81 == len(_var_var_79):
                        logger.warning(f"Image compact aborted: all {_var_var_81} summary batches failed, skipping offload so caller can fall back")
                        if _var_var_76:
                            _var_var_76.output_working_info('Image compact failed: all summary batches failed')
                        return ImageCompactResult(was_compressed=False, error=f"all {_var_var_81} summary batches failed")
                _var_var_85 = self._merge_batch_summaries(_var_var_80)
                _var_var_86 = {}
                _var_var_87 = 0
                for _var_var_88, _var_var_83 in enumerate(_var_var_79):
                    for _var_var_89 in range(len(_var_var_83)):
                        _var_var_90 = _var_var_87 + _var_var_89
                        if _var_var_88 < len(_var_var_80):
                            _var_var_86[_var_var_90] = f"See summary batch {_var_var_88 + 1}"
                    _var_var_87 += len(_var_var_83)
                _var_var_91 = get_request_group_id()
                _var_var_54, _var_var_55, _var_var_56 = self.offload_images(events, _var_var_17, _var_var_86, _var_var_91)
                self._store_offloaded_event_ids(callback_context, events, _var_var_56)
                if _var_var_55 > 0:
                    _var_var_62 = self.create_image_summary_event(_var_var_85, callback_context, _var_var_55)
                    _var_var_0 = None
                    _var_var_92 = None
                    if hasattr(callback_context, '_invocation_context'):
                        _var_var_2 = callback_context._invocation_context
                        _var_var_0 = getattr(_var_var_2, 'session', None)
                        _var_var_92 = getattr(_var_var_2, 'session_service', None)
                    if _var_var_92 and _var_var_0:
                        logger.debug('Persisted image compact summary event to database')
                        return await _var_var_92.append_event(_var_var_0, _var_var_62)
                    else:
                        if _var_var_0:
                            _var_var_0.events.append(_var_var_62)
                    self._rebind_llm_request_contents(llm_request, callback_context, events)
                _var_var_93 = self.calculate_request_size_bytes(events, llm_request)
                logger.info(f"Image compact completed: offloaded {_var_var_55} images, size {_var_var_77} -> {_var_var_93} bytes")
                if _var_var_76:
                    _var_var_94 = (_var_var_77 - _var_var_93) / 1048576
                    _var_var_76.output_working_info(f"Image compact completed: {_var_var_55} images summarized, {_var_var_94:.1f}MB saved.")
                return ImageCompactResult(was_compressed=True, summary_content=_var_var_85, offloaded_image_count=_var_var_55, original_size_bytes=_var_var_77, compressed_size_bytes=_var_var_93, batch_summaries=_var_var_80)
        except Exception:
            logger.error(f"Image compact failed: {_var_var_7}")
            return ImageCompactResult(was_compressed=False, error=str(_var_var_7))