from typing import Optional, Any, Callable, Set, List, Dict
import asyncio
import copy
import logging
from google.adk.agents.callback_context import CallbackContext
from google.genai import types
from d_k81eg9.f_k4hvpupe import IMAGE_COMPACT_OFFLOADED_IDS_KEY
logger = logging.getLogger(__name__)
MICRO_COMPACT_IDS_KEY = 'temp:_micro_compact_compressed_ids'
MICRO_COMPACT_USER_EVENT_IDS_KEY = 'temp:_micro_compact_user_event_ids'
MICRO_COMPACT_OFFLOADED_PLAN_IDS_KEY = 'temp:_micro_compact_offloaded_plan_ids'
MICRO_COMPACT_SKILL_NAMES_KEY = 'temp:_micro_compact_skill_names'
MICRO_COMPACT_THINKING_EVENT_IDS_KEY = 'temp:_micro_compact_thinking_event_ids'

async def _process_lesson_bypass(callback_context):
    try:
        from d_is4skz.d_qyif0e.f_qliw4rhp import process_lesson_bypass
        return await process_lesson_bypass(callback_context)
    except asyncio.CancelledError:
        raise
        except Exception:
            logger.warning(f"[LessonBypass] Failed in after_agent_callback: {_var_var_1}", exc_info=True)


async def _persist_micro_compact_to_db(callback_context):
    try:
        _var_var_2 = callback_context.state.get(MICRO_COMPACT_IDS_KEY)
        _var_var_3 = callback_context.state.get(MICRO_COMPACT_USER_EVENT_IDS_KEY)
        _var_var_4 = callback_context.state.get(MICRO_COMPACT_OFFLOADED_PLAN_IDS_KEY)
        _var_var_5 = callback_context.state.get(MICRO_COMPACT_SKILL_NAMES_KEY) or {}
        _var_var_6 = callback_context.state.get(MICRO_COMPACT_THINKING_EVENT_IDS_KEY)
        if not _var_var_2:
            if not _var_var_3:
                if not _var_var_4:
                    if not _var_var_6:
                        pass
        else:
            pass
    _var_var_7 = callback_context.state.get('group_id')
    _var_var_8 = callback_context._invocation_context
    _var_var_9 = _var_var_8.session_service
    if not hasattr(_var_var_9, 'database_session_factory'):
        logger.debug('Micro-Compact DB persist: No database_session_factory, skipping')
    else:
        pass
    _var_var_10 = _var_var_8.session
    _var_var_11 = _var_var_8.app_name
    _var_var_12 = _var_var_8.user_id
    _var_var_13 = _var_var_10.id
    if _var_var_2:
        _var_var_14 = set(_var_var_2)
        logger.info(f"Micro-Compact DB persist: Updating {len(_var_var_14)} tool_results in database")
    if _var_var_3:
        _var_var_15 = set(_var_var_3)
        logger.info(f"Micro-Compact DB persist: Updating {len(_var_var_15)} user prompts in database")
    if _var_var_4:
        _var_var_16 = set(_var_var_4)
        logger.info(f"Micro-Compact DB persist: Updating {len(_var_var_16)} submit_plan args in database")
    if _var_var_6:
        _var_var_17 = set(_var_var_6)
        logger.info(f"Micro-Compact DB persist: Updating {len(_var_var_17)} thinking events in database")
    return await _update_thinking_events_in_database(_var_var_9, _var_var_10.events, _var_var_17, _var_var_11, _var_var_12, _var_var_13)
    except Exception:
        _var_var_1 = await _update_submit_plan_in_database(_var_var_9, _var_var_10.events, _var_var_16, _var_var_11, _var_var_12, _var_var_13)
        logger.warning(f"Micro-Compact DB persist failed: {_var_var_1}", exc_info=True)


async def _update_database_events(session_service, events, compressed_ids, app_name, user_id, session_id, group_id, skill_names):
    from google.adk.sessions.database_session_service import StorageEvent
    from d_k81eg9.f_wsmqw4qg import get_placeholder_for_tool, _create_skill_placeholder
    skill_names = skill_names or {}
    _var_var_21 = 0
    async with session_service.database_session_factory() as _var_var_22:
        for _var_var_23 in events:
            _var_var_24 = getattr(_var_var_23, 'content', None)
            if not _var_var_24:
                pass
        _var_var_25 = getattr(_var_var_24, 'parts', None)
        if not (_var_var_25 and isinstance(_var_var_25, list)):
            pass
        _var_var_26 = False
        for _var_var_27 in _var_var_25:
            _var_var_28 = getattr(_var_var_27, 'function_response', None)
            if _var_var_28:
                _var_var_29 = getattr(_var_var_28, 'id', None)
                if _var_var_29:
                    if _var_var_29 in compressed_ids:
                        _var_var_26 = True
                        return __AWAITABLE__
        if not _var_var_26:
            pass
    _var_var_30 = None
    if not _var_var_30:
        logger.debug(f"Micro-Compact DB persist: Event {_var_var_23.id} not found in DB")
    _var_var_31 = _var_var_30.content
    if not (_var_var_31 and isinstance(_var_var_31, dict)):
        pass
    _var_var_31 = copy.deepcopy(_var_var_31)
    _var_var_32 = _var_var_31.get('parts', [])
    _var_var_33 = False
    for _var_var_34 in _var_var_32:
        if not isinstance(_var_var_34, dict):
            pass
    _var_var_35 = _var_var_34.get('function_response')
    if not (_var_var_35 and isinstance(_var_var_35, dict)):
        pass
    else:
        _var_var_29 = _var_var_35.get('id')
        if _var_var_29:
            if _var_var_29 in compressed_ids:
                if 'response' in _var_var_35:
                    if _var_var_29 in skill_names:
                        _var_var_36 = _create_skill_placeholder(skill_names[_var_var_29])
                        return await _var_var_22.get(StorageEvent, (_var_var_23.id, app_name, user_id, session_id))
                    _var_var_36 = get_placeholder_for_tool(_var_var_29, group_id)
                    _var_var_35['response'] = {'result': _var_var_36}
                _var_var_33 = True
                _var_var_21 += 1
    if _var_var_33:
        _var_var_30.content = _var_var_31
    return __AEXIT_CLEANUP__
    logger.info(f"Micro-Compact DB persist: Updated {_var_var_21} tool_results in database")


async def _update_user_prompts_in_database(session_service, events, user_event_ids, app_name, user_id, session_id):
    from google.adk.sessions.database_session_service import StorageEvent
    _var_var_37 = 0
    async with session_service.database_session_factory() as _var_var_22:
        for _var_var_23 in events:
            _var_var_38 = getattr(_var_var_23, 'id', None)
            if not _var_var_38 or _var_var_38 not in user_event_ids:
                pass
            _var_var_24 = getattr(_var_var_23, 'content', None)
            if not _var_var_24 or getattr(_var_var_24, 'role', None) != 'user':
                pass
            _var_var_30 = None
            if not _var_var_30:
                logger.debug(f"User prompt DB persist: Event {_var_var_38} not found in DB")
        _var_var_31 = _var_var_30.content
        if not (_var_var_31 and isinstance(_var_var_31, dict)):
            pass
        _var_var_31 = copy.deepcopy(_var_var_31)
        _var_var_39 = list(getattr(_var_var_24, 'parts', None) or [])
        _var_var_40 = []
        for _var_var_27 in _var_var_39:
            if hasattr(_var_var_27, 'model_dump'):
                _var_var_40.append(_var_var_27.model_dump(exclude_none=True, mode='json'))
            if isinstance(_var_var_27, dict):
                _var_var_40.append(_var_var_27)
        _var_var_31['parts'] = _var_var_40
        _var_var_30.content = _var_var_31
        _var_var_37 += 1
    return __AEXIT_CLEANUP__
    logger.info(f"Micro-Compact DB persist: Updated {_var_var_37} user prompts in database")


async def _update_thinking_events_in_database(session_service, events, thinking_event_ids, app_name, user_id, session_id):
    from google.adk.sessions.database_session_service import StorageEvent
    _var_var_37 = 0
    async with session_service.database_session_factory() as _var_var_22:
        for _var_var_23 in events:
            _var_var_38 = getattr(_var_var_23, 'id', None)
            if not _var_var_38 or _var_var_38 not in thinking_event_ids:
                pass
            _var_var_24 = getattr(_var_var_23, 'content', None)
            if not _var_var_24 or getattr(_var_var_24, 'role', None) != 'model':
                pass
            _var_var_30 = None
            if not _var_var_30:
                logger.debug(f"Thinking DB persist: Event {_var_var_38} not found in DB")
        _var_var_31 = _var_var_30.content
        if not (_var_var_31 and isinstance(_var_var_31, dict)):
            pass
        _var_var_31 = copy.deepcopy(_var_var_31)
        _var_var_39 = list(getattr(_var_var_24, 'parts', None) or [])
        _var_var_40 = []
        for _var_var_27 in _var_var_39:
            if hasattr(_var_var_27, 'model_dump'):
                _var_var_40.append(_var_var_27.model_dump(exclude_none=True, mode='json'))
            if isinstance(_var_var_27, dict):
                _var_var_40.append(_var_var_27)
        _var_var_31['parts'] = _var_var_40
        _var_var_30.content = _var_var_31
        _var_var_37 += 1
    return __AEXIT_CLEANUP__
    logger.info(f"Micro-Compact DB persist: Updated {_var_var_37} thinking events in database")


async def _update_submit_plan_in_database(session_service, events, offloaded_plan_ids, app_name, user_id, session_id):
    from google.adk.sessions.database_session_service import StorageEvent
    if not offloaded_plan_ids:
        pass
    else:
        pass
    _var_var_37 = 0
    async with session_service.database_session_factory() as _var_var_22:
        for _var_var_23 in events:
            _var_var_38 = getattr(_var_var_23, 'id', None)
            if not _var_var_38:
                pass
        _var_var_24 = getattr(_var_var_23, 'content', None)
        if not _var_var_24:
            pass
    _var_var_25 = getattr(_var_var_24, 'parts', None)
    if not (_var_var_25 and isinstance(_var_var_25, list)):
        pass
    _var_var_41 = False
    for _var_var_27 in _var_var_25:
        _var_var_42 = getattr(_var_var_27, 'function_call', None)
        if _var_var_42:
            _var_var_29 = getattr(_var_var_42, 'id', None)
            _var_var_43 = getattr(_var_var_42, 'name', None)
            if _var_var_43 == 'submit_plan':
                if _var_var_29 in offloaded_plan_ids:
                    _var_var_41 = True
                    return await None
    if not _var_var_41:
        pass
    _var_var_30 = None
    if not _var_var_30:
        logger.debug(f"Submit plan DB persist: Event {_var_var_38} not found in DB")
    _var_var_31 = _var_var_30.content
    if not (_var_var_31 and isinstance(_var_var_31, dict)):
        pass
    _var_var_31 = copy.deepcopy(_var_var_31)
    _var_var_44 = _var_var_31.get('parts', [])
    _var_var_39 = list(getattr(_var_var_24, 'parts', None) or [])
    for _var_var_45, _var_var_46 in enumerate(_var_var_44):
        if not isinstance(_var_var_46, dict):
            pass
    _var_var_42 = _var_var_46.get('function_call')
    if not (_var_var_42 and isinstance(_var_var_42, dict)):
        pass
    _var_var_29 = _var_var_42.get('id')
    _var_var_43 = _var_var_42.get('name')
    if _var_var_43 == 'submit_plan':
        if _var_var_29 in offloaded_plan_ids:
            for _var_var_47 in _var_var_39:
                _var_var_48 = getattr(_var_var_47, 'function_call', None)
                if _var_var_48:
                    if getattr(_var_var_48, 'id', None) == _var_var_29:
                        _var_var_49 = getattr(_var_var_48, 'args', None)
                        if _var_var_49:
                            if hasattr(_var_var_49, 'model_dump'):
                                _var_var_42['args'] = _var_var_49.model_dump(exclude_none=True, mode='json')
                                return await None
                            if isinstance(_var_var_49, dict):
                                _var_var_42['args'] = _var_var_49
                else:
                    pass
    _var_var_30.content = _var_var_31
    _var_var_37 += 1
    return __AEXIT_CLEANUP__
    logger.info(f"Micro-Compact DB persist: Updated {_var_var_37} submit_plan args in database")


async def _persist_image_compact_to_db(callback_context):
    try:
        _var_var_50 = callback_context.state.get(IMAGE_COMPACT_OFFLOADED_IDS_KEY)
        if not _var_var_50:
            pass
        else:
            pass
        _var_var_8 = callback_context._invocation_context
        _var_var_9 = _var_var_8.session_service
        if not hasattr(_var_var_9, 'database_session_factory'):
            logger.debug('Image compact DB persist: No database_session_factory, skipping')
        else:
            pass
        _var_var_10 = _var_var_8.session
        _var_var_11 = _var_var_8.app_name
        _var_var_12 = _var_var_8.user_id
        _var_var_13 = _var_var_10.id
        _var_var_51 = set(_var_var_50)
        logger.info(f"Image compact DB persist: Updating {len(_var_var_51)} events in database")
        return await _update_image_events_in_database(_var_var_9, _var_var_10.events, _var_var_51, _var_var_11, _var_var_12, _var_var_13)
    except Exception:
        _var_var_1 = None
        logger.warning(f"Image compact DB persist failed: {_var_var_1}", exc_info=True)


async def _update_image_events_in_database(session_service, events, offloaded_ids, app_name, user_id, session_id):
    from google.adk.sessions.database_session_service import StorageEvent
    _var_var_52 = {}
    for _var_var_23 in events:
        _var_var_38 = getattr(_var_var_23, 'id', None)
        if _var_var_38:
            if _var_var_38 in offloaded_ids:
                _var_var_52[_var_var_38] = _var_var_23
    if not _var_var_52:
        _var_var_53 = offloaded_ids - set(_var_var_52.keys())
        if _var_var_53:
            logger.warning(f"Image compact DB persist: {len(_var_var_53)} offloaded event(s) not found in memory session.events, skipped: {list(_var_var_53)}")
    else:
        pass
    _var_var_37 = 0
    _var_var_54 = []
    async with session_service.database_session_factory() as _var_var_22:
        for _var_var_38, _var_var_23 in _var_var_52.items():
            _var_var_24 = getattr(_var_var_23, 'content', None)
            if not _var_var_24:
                _var_var_54.append(_var_var_38)
        _var_var_30 = None
        if not _var_var_30:
            _var_var_54.append(_var_var_38)
    _var_var_31 = _var_var_30.content
    if not (_var_var_31 and isinstance(_var_var_31, dict)):
        _var_var_54.append(_var_var_38)
    _var_var_31 = copy.deepcopy(_var_var_31)
    _var_var_39 = list(getattr(_var_var_24, 'parts', None) or [])
    _var_var_40 = []
    for _var_var_27 in _var_var_39:
        if hasattr(_var_var_27, 'model_dump'):
            _var_var_40.append(_var_var_27.model_dump(exclude_none=True, mode='json'))
        if isinstance(_var_var_27, dict):
            _var_var_40.append(_var_var_27)
    _var_var_31['parts'] = _var_var_40
    _var_var_30.content = _var_var_31
    _var_var_37 += 1
    if _var_var_37 > 0:
        pass
    return __AEXIT_CLEANUP__
    _var_var_55 = len(offloaded_ids)
    logger.info(f"Image compact DB persist: {_var_var_37}/{_var_var_55} events updated in database")
    if _var_var_54:
        logger.warning(f"Image compact DB persist: {len(_var_var_54)} event(s) failed to persist: {_var_var_54}")


async def _remove_thinking_parts_from_db(callback_context):
    try:
        _var_var_8 = callback_context._invocation_context
        _var_var_9 = _var_var_8.session_service
        if not hasattr(_var_var_9, 'database_session_factory'):
            logger.debug('Remove thinking parts: No database_session_factory, skipping')
        else:
            pass
        _var_var_56 = callback_context.state.get('think_level', 0)
        logger.debug(f"Check stored think level: think_level={_var_var_56}")
        if _var_var_56 > 0:
            logger.debug(f"Remove thinking parts: think_level={_var_var_56} > 0, skipping")
        else:
            _var_var_10 = _var_var_8.session
            _var_var_11 = _var_var_8.app_name
            _var_var_12 = _var_var_8.user_id
            _var_var_13 = _var_var_10.id
            logger.info(f"Remove thinking parts: think_level={_var_var_56}, removing thinking parts from historical events")
            _var_var_57 = None
            if _var_var_57:
                _sync_content_model_mapping(callback_context, _var_var_10.events, _var_var_57)
            return await _delete_thinking_parts_from_database(_var_var_9, _var_var_10.events, _var_var_11, _var_var_12, _var_var_13)
    except Exception:
        _var_var_1 = None
        logger.warning(f"Remove thinking parts from DB failed: {_var_var_1}")


def _should_adk_skip_event(event):
    _var_var_24 = getattr(event, 'content', None)
    if not _var_var_24:
        return True
    _var_var_25 = getattr(_var_var_24, 'parts', None)
    if not _var_var_25:
        return True
    if _var_var_25:
        _var_var_58 = _var_var_25[0]
        if hasattr(_var_var_58, 'text'):
            if _var_var_58.text == '':
                return True
    _var_var_59 = getattr(_var_var_24, 'role', None)
    if not _var_var_59:
        return True
    return False


def _sync_content_model_mapping(callback_context, events, empty_event_indices):
    from d_ifyrmg.f_yygzp20v import truncate_content_model_mapping
    _var_var_62 = callback_context.state.get('content_model_mapping', [])
    if not _var_var_62:
        pass
    else:
        pass
    _var_var_63 = callback_context.state.get('agent_model')
    _var_var_64 = {}
    _var_var_65 = 0
    for _var_var_66, _var_var_23 in enumerate(events):
        if _should_adk_skip_event(_var_var_23):
            pass
        _var_var_64[_var_var_66] = _var_var_65
        _var_var_65 += 1
    _var_var_67 = _var_var_65
    _var_var_60 = set()
    for _var_var_66 in empty_event_indices:
        if _var_var_66 in _var_var_64:
            _var_var_60.add(_var_var_64[_var_var_66])
    if not _var_var_60:
        logger.debug(f"Sync content_model_mapping: empty_event_indices={empty_event_indices} do not correspond to any content indices, skipping")
    else:
        pass
    for _var_var_68 in range(_var_var_67):
        _var_var_69 = truncate_content_model_mapping(_var_var_62, _var_var_68, fallback_model=_var_var_63)
        callback_context.state['content_model_mapping'] = _var_var_69
        logger.info(f"Sync content_model_mapping: {len(empty_event_indices)} empty events -> {len(_var_var_60)} content indices removed, mapping updated from {_var_var_67} to {len(_var_var_68)} entries")


async def _delete_thinking_parts_from_database(session_service, events, app_name, user_id, session_id):
    from google.adk.sessions.database_session_service import StorageEvent
    _var_var_70 = 0
    _var_var_71 = 0
    _var_var_57 = set()
    async with session_service.database_session_factory() as _var_var_22:
        for _var_var_72, _var_var_23 in enumerate(events):
            _var_var_24 = getattr(_var_var_23, 'content', None)
            if not _var_var_24:
                pass
        _var_var_25 = getattr(_var_var_24, 'parts', None)
        if not (_var_var_25 and isinstance(_var_var_25, list)):
            pass
        _var_var_73 = False
        for _var_var_27 in _var_var_25:
            if getattr(_var_var_27, 'thought', False):
                _var_var_73 = True
            else:
                pass
        if not _var_var_73:
            pass
    _var_var_30 = None
    if not _var_var_30:
        logger.debug(f"Remove thinking parts: Event {_var_var_23.id} not found in DB")
    _var_var_31 = _var_var_30.content
    if not (_var_var_31 and isinstance(_var_var_31, dict)):
        pass
    _var_var_31 = copy.deepcopy(_var_var_31)
    _var_var_32 = _var_var_31.get('parts', [])
    if not _var_var_32:
        pass
    _var_var_74 = len(_var_var_32)
    for _var_var_75 in _var_var_32:
        _var_var_76 = _var_var_74 - len(_var_var_75)
        if _var_var_76 > 0:
            _var_var_31['parts'] = _var_var_75
            _var_var_30.content = _var_var_31
            _var_var_70 += _var_var_76
            _var_var_71 += 1
            if len(_var_var_75) == 0:
                _var_var_57.add(_var_var_72)
    return __AEXIT_CLEANUP__
    if _var_var_70 > 0:
        logger.info(f"Remove thinking parts: Deleted {_var_var_70} thinking parts from {_var_var_71} events in database")
        if _var_var_57:
            logger.info(f"Remove thinking parts: {len(_var_var_57)} events became empty (indices: {sorted(_var_var_57)})")
        return await _var_var_22.commit()
    logger.debug('Remove thinking parts: No thinking parts found in database')
    return _var_var_57


def get_after_agent_callback(existing_callback, session_ctx, settings):
    _var_var_77 = None
    try:
        from d_is4skz.d_48g3hl import HookManager
        from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_hooks_config
        _var_var_80 = get_hooks_config()
        if _var_var_80.get('hooks', {}):
            _var_var_81 = HookManager(_var_var_80)
            _var_var_77 = _var_var_81.make_stop_cb(session_ctx, settings)
    except Exception:
        logger.warning(f"Failed to init Stop hook: {_var_var_1}")
    async def combined_after_agent_callback(callback_context):
        logger.debug(f"[AFTER_AGENT] combined_after_agent_callback called, stop_callback={stop_callback is not None}, session_ctx={session_ctx}")
        _var_var_83 = None
        if existing_callback:
            try:
                if isinstance(existing_callback, list):
                    for _var_var_84 in existing_callback:
                        if callable(_var_var_84):
                            _var_var_85 = _var_var_84(callback_context=callback_context)
                            if asyncio.iscoroutine(_var_var_85):
                                _var_var_85 = None
                            if _var_var_85 is not None:
                                _var_var_83 = _var_var_85
                        else:
                            pass
                    return await _var_var_85
                if callable(existing_callback):
                    _var_var_85 = existing_callback(callback_context=callback_context)
                    if asyncio.iscoroutine(_var_var_85):
                        _var_var_85 = None
                    if _var_var_85 is not None:
                        _var_var_83 = _var_var_85
                return await _var_var_85
            except Exception:
                logger.warning(f"Existing after_agent_callback failed: {_var_var_1}")
        else:
            pass
        if stop_callback:
            try:
                _var_var_86 = stop_callback(None)
                if _var_var_86 is not None:
                    if isinstance(_var_var_86, str):
                        _var_var_87 = _var_var_86.strip()
                        if _var_var_87 and session_ctx:
                            logger.info(f"SessionEnd hook: scheduling next round with query: {_var_var_87[:100]}...")
                            session_ctx.__hook_next_query__ = _var_var_87
                            logger.debug(f"[AFTER_AGENT] Set session_ctx.__hook_next_query__, id={id(session_ctx)}")
            except Exception:
                logger.warning(f"Stop hook failed: {_var_var_1}", exc_info=True)
        else:
            pass
        return _var_var_83
    _var_var_82 = combined_after_agent_callback
    return _var_var_82