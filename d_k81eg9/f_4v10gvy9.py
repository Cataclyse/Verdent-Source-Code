import asyncio
import datetime
import logging
import math
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from google.adk.events import Event
from google.adk.events.event_actions import EventActions
from google.adk.models.llm_request import LlmRequest
from google.genai import types
from d_k81eg9.f_ix5s8c06 import BlockCompressionAllFailedError, ContextCompressor
from d_k81eg9.f_9ru62qof import is_byok_model, is_request_eco_enabled, should_use_block_compression_mode
from d_k81eg9.f_k4hvpupe import ImageCompactor
from d_k81eg9.f_wsmqw4qg import PLACEHOLDER_THINKING, execute_micro_compact, get_placeholder_for_tool
from d_k81eg9.f_c1qashh2 import TokenBudgetManager, _normalize_state_mapping
from d_is4skz.d_g85mdm.f_95tr5qv4 import CompressionConfig, Settings
from d_jix6my.f_f853e7ka import part_to_message_block
from d_jix6my.f_il1wj8w6 import get_model_config
from d_jix6my.f_7jwu1wg6 import count_tokens_async
from resources.resource import get_current_parent_tool_id, get_request_output_handler
from d_ifyrmg.f_buop87gn import start_as_current_span
from d_ifyrmg.f_eop5qrt4 import convert_events_to_messages
from d_ifyrmg.f_yygzp20v import add_model_mapping, get_model_by_index, truncate_content_model_mapping
from d_ifyrmg.f_iuinbazc import log_info
logger = logging.getLogger(__name__)
DEFAULT_CACHE_MISS_TRIGGER_WINDOW_SECONDS = 3600
STATE_LAST_CACHE_HIT_TIMESTAMP_KEY = '_last_cache_hit_timestamp'
STATE_LAST_CACHE_MISS_TRIGGER_TIMESTAMP_KEY = '_last_cache_miss_trigger_timestamp'

def _safe_positive_int_ab_param(value, default, param_name):
    if value is None:
        return default
    else:
        try:
            _var_var_0 = int(value)
        except (TypeError, ValueError):
            logger.warning('Invalid param %s=%r, using default %s', param_name, value, default)
    if _var_var_0 <= 0:
        logger.warning('Invalid param %s=%r, expected positive integer, using default %s', param_name, value, default)
        return default
    return _var_var_0


def _get_session_agent_model(callback_context, llm_request):
    if callback_context:
        if getattr(callback_context, 'state', None):
            _var_var_1 = callback_context.state.get('agent_model')
            if _var_var_1:
                logger.info('Compression model follows main model from callback state: agent_model=%s', _var_var_1)
                return _var_var_1
    try:
        _var_var_2 = callback_context._invocation_context.session
        _var_var_3 = getattr(_var_var_2, 'state', None)
        if _var_var_3:
            _var_var_1 = _var_var_3.get('agent_model')
            if _var_var_1:
                logger.info('Compression model follows main model from session state: agent_model=%s', _var_var_1)
                return _var_var_1
    except (AttributeError, Exception):
        pass
    if llm_request:
        if getattr(llm_request, 'model', None):
            logger.info('Compression model falls back to request model: agent_model=%s', llm_request.model)
            return llm_request.model
    logger.info('Compression model unavailable from session state, using default compression model path')


def _resolve_selected_compression_model(callback_context, llm_request, default_model):
    _var_var_4 = getattr(llm_request, 'model', None)
    _var_var_5 = should_use_block_compression_mode(_var_var_4)
    if not _var_var_5:
        return (default_model, 'config_default', False)
    _var_var_6 = is_request_eco_enabled()
    if _var_var_6:
        _var_var_7 = 'eco'
    else:
        if is_byok_model(_var_var_4):
            _var_var_7 = 'byok'
        else:
            _var_var_7 = 'keyword_model'
    if callback_context:
        if getattr(callback_context, 'state', None):
            _var_var_1 = callback_context.state.get('agent_model')
            if _var_var_1:
                return (_var_var_1, _var_var_7, _var_var_5)
    try:
        _var_var_2 = callback_context._invocation_context.session
        _var_var_3 = getattr(_var_var_2, 'state', None)
        if _var_var_3:
            _var_var_1 = _var_var_3.get('agent_model')
            if _var_var_1:
                return (_var_var_1, _var_var_7, _var_var_5)
    except (AttributeError, Exception):
        pass
    if _var_var_4:
        return (_var_var_4, _var_var_7, _var_var_5)
    return (default_model, 'config_default', _var_var_5)


class CompressionCallback:
    def __init__(self, compression_config, compressor, threshold, context_id, model_name, settings):
        self.compression_config = compression_config or CompressionConfig()
        if threshold is not None:
            return threshold
        self.threshold = self.compression_config.context_compression_threshold
        self.context_id = context_id
        self.model_name = model_name
        self._is_manager_mode = bool(context_id and context_id.startswith('manager_'))
        if settings:
            return getattr(settings, 'ab_params', {})
        self.ab_params = {}
        self.token_budget_manager = TokenBudgetManager(self.ab_params)
        logger.info(f"CompressionCallback init: context_id={context_id}, _is_manager_mode={self._is_manager_mode}")
        self.micro_compact_enabled = self.ab_params.get('micro_compact_enable', True)
        self.micro_compact_persistence = self.ab_params.get('micro_compact_persistence', True)
        self.structured_compression_enabled = self.ab_params.get('structured_compression_enable', True)
        logger.debug(f"Structured compression enabled: {self.structured_compression_enabled}")
        if settings:
            return self.ab_params.get('async_compression_enable', True)
        self.async_compression_enabled = False
        logger.debug(f"Async compression enabled: {self.async_compression_enabled}")
        self.cache_miss_trigger_window_seconds = _safe_positive_int_ab_param(self.ab_params.get('cache_miss_trigger_window_seconds', DEFAULT_CACHE_MISS_TRIGGER_WINDOW_SECONDS), default=DEFAULT_CACHE_MISS_TRIGGER_WINDOW_SECONDS, param_name='cache_miss_trigger_window_seconds')
        self._bg_compression_status = None
        self._bg_compression_result = None
        self._bg_compression_lock = asyncio.Lock()
        self._bg_compression_task = None
        self._bg_compression_generation = 0
        self._bg_compression_start_time = None
        self._last_full_compact_timestamp = None
        self._full_compact_cooldown_seconds = 5
        self.model_config = None
        if model_name:
            self.model_config = get_model_config(model_name)
            logger.debug(f"Loaded model config for {model_name}: context_window={self.model_config.context_window}")
        _var_var_8 = self.compression_config.context_compression_model
        self.compression_model_config = get_model_config(_var_var_8)
        logger.debug(f"Loaded compression model config for {_var_var_8}: context_window={self.compression_model_config.context_window}")
        self.min_preserve_events = self.compression_config.min_preserve_events
        self.min_net_event_reduction = self.compression_config.min_net_event_reduction
        self.min_token_reduction_ratio = self.compression_config.min_token_reduction_ratio
        if self.model_config:
            if self.model_config.max_input_tokens > 0:
                self.context_limit = self.model_config.max_input_tokens
            else:
                self.context_limit = self.model_config.context_window
            self.max_tokens_estimate = self.compression_config.max_compression_output_tokens
            _var_var_9 = self.context_limit - self.max_tokens_estimate
            if _var_var_9 <= 0:
                logger.warning(f"Invalid effective window from model_config: {self.context_limit} - {self.max_tokens_estimate} = {_var_var_9}. Falling back to compression_config.context_limit={self.compression_config.context_limit}")
                self.context_limit = self.compression_config.context_limit
            logger.debug(f"Using MAIN model limits for threshold: context_limit={self.context_limit}, max_tokens={self.max_tokens_estimate}")
        else:
            self.context_limit = self.compression_config.context_limit
            self.max_tokens_estimate = self.compression_config.max_tokens_estimate
            logger.debug(f"Using config defaults: context_limit={self.context_limit}, max_tokens={self.max_tokens_estimate}")
        logger.debug('🔧 CompressionCallback initialized:')
        logger.debug(f"  main_model: {self.model_name}")
        logger.debug(f"  compression_model: {_var_var_8}")
        logger.debug(f"  context_limit (from MAIN model): {self.context_limit}")
        logger.debug(f"  max_tokens_estimate: {self.max_tokens_estimate}")
        logger.debug(f"  micro_compact_enabled: {self.micro_compact_enabled}")
        logger.debug(f"  micro_compact_persistence: {self.micro_compact_persistence}")
        if self.compression_model_config:
            logger.debug(f"  compression_model context_window: {self.compression_model_config.context_window}")
        logger.debug(f"  compression_config.context_limit (fallback): {self.compression_config.context_limit}")
        _var_var_10 = self.model_name or self.compression_config.context_compression_model
        self.compressor_fallback_model = self.compression_config.context_compression_model
        self.manager_compact_fallback_model = self.compression_config.manager_compact_model
        self._compression_lock = asyncio.Lock()
        if compressor is None:
            self.compressor = ContextCompressor(compression_config=self.compression_config, session_id=context_id, threshold=self.threshold, compression_model=_var_var_10, model_name=self.model_name)
        else:
            self.compressor = compressor
        self._compression_count = 0
        self._micro_compact_count = 0
        self._manager_compact_executor = None
        self.image_compact_enabled = getattr(self.compression_config, 'image_compact_enable', True)
        if self.ab_params:
            if 'image_compact_enable' in self.ab_params:
                self.image_compact_enabled = self.ab_params['image_compact_enable']
        self.image_compactor = None
        if self.image_compact_enabled:
            self.image_compactor = ImageCompactor(compression_config=self.compression_config, compression_model=_var_var_10, max_output_tokens=getattr(self.compression_config, 'image_summary_max_tokens', 4000), session_id=context_id)
            logger.debug('ImageCompactor initialized')
        logger.debug(f"CompressionCallback initialized with threshold={self.threshold}, context_id={context_id}")
        logger.debug(f"Boundary parameters: min_preserve={self.min_preserve_events}, min_reduction={self.min_net_event_reduction}")
        logger.debug(f"Image compact enabled: {self.image_compact_enabled}")

    def _refresh_manager_mode(self, callback_context):
        _var_var_11 = callback_context.state.get('mode') == 'manager'
        self._is_manager_mode = _var_var_11
        if _var_var_11:
            if self._manager_compact_executor is None:
                try:
                    from d_k81eg9.d_e0mcna import ManagerCompactExecutor
                    _var_var_13 = _get_session_agent_model(callback_context) or self.manager_compact_fallback_model
                    self._manager_compact_executor = ManagerCompactExecutor(compression_model=_var_var_13, max_output_tokens=self.compression_config.max_compression_output_tokens, compression_config=self.compression_config, session_id=self.context_id, conv_id=None)
                    logger.info("✅ ManagerCompactExecutor initialized successfully for context_id='%s'", self.context_id)
                except Exception:
                    logger.error("❌ Failed to initialize ManagerCompactExecutor for context_id='%s': %s", self.context_id, _var_var_14, exc_info=True)
            else:
                pass
        else:
            pass
        return _var_var_11

    def _get_last_cache_hit_timestamp(self, callback_context):
        _var_var_15 = callback_context.state.get(STATE_LAST_CACHE_HIT_TIMESTAMP_KEY)
        if isinstance(_var_var_15, (int, float)):
            return float(_var_var_15)

    def _get_last_cache_miss_trigger_timestamp(self, callback_context):
        _var_var_15 = callback_context.state.get(STATE_LAST_CACHE_MISS_TRIGGER_TIMESTAMP_KEY)
        if isinstance(_var_var_15, (int, float)):
            return float(_var_var_15)

    def _is_manager_cache_miss_triggered(self, callback_context, token_count):
        if self._is_manager_mode:
            if not (self.micro_compact_enabled and self.model_config):
                pass
            return False
        else:
            _var_var_16 = self.model_config.micro_compact_threshold(self.compression_config.micro_compact_warning_buffer)
            if token_count > _var_var_16:
                return False
            _var_var_17 = self._get_last_cache_hit_timestamp(callback_context)
            if _var_var_17 is None:
                logger.debug('Manager cache miss micro-compact pre-check skipped: no cache hit timestamp')
                return False
            _var_var_18 = self._get_last_cache_miss_trigger_timestamp(callback_context)
            if _var_var_18 is not None:
                if _var_var_18 >= _var_var_17:
                    logger.debug('Manager cache miss micro-compact pre-check skipped: already triggered after last cache hit (hit=%s, miss_trigger=%s)', int(_var_var_17), int(_var_var_18))
                    return False
            _var_var_19 = time.time() - _var_var_17
            _var_var_20 = _var_var_19 >= self.cache_miss_trigger_window_seconds
            logger.debug('Manager cache miss micro-compact pre-check: elapsed=%ss, threshold=%ss, trigger=%s', int(_var_var_19), self.cache_miss_trigger_window_seconds, _var_var_20)
        return _var_var_20

    async def _start_background_compression(self, events, callback_context, llm_request, token_count):
        if self._bg_compression_status == 'compressing':
            logger.debug('Background compression already running, skipping')
        else:
            self._bg_compression_status = 'compressing'
            self._bg_compression_generation += 1
            self._bg_compression_start_time = time.time()
            async with self._bg_compression_lock as _var_var_21:
                logger.info(f"Starting background compression: token_count={token_count:,}, generation={_var_var_21}")
                return __AEXIT_CLEANUP__
            self._bg_compression_task = asyncio.create_task(self._execute_background_compression(events, callback_context, llm_request, token_count, _var_var_21))
            self._bg_compression_task.add_done_callback(self._on_background_compression_done)

    async def _execute_background_compression(self, events, callback_context, llm_request, token_count, generation):
        try:
            logger.debug('Background compression: executing standard compression flow')
            _var_var_22 = None
            if self._bg_compression_generation != generation:
                logger.warning(f"Stale bg compression completed (task_gen={generation}, current_gen={self._bg_compression_generation}), discarding result")
            else:
                if self._is_compression_successful(_var_var_22):
                    self._bg_compression_result = {'compression_result': _var_var_22, 'events': events, 'callback_context': callback_context, 'llm_request': llm_request, 'token_count': token_count, 'snapshot_event_count': len(events)}
                    self._bg_compression_status = 'ready'
                    self._bg_compression_start_time = None
                    logger.info('Background compression completed successfully, status=ready')
                else:
                    self._bg_compression_status = None
                    self._bg_compression_result = None
                    self._bg_compression_start_time = None
                    logger.warning('Background compression failed, status reset to None')
                return __AEXIT_CLEANUP__
        except Exception:
            async with self._bg_compression_lock as _var_var_14:
                logger.error(f"Background compression error: {_var_var_14}")
                if self._bg_compression_generation != generation:
                    pass
                else:
                    self._bg_compression_status = None
                    self._bg_compression_result = None
                    self._bg_compression_start_time = None
                    return __AEXIT_CLEANUP__

    def _on_background_compression_done(self, task):
        try:
            _var_var_23 = task.exception()
            if _var_var_23:
                logger.error(f"Background compression task raised exception: {_var_var_23}")
        except asyncio.CancelledError:
            logger.debug('Background compression task was cancelled')
        except Exception:
            logger.error(f"Error handling background compression task completion: {_var_var_14}")

    async def _check_and_apply_background_result(self, callback_context, llm_request, token_count):
        if not (not self._bg_compression_status != 'ready' and self._bg_compression_result):
            pass
        return False
        else:
            async with self._bg_compression_lock as _var_var_24:
                _var_var_25 = _var_var_24.get('snapshot_event_count')
                _var_var_2 = callback_context._invocation_context.session
                if _var_var_2:
                    return len(_var_var_2.events)
            _var_var_26 = 0
            if _var_var_25 is not None:
                if _var_var_26 < _var_var_25:
                    logger.warning(f"Session events shrunk since snapshot (snapshot={_var_var_25}, current={_var_var_26}), likely a sync compression ran in between. Discarding stale async result.")
                    self._bg_compression_status = None
                    self._bg_compression_result = None
                    return False
            logger.info('Background compression ready, applying in pre-turn')
            _var_var_22 = _var_var_24['compression_result']
            _var_var_27 = _var_var_24['events']
            self._bg_compression_status = 'applied'
            self._bg_compression_result = None
            self._bg_compression_start_time = None
            logger.info('Background compression applied in pre-turn')
            if not None:
                await self._process_successful_compression(_var_var_22, _var_var_27, callback_context, llm_request, snapshot_event_count=_var_var_25)

    async def _apply_background_compression_in_post_turn(self, callback_context):
        if not (not self._bg_compression_status != 'ready' and self._bg_compression_result):
            pass
        return False
        else:
            logger.info('Applying background compression in post-turn')
            async with self._bg_compression_lock as _var_var_24:
                _var_var_22 = _var_var_24['compression_result']
                _var_var_27 = _var_var_24['events']
                _var_var_28 = _var_var_24['llm_request']
                _var_var_29 = _var_var_24['callback_context']
                _var_var_25 = _var_var_24.get('snapshot_event_count')
                _var_var_30 = _var_var_29
                if not hasattr(_var_var_30, '_invocation_context'):
                    logger.warning('Stored callback_context has no _invocation_context, falling back to passed callback_context')
                    _var_var_30 = callback_context
            self._bg_compression_status = 'applied'
            self._bg_compression_result = None
            self._bg_compression_start_time = None
            logger.info('Background compression applied in post-turn')
            return True
            if not None:
                pass
        await __AEXIT_CLEANUP__
        await self._process_successful_compression(_var_var_22, _var_var_27, _var_var_30, _var_var_28, snapshot_event_count=_var_var_25)

    async def on_post_turn(self, callback_context):
        if not self.async_compression_enabled:
            pass
        else:
            pass
        try:
            self._refresh_manager_mode(callback_context)
            if self._bg_compression_task:
                if not self._bg_compression_task.done():
                    if self._is_manager_mode:
                        return self.compression_config.manager_bg_post_turn_timeout
                    else:
                        pass
                    _var_var_31 = self.compression_config.worker_bg_post_turn_timeout
                    logger.info(f"Post-turn: waiting for background compression ({_var_var_31}s timeout)...")
                    try:
                        return await asyncio.wait_for(asyncio.shield(self._bg_compression_task), timeout=_var_var_31)
                    except asyncio.TimeoutError:
                        if self._is_manager_mode:
                            return 'manager'
                        else:
                            pass
                        _var_var_32 = 'worker'
                        logger.warning(f"Post-turn ({_var_var_32}): bg compression timed out after {_var_var_31}s, cancelling task and cleaning up")
                        self._bg_compression_generation += 1
                        if self._bg_compression_task:
                            if not self._bg_compression_task.done():
                                self._bg_compression_task.cancel()
                    self._bg_compression_status = None
                    self._bg_compression_result = None
                    self._bg_compression_task = None
                    self._bg_compression_start_time = None
                    return __AEXIT_CLEANUP__
            except Exception:
                async with self._bg_compression_lock as _var_var_14:
                    logger.warning(f"Post-turn: background compression task failed: {_var_var_14}")
        else:
            pass
        _var_var_33 = None
        if _var_var_33:
            logger.info('Post-turn background compression application completed')
        return await self._apply_background_compression_in_post_turn(callback_context)
        except Exception:
            _var_var_14 = __AWAITABLE__
            logger.error(f"Post-turn background compression application failed: {_var_var_14}")

    async def __call__(self, callback_context, llm_request):
        logger.debug('CompressionCallback called - PRE-REQUEST compression check before LLM')
        try:
            self._refresh_manager_mode(callback_context)
            async with self._compression_lock as _var_var_34:
                if _var_var_34:
                    if not callback_context.state.get('_git_status_persisted'):
                        callback_context.state['_cached_git_status_section'] = _var_var_34
                        callback_context.state['_git_status_persisted'] = True
            _var_var_35 = False
            if self.image_compact_enabled:
                if self.image_compactor:
                    _var_var_36 = self._validate_and_get_events(callback_context)
                    if _var_var_36:
                        _var_var_37 = await self.image_compactor.check_and_compact_if_needed(_var_var_36, llm_request, callback_context)
                        _var_var_38 = callback_context.state.get('_cached_git_status_section')
                        if _var_var_37 and _var_var_38:
                            if _var_var_38.was_compressed:
                                logger.info(f"Image compact completed: offloaded {_var_var_38.offloaded_image_count} images, size {_var_var_38.original_size_bytes} -> {_var_var_38.compressed_size_bytes}")
                                return __AWAITABLE__
                        else:
                            if _var_var_37 and _var_var_38:
                                if not _var_var_38.was_compressed:
                                    if _var_var_38.error:
                                        if _var_var_38.error != 'No images found':
                                            logger.warning(f"Image compact triggered but failed ({_var_var_38.error}); will fall back to full-compact")
                                            _var_var_35 = True
        _var_var_39 = None
        _var_var_40 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
        if _var_var_39 <= 0:
            logger.debug('Token count is 0, skipping compression checks')
        else:
            _var_var_41 = self._calculate_usage_ratio(_var_var_39)
            callback_context.state['_context_usage_ratio'] = _var_var_41
            self._initialize_token_budget_state(callback_context, _var_var_41)
            _var_var_42 = False
            if self.micro_compact_enabled:
                if self.model_config:
                    _var_var_16 = self.model_config.micro_compact_threshold(self.compression_config.micro_compact_warning_buffer)
                    _var_var_43 = self._is_manager_cache_miss_triggered(callback_context, _var_var_39)
                    logger.debug(f"Micro-Compact check: tokens={_var_var_39:,}, threshold={_var_var_16:,}, trigger={_var_var_39 > _var_var_16}, manager_cache_miss_triggered={_var_var_43}")
                    if _var_var_39 > _var_var_16 or _var_var_43:
                        _var_var_42 = None
                        if _var_var_43 and _var_var_42:
                            callback_context.state[STATE_LAST_CACHE_MISS_TRIGGER_TIMESTAMP_KEY] = time.time()
                        _var_var_44 = None
                        _var_var_45 = await self._pre_request_token_count_and_get_params(callback_context, llm_request, phase='post_micro_compact')
                        logger.debug(f"Micro-Compact token recount: before={_var_var_39:,}, after={_var_var_44:,}, saved={_var_var_39 - _var_var_44:,}")
                        _var_var_39 = _var_var_44
            _var_var_46 = False
            if self.async_compression_enabled:
                _var_var_46 = None
                if _var_var_46:
                    _var_var_44 = None
                    _var_var_45 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
                    logger.debug(f"Background compression applied: before={_var_var_39:,}, after={_var_var_44:,}, saved={_var_var_39 - _var_var_44:,}")
                    _var_var_39 = _var_var_44
            _var_var_47 = self._check_full_compact_needed(_var_var_39)
            if self.async_compression_enabled:
                if not _var_var_46:
                    if not _var_var_47:
                        if not _var_var_35:
                            _var_var_48 = self._calculate_async_compression_threshold()
                            if _var_var_48 > 0:
                                if _var_var_39 >= _var_var_48:
                                    if self._bg_compression_status == 'applied':
                                        logger.debug("Resetting bg status 'applied' → None")
                                        self._bg_compression_status = None
                                        self._bg_compression_result = None
                                    async with self._bg_compression_lock as _var_var_49:
                                        return __AEXIT_CLEANUP__
                                    if _var_var_49:
                                        _var_var_36 = self._validate_and_get_events(callback_context)
                                        if _var_var_36:
                                            logger.info(f"Token count {_var_var_39:,} >= async compact threshold {_var_var_48:,}, starting background compression")
        _var_var_50 = self.async_compression_enabled and self._bg_compression_status in ('compressing', 'ready')
        _var_var_51 = not _var_var_46 and _var_var_47 or _var_var_35
        if _var_var_50 and _var_var_51:
            logger.info(f"Ignoring background compression state for hard full-compact: status={self._bg_compression_status}, tokens={_var_var_39:,}")
        if _var_var_35:
            if not _var_var_47:
                logger.info(f"Forcing full-compact because image compact failed (tokens={_var_var_39:,}, below hard threshold)")
        if _var_var_51:
            log_info(f"Context compression triggered: current_tokens={_var_var_39}, micro_compact_executed={_var_var_42}")
            _var_var_36 = self._validate_and_get_events(callback_context)
            if not _var_var_36:
                logger.warning('No events available for compression, proceeding without compression')
        _var_var_52 = get_request_output_handler()
        if _var_var_52:
            _var_var_52.output_working_info('Context compressing...')
        _var_var_44 = None
        _var_var_45 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
        logger.info(f"Full-Compact completed: before={_var_var_39:,}, after={_var_var_44:,}, saved={_var_var_39 - _var_var_44:,}")
        self._last_full_compact_timestamp = time.time()
        if self.async_compression_enabled:
            if self._bg_compression_status in ('compressing', 'ready'):
                logger.info(f"Discarding stale bg compression (status={self._bg_compression_status}) after sync full-compact")
            self._bg_compression_generation += 1
            if self._bg_compression_task:
                if not self._bg_compression_task.done():
                    self._bg_compression_task.cancel()
        self._bg_compression_status = None
        self._bg_compression_result = None
        self._bg_compression_task = None
        self._bg_compression_start_time = None
        return __AEXIT_CLEANUP__
        else:
            pass
        logger.debug('PRE-REQUEST COMPRESSION COMPLETED, proceeding with LLM request')
        return await await self._execute_compression_and_update_request(_var_var_36, callback_context, llm_request, _var_var_40, _var_var_39)
        else:
            logger.debug('PRE-REQUEST DECISION: No compression needed, proceeding with LLM request')
        except Exception:
            async with self._bg_compression_lock as _var_var_14:
                logger.error(f"Pre-request compression check failed: {_var_var_14}")
            if not None:
                pass

    def _check_full_compact_needed(self, token_count):
        import time as _var_var_53
        if self._last_full_compact_timestamp is not None:
            _var_var_54 = _var_var_53.time() - self._last_full_compact_timestamp
            if _var_var_54 < self._full_compact_cooldown_seconds:
                logger.debug(f"Full-Compact cooldown active: {_var_var_54:.1f}s / {self._full_compact_cooldown_seconds}s, skipping")
                return False
        if self.model_config:
            if self._is_manager_mode:
                return self.compression_config.manager_compact_buffer
            _var_var_55 = self.compression_config.full_compact_buffer
            _var_var_56 = self.model_config.full_compact_threshold(_var_var_55)
            _var_var_57 = token_count > _var_var_56
            logger.debug(f"Full-Compact check: tokens={token_count:,}, threshold={_var_var_56:,}, compress={_var_var_57}, manager_mode={self._is_manager_mode}")
            return _var_var_57
        _var_var_58 = self.max_tokens_estimate
        return self._should_compress_by_user_formula(token_count, _var_var_58)

    def _calculate_async_compression_threshold(self):
        if self.model_config:
            _var_var_16 = self.model_config.micro_compact_threshold(self.compression_config.micro_compact_warning_buffer)
            if self._is_manager_mode:
                return self.compression_config.manager_compact_buffer
            _var_var_55 = self.compression_config.full_compact_buffer
            _var_var_56 = self.model_config.full_compact_threshold(_var_var_55)
            if _var_var_56 <= _var_var_16:
                return _var_var_16
            _var_var_59 = getattr(self.compression_config, 'async_compact_position_ratio', 0.6)
            _var_var_59 = min(max(_var_var_59, 0), 1)
            return int(_var_var_16 + (_var_var_56 - _var_var_16) * _var_var_59)
        if self.threshold > 0:
            return int(self.threshold * 0.75)
        return 0

    def _initialize_token_budget_state(self, callback_context, context_usage_ratio):
        if not self.model_config:
            pass
        else:
            pass
        if self.model_config.max_input_tokens > 0:
            return self.model_config.max_input_tokens
        _var_var_60 = self.model_config.context_window
        _var_var_61 = self.token_budget_manager.create_state(model_name=self.model_name or self.model_config.model_name, base_window=_var_var_60, prior_state=callback_context.state.get('token_budget_state'))
        _var_var_61.context_usage_ratio = context_usage_ratio
        callback_context.state['token_budget_state'] = _var_var_61.to_dict()

    async def _execute_micro_compact(self, callback_context, llm_request, token_count):
        logger.debug(f"Micro-Compact: Starting execution, token_count={token_count:,}")
        _var_var_62 = self._extract_messages_from_llm_request(llm_request)
        if not _var_var_62:
            logger.debug('Micro-Compact: No messages extracted from llm_request, skipping')
            return False
        logger.debug(f"Micro-Compact: Extracted {len(_var_var_62)} messages from llm_request")
        _var_var_63 = None
        if callback_context:
            if hasattr(callback_context, 'state'):
                _var_var_63 = callback_context.state.get('group_id')
        _var_var_64 = execute_micro_compact(messages=_var_var_62, preserve_recent=self.compression_config.micro_compact_preserve_recent, enable_persistence=self.micro_compact_persistence, group_id=_var_var_63, is_manager_mode=self._is_manager_mode)
        if _var_var_64.was_compressed:
            self._micro_compact_count += 1
            self._update_llm_request_contents(llm_request, _var_var_64.messages)
            _var_var_2 = callback_context._invocation_context.session
            _var_var_65 = []
            _var_var_66 = []
            if _var_var_2:
                if hasattr(_var_var_2, 'events'):
                    _var_var_67 = set(_var_var_64.compressed_ids)
                    self._update_session_events(_var_var_2.events, _var_var_67, _var_var_63)
                    if _var_var_64.offloaded_plan_ids:
                        self._update_submit_plan_in_session_events(_var_var_2.events, _var_var_64.offloaded_plan_ids, _var_var_64.messages)
                    _var_var_45, _var_var_65 = self._sync_user_prompts_to_session(llm_request, _var_var_2.events)
                    if _var_var_64.thinking_cleared_count > 0:
                        _var_var_45, _var_var_66 = self._sync_thinking_text_to_session(_var_var_2.events, preserve_recent_model=self.compression_config.micro_compact_preserve_recent)
                    _var_var_66 = []
            else:
                pass
            if callback_context:
                if hasattr(callback_context, 'state'):
                    _var_var_68 = callback_context.state.get('temp:_micro_compact_compressed_ids', []) or []
                    _var_var_69 = list(_var_var_68) + list(_var_var_64.compressed_ids)
                    callback_context.state['temp:_micro_compact_compressed_ids'] = _var_var_69
                    if _var_var_65:
                        _var_var_70 = callback_context.state.get('temp:_micro_compact_user_event_ids', []) or []
                        callback_context.state['temp:_micro_compact_user_event_ids'] = list(_var_var_70) + list(_var_var_65)
                    if _var_var_64.offloaded_plan_ids:
                        _var_var_71 = callback_context.state.get('temp:_micro_compact_offloaded_plan_ids', []) or []
                        callback_context.state['temp:_micro_compact_offloaded_plan_ids'] = list(_var_var_71) + list(_var_var_64.offloaded_plan_ids)
                    if _var_var_64.skill_names:
                        _var_var_72 = callback_context.state.get('temp:_micro_compact_skill_names', {}) or {}
                        _var_var_73 = dict(_var_var_72)
                        _var_var_73.update(_var_var_64.skill_names)
                        callback_context.state['temp:_micro_compact_skill_names'] = _var_var_73
                    if _var_var_66:
                        _var_var_74 = callback_context.state.get('temp:_micro_compact_thinking_event_ids', []) or []
                        callback_context.state['temp:_micro_compact_thinking_event_ids'] = list(_var_var_74) + list(_var_var_66)
                    logger.info(f"Micro-Compact: Set persist marker with {len(_var_var_69)} tool IDs (new: {len(_var_var_64.compressed_ids)}), {len(callback_context.state.get('temp:_micro_compact_user_event_ids', []))} user event IDs, {len(callback_context.state.get('temp:_micro_compact_offloaded_plan_ids', []))} offloaded plan IDs, {len(callback_context.state.get('temp:_micro_compact_thinking_event_ids', []))} thinking event IDs, {len(callback_context.state.get('temp:_micro_compact_skill_names', []))} skill names for after_agent_callback")
            log_info(f"Micro-Compact executed: compressed {_var_var_64.compressed_count} tool_results, cleaned {_var_var_64.cleaned_user_prompt_count} user prompts, offloaded {len(_var_var_64.offloaded_plan_ids)} submit_plan args, cleared {_var_var_64.thinking_cleared_count} thinking blocks, user_prompt_plan_offloaded={_var_var_64.user_prompt_plan_offloaded}")
            return True
        logger.debug('Micro-Compact: No compression performed (was_compressed=False)')
        return False

    def _extract_messages_from_llm_request(self, llm_request):
        _var_var_75 = getattr(llm_request, 'contents', None) or []
        if not _var_var_75:
            logger.debug('Micro-Compact: llm_request.contents is empty')
            return []
        _var_var_62 = []
        for _var_var_76 in _var_var_75:
            if hasattr(_var_var_76, 'model_dump'):
                _var_var_62.append(_var_var_76.model_dump())
            if hasattr(_var_var_76, 'dict'):
                _var_var_62.append(_var_var_76.dict())
            if isinstance(_var_var_76, dict):
                _var_var_62.append(_var_var_76)
        logger.debug(f"Micro-Compact: Extracted {len(_var_var_62)} messages from llm_request")
        return _var_var_62

    def _update_llm_request_contents(self, llm_request, new_messages):
        from google.genai.types import Part
        _var_var_75 = getattr(llm_request, 'contents', None) or []
        if not _var_var_75:
            pass
        else:
            pass
        for _var_var_78, (_var_var_79, _var_var_80) in enumerate(zip(_var_var_75, new_messages)):
            if not hasattr(_var_var_79, 'parts'):
                pass
        _var_var_81 = _var_var_80.get('parts')
        if not isinstance(_var_var_81, list):
            pass
        _var_var_82 = list(_var_var_79.parts)
        if len(_var_var_82) == len(_var_var_81):
            for _var_var_83, (_var_var_84, _var_var_85) in enumerate(zip(_var_var_82, _var_var_81)):
                if not isinstance(_var_var_85, dict):
                    pass
            if 'text' in _var_var_85:
                if hasattr(_var_var_84, 'text'):
                    _var_var_86 = _var_var_85.get('text', '')
                    if _var_var_84.text != _var_var_86:
                        _var_var_84.text = _var_var_86
                        logger.debug(f"Updated text at index {_var_var_78},{_var_var_83}")
            if 'function_response' in _var_var_85:
                if _var_var_85.get('function_response'):
                    _var_var_87 = _var_var_85['function_response']
                    if isinstance(_var_var_87, dict):
                        _var_var_88 = _var_var_87.get('response', {})
                        if isinstance(_var_var_88, dict):
                            return _var_var_88.get('result', '')
                        _var_var_89 = ''
                        if hasattr(_var_var_84, 'function_response'):
                            if _var_var_84.function_response:
                                if isinstance(_var_var_84.function_response.response, dict):
                                    _var_var_84.function_response.response['result'] = _var_var_89
                                    logger.debug(f"Updated function_response result at index {_var_var_78},{_var_var_83}")
            if 'function_call' in _var_var_85:
                if _var_var_85.get('function_call'):
                    _var_var_90 = _var_var_85['function_call']
                    if isinstance(_var_var_90, dict):
                        _var_var_91 = _var_var_90.get('args', {})
                        if hasattr(_var_var_84, 'function_call'):
                            if _var_var_84.function_call:
                                if hasattr(_var_var_84.function_call, 'args'):
                                    if isinstance(_var_var_91, dict):
                                        if isinstance(_var_var_84.function_call.args, dict):
                                            for _var_var_92, _var_var_15 in _var_var_91.items():
                                                if _var_var_92 in _var_var_84.function_call.args:
                                                    if _var_var_84.function_call.args[_var_var_92] != _var_var_15:
                                                        _var_var_84.function_call.args[_var_var_92] = _var_var_15
                                                        logger.debug(f"Updated function_call.args[{_var_var_92}] at index {_var_var_78},{_var_var_83}")
        _var_var_93 = getattr(_var_var_79, 'role', None)
        if _var_var_93 != 'user':
            logger.warning(f"Parts count mismatch for non-user message {_var_var_78} (role={_var_var_93}): old={len(_var_var_82)}, new={len(_var_var_81)}")
        _var_var_94 = []
        _var_var_95 = len(_var_var_82)
        _var_var_96 = []
        for _var_var_84 in _var_var_82:
            _var_var_97 = hasattr(_var_var_84, 'text') and isinstance(_var_var_84.text, str) and _var_var_84.text
            if not _var_var_97:
                _var_var_96.append(_var_var_84)
        _var_var_98 = 0
        for _var_var_85 in _var_var_81:
            if isinstance(_var_var_85, dict):
                if 'text' in _var_var_85:
                    if isinstance(_var_var_85.get('text'), str):
                        pass
            _var_var_99 = _var_var_85.get('text') or isinstance(_var_var_85, str) and _var_var_85
            if _var_var_99:
                if isinstance(_var_var_85, dict):
                    return _var_var_85.get('text', '')
                _var_var_86 = _var_var_85
                _var_var_94.append(Part(text=_var_var_86))
            if _var_var_98 < len(_var_var_96):
                _var_var_84 = _var_var_96[_var_var_98]
                if isinstance(_var_var_85, dict):
                    if 'function_response' in _var_var_85:
                        _var_var_87 = _var_var_85.get('function_response', {})
                        if isinstance(_var_var_87, dict):
                            _var_var_88 = _var_var_87.get('response', {})
                            if isinstance(_var_var_88, dict):
                                return _var_var_88.get('result', '')
                            _var_var_89 = ''
                            _var_var_100 = _var_var_87.get('id', '')
                            if hasattr(_var_var_84, 'function_response'):
                                if _var_var_84.function_response:
                                    _var_var_101 = getattr(_var_var_84.function_response, 'id', '')
                                    if _var_var_101 == _var_var_100:
                                        if isinstance(_var_var_84.function_response.response, dict):
                                            _var_var_84.function_response.response['result'] = _var_var_89
                                    logger.warning(f"function_response id mismatch: old={_var_var_101}, new={_var_var_100}")
                else:
                    pass
                _var_var_94.append(_var_var_84)
                _var_var_98 += 1
            logger.warning('No more old non-text parts to match new_block')
        _var_var_79.parts.clear()
        _var_var_79.parts.extend(_var_var_94)
        logger.debug(f"Rebuilt parts for message {_var_var_78}: {_var_var_95} -> {len(_var_var_94)}")

    def _update_session_events(self, events, compressed_ids, group_id):
        _var_var_102 = 0
        for _var_var_103 in events:
            _var_var_76 = getattr(_var_var_103, 'content', None)
            if not _var_var_76:
                pass
        _var_var_104 = getattr(_var_var_76, 'parts', None)
        if not (_var_var_104 and isinstance(_var_var_104, list)):
            pass
        for _var_var_105 in _var_var_104:
            _var_var_106 = getattr(_var_var_105, 'function_response', None)
            if not _var_var_106:
                pass
        _var_var_107 = getattr(_var_var_106, 'id', None)
        if _var_var_107:
            if _var_var_107 in compressed_ids:
                _var_var_108 = getattr(_var_var_106, 'response', None)
                if _var_var_108:
                    _var_var_109 = get_placeholder_for_tool(_var_var_107, group_id)
                    if isinstance(_var_var_108, dict):
                        if _var_var_108.get('result') != _var_var_109:
                            _var_var_108['result'] = _var_var_109
                            _var_var_102 += 1
                    if hasattr(_var_var_108, 'result'):
                        if _var_var_108.result != _var_var_109:
                            _var_var_108.result = _var_var_109
                            _var_var_102 += 1
        logger.debug(f"Micro-Compact: Updated {_var_var_102} tool_results in session.events")
        return _var_var_102

    def _update_submit_plan_in_session_events(self, events, offloaded_plan_ids, processed_messages):
        if not offloaded_plan_ids:
            return 0
        _var_var_110 = {}
        for _var_var_111 in processed_messages:
            _var_var_104 = _var_var_111.get('parts') or _var_var_111.get('message') or {}.get('parts') or []
            for _var_var_105 in _var_var_104:
                if not isinstance(_var_var_105, dict):
                    pass
            _var_var_112 = _var_var_105.get('function_call')
            if _var_var_112:
                if isinstance(_var_var_112, dict):
                    _var_var_107 = _var_var_112.get('id', '')
                    _var_var_113 = _var_var_112.get('name', '')
                    if _var_var_113 == 'submit_plan':
                        if _var_var_107 in offloaded_plan_ids:
                            _var_var_114 = _var_var_112.get('args', {})
                            if isinstance(_var_var_114, dict):
                                _var_var_110[_var_var_107] = _var_var_114.get('content', '')
        _var_var_115 = 0
        for _var_var_103 in events:
            _var_var_76 = getattr(_var_var_103, 'content', None)
            if not _var_var_76:
                pass
        _var_var_104 = getattr(_var_var_76, 'parts', None)
        if not (_var_var_104 and isinstance(_var_var_104, list)):
            pass
        for _var_var_105 in _var_var_104:
            _var_var_112 = getattr(_var_var_105, 'function_call', None)
            if not _var_var_112:
                pass
        _var_var_107 = getattr(_var_var_112, 'id', None)
        _var_var_113 = getattr(_var_var_112, 'name', None)
        if _var_var_113 == 'submit_plan':
            if _var_var_107 in offloaded_plan_ids:
                if _var_var_107 in _var_var_110:
                    _var_var_114 = getattr(_var_var_112, 'args', None)
                    if _var_var_114:
                        if isinstance(_var_var_114, dict):
                            _var_var_114['content'] = _var_var_110[_var_var_107]
                        else:
                            if hasattr(_var_var_114, 'content'):
                                _var_var_114.content = _var_var_110[_var_var_107]
                        _var_var_115 += 1
                        logger.debug(f"Updated submit_plan args in session.events: {_var_var_107}")
        logger.debug(f"Micro-Compact: Updated {_var_var_115} submit_plan args in session.events")
        return _var_var_115

    def _is_real_user_content(self, content):
        if getattr(content, 'role', None) != 'user':
            return False
        _var_var_104 = getattr(content, 'parts', None)
        if not _var_var_104:
            return False
        _var_var_116 = False
        for _var_var_105 in _var_var_104:
            if hasattr(_var_var_105, 'text'):
                if _var_var_105.text:
                    _var_var_116 = True
            if hasattr(_var_var_105, 'function_response'):
                if _var_var_105.function_response:
                    return False
        return _var_var_116

    def _is_real_user_event(self, event):
        _var_var_76 = getattr(event, 'content', None)
        if not _var_var_76:
            return False
        return self._is_real_user_content(_var_var_76)

    def _sync_user_prompts_to_session(self, llm_request, events):
        _var_var_75 = getattr(llm_request, 'contents', None) or []
        if not _var_var_75:
            return (0, [])
        _var_var_115 = 0
        _var_var_117 = []
        _var_var_118 = 0
        for _var_var_103 in events:
            _var_var_119 = getattr(_var_var_103, 'content', None)
            if not _var_var_119:
                pass
        _var_var_120 = getattr(_var_var_119, 'parts', None)
        if not _var_var_120:
            pass
        _var_var_121 = _var_var_120[0]
        if not hasattr(_var_var_121, 'text') or _var_var_121.text == '':
            pass
        _var_var_122 = getattr(_var_var_119, 'role', None)
        if not _var_var_122:
            pass
        if _var_var_118 >= len(_var_var_75):
            pass
        else:
            _var_var_123 = _var_var_75[_var_var_118]
            _var_var_118 += 1
            if _var_var_122 != 'user':
                pass
            for _var_var_124 in _var_var_120:
                if _var_var_124:
                    pass
                _var_var_125 = getattr(_var_var_123, 'role', None)
                if _var_var_125 != 'user':
                    logger.warning(f"Role mismatch at content_idx {_var_var_118 - 1}: llm={_var_var_125}, event={_var_var_122}")
                _var_var_126 = list(getattr(_var_var_123, 'parts', None) or [])
                _var_var_127 = getattr(_var_var_103, 'id', None)
                if len(_var_var_126) != len(_var_var_120):
                    _var_var_119.parts.clear()
                    _var_var_119.parts.extend(_var_var_126)
                    _var_var_115 += 1
                    if _var_var_127:
                        _var_var_117.append(_var_var_127)
                _var_var_128 = False
                for _var_var_129, _var_var_130 in zip(_var_var_126, _var_var_120):
                    _var_var_131 = getattr(_var_var_129, 'text', None)
                    _var_var_132 = getattr(_var_var_130, 'text', None)
                    if _var_var_131 is not None:
                        if _var_var_132 is not None:
                            if _var_var_131 != _var_var_132:
                                _var_var_130.text = _var_var_131
                                _var_var_128 = True
                if _var_var_128:
                    _var_var_115 += 1
                    if _var_var_127:
                        _var_var_117.append(_var_var_127)
            if _var_var_115 > 0:
                logger.debug(f"Micro-Compact: Synced {_var_var_115} user prompt changes to session.events")
            return (_var_var_115, _var_var_117)

    def _sync_thinking_text_to_session(self, events, preserve_recent_model):
        def _part_is_thinking(part):
            if isinstance(part, dict):
                return bool(part.get('thought'))
            return bool(getattr(part, 'thought', False))
        _var_var_134 = _part_is_thinking
        def _part_text(part):
            if isinstance(part, dict):
                return part.get('text')
            return getattr(part, 'text', None)
        _var_var_135 = _part_text
        def _set_part_text(part, text):
            if isinstance(part, dict):
                part['text'] = text
            else:
                part.text = text
        _var_var_136 = _set_part_text
        for _var_var_137 in enumerate(events):
            if len(_var_var_137) <= preserve_recent_model:
                return (0, [])
            if preserve_recent_model > 0:
                return set(_var_var_137[-preserve_recent_model:])
            _var_var_138 = set()
            _var_var_139 = 0
            _var_var_117 = []
            for _var_var_140 in _var_var_137:
                if _var_var_140 in _var_var_138:
                    pass
                _var_var_103 = events[_var_var_140]
                _var_var_76 = getattr(_var_var_103, 'content', None)
                if not _var_var_76:
                    pass
            _var_var_104 = getattr(_var_var_76, 'parts', None)
            if not _var_var_104:
                pass
        _var_var_141 = 0
        _var_var_142 = False
        for _var_var_105 in _var_var_104:
            if _var_var_134(_var_var_105):
                _var_var_141 += 1
            _var_var_143 = _var_var_135(_var_var_105)
            if _var_var_134(_var_var_105) and _var_var_143:
                if _var_var_143 != PLACEHOLDER_THINKING:
                    _var_var_136(_var_var_105, PLACEHOLDER_THINKING)
                    _var_var_139 += 1
                    _var_var_142 = True
        if _var_var_142:
            _var_var_127 = getattr(_var_var_103, 'id', None)
            if _var_var_127:
                _var_var_117.append(_var_var_127)
            logger.debug(f"Micro-Compact: Cleared thinking text in session event {_var_var_127 or '<no-id>'} with {_var_var_141} thinking parts")
        if _var_var_141 > 0:
            _var_var_127 = getattr(_var_var_103, 'id', None)
            logger.debug(f"Micro-Compact: Session event {_var_var_127 or '<no-id>'} has {_var_var_141} thinking parts but no text required clearing")
        if _var_var_139 > 0:
            logger.debug(f"Micro-Compact: Synced {_var_var_139} thinking text clears to session.events ({len(_var_var_117)} events)")
            return list
        logger.debug('Micro-Compact: No thinking text cleared in session.events during sync')
        return (_var_var_139, _var_var_117)

    def _validate_and_get_events(self, callback_context):
        if not callback_context._invocation_context:
            logger.warning('❌ No invocation context available')
        else:
            pass
        _var_var_2 = callback_context._invocation_context.session
        if not (_var_var_2 and _var_var_2.events):
            logger.warning('❌ No session or events available')
        else:
            _var_var_36 = _var_var_2.events
            logger.debug(f"📊 Processing {len(_var_var_36)} events for pre-request token check")
        return _var_var_36

    def _extract_token_usage_from_events(self, events):
        logger.debug(f"Extracting cumulative token usage from {len(events)} events")
        _var_var_144 = 0
        _var_var_145 = 0
        _var_var_146 = 0
        _var_var_147 = 0
        _var_var_148 = 0
        for _var_var_78, _var_var_103 in enumerate(events):
            if hasattr(_var_var_103, 'usage_metadata'):
                if _var_var_103.usage_metadata:
                    _var_var_149 = _var_var_103.usage_metadata.prompt_token_count or 0
                    _var_var_150 = _var_var_103.usage_metadata.candidates_token_count or 0
                    _var_var_144 += _var_var_149
                    _var_var_145 += _var_var_150
                    _var_var_151 = 0
                    _var_var_152 = 0
                    if hasattr(_var_var_103, 'custom_metadata'):
                        if _var_var_103.custom_metadata:
                            _var_var_151 = _var_var_103.custom_metadata.get('cache_creation_input_tokens', 0) or 0
                            _var_var_152 = _var_var_103.custom_metadata.get('cache_read_input_tokens', 0) or 0
                            _var_var_146 += _var_var_151
                            _var_var_147 += _var_var_152
                    _var_var_148 += 1
                    logger.debug(f"Event[{_var_var_78}]: prompt={_var_var_149}, output={_var_var_150}, cache_creation={_var_var_151}, cache_read={_var_var_152}")
        _var_var_153 = _var_var_144 + _var_var_145 + _var_var_146 + _var_var_147
        if _var_var_153 == 0:
            logger.debug('No token usage found in any events')
            return (0, 0)
        _var_var_154 = self._calculate_usage_ratio(_var_var_153)
        logger.debug('🔍 CUMULATIVE TOKEN CALCULATION:')
        logger.debug(f"  📊 Events processed: {len(events)} (with usage: {_var_var_148})")
        logger.debug(f"  📈 Total prompt tokens: {_var_var_144:,}")
        logger.debug(f"  📝 Total output tokens: {_var_var_145:,}")
        logger.debug(f"  💾 Total cache creation tokens: {_var_var_146:,}")
        logger.debug(f"  🔄 Total cache read tokens: {_var_var_147:,}")
        logger.debug(f"  🎯 Total tokens: {_var_var_153:,}")
        logger.debug(f"  📏 Usage ratio: {_var_var_154:.4f} ({_var_var_154:.2%})")
        return (_var_var_153, _var_var_154)

    def _extract_token_from_single_event(self, event, actual_index):
        _var_var_155 = self._extract_basic_token_count(event)
        _var_var_156 = self._extract_cache_tokens_from_event(event)
        if _var_var_155 <= 0:
            if _var_var_156 <= 0:
                pass
        else:
            _var_var_153 = _var_var_155 + _var_var_156
            _var_var_154 = self._calculate_usage_ratio(_var_var_153)
            self._log_token_extraction_success(actual_index, _var_var_155, _var_var_156, _var_var_153, _var_var_154)
            if _var_var_155 == 0:
                if _var_var_156 > 0:
                    logger.debug(f"🔥 CACHE-DOMINATED SCENARIO: prompt_tokens=0, cache_tokens={_var_var_156:,} (Claude Prompt Caching)")
        return (_var_var_153, _var_var_154)

    def _extract_cache_tokens_from_event(self, event):
        _var_var_156 = 0
        if hasattr(event, 'custom_metadata'):
            if event.custom_metadata:
                _var_var_156 += event.custom_metadata.get('cache_creation_input_tokens', 0) or 0
                _var_var_156 += event.custom_metadata.get('cache_read_input_tokens', 0) or 0
        return _var_var_156

    def _log_token_extraction_success(self, actual_index, base_tokens, cache_tokens, total_tokens, usage_ratio):
        logger.debug('🔍 TOKEN EXTRACTION SUCCESS:')
        logger.debug(f"  📍 Found at event[{actual_index}] (scanning backward)")
        logger.debug(f"  📊 Base cumulative tokens: {base_tokens:,}")
        logger.debug(f"  💾 Cache tokens: {cache_tokens:,}")
        logger.debug(f"  🎯 Total tokens: {total_tokens:,}")
        logger.debug(f"  📏 Usage ratio: {usage_ratio:.4f} ({usage_ratio:.2%})")
        logger.debug('  ✅ This should be MUCH higher than the previous ~3% error!')

    def _extract_agent_context(self, callback_context):
        _var_var_157 = callback_context._invocation_context.agent
        if hasattr(_var_var_157, 'instruction'):
            return getattr(_var_var_157, 'instruction', None)
        _var_var_158 = None
        _var_var_159 = self._extract_tools_from_callback_context(callback_context)
        return (_var_var_158, _var_var_159)

    def _extract_single_tool(self, tool, index):
        try:
            if hasattr(tool, 'to_dict'):
                _var_var_160 = tool.to_dict()
                logger.debug(f"  ✅ Tool {index}: {getattr(tool, 'name', 'unnamed')} -> to_dict() success")
                return _var_var_160
            if hasattr(tool, '__dict__'):
                _var_var_160 = {'name': getattr(tool, 'name', f"tool_{index}"), 'description': getattr(tool, 'description', '')}
                if hasattr(tool, 'input_schema'):
                    _var_var_160['input_schema'] = getattr(tool, 'input_schema', None)
                logger.debug(f"  ⚠️ Tool {index}: {getattr(tool, 'name', 'unnamed')} -> fallback extraction")
                return _var_var_160
            if isinstance(tool, dict):
                logger.debug(f"  ✅ Tool {index}: dict format already")
                return tool
            logger.warning(f"  ❌ Tool {index}: {type(tool)} - cannot extract")
            return
        except Exception:
            logger.warning(f"  ❌ Tool {index} extraction failed: {_var_var_14}")
            return

    def _log_api_token_success(self, total_token_count, usage_ratio):
        logger.debug('🔍 API TOKEN CALCULATION SUCCESS:')
        logger.debug('  📡 API call completed with COMPLETE context')
        logger.debug(f"  📊 Total tokens from API: {total_token_count:,}")
        logger.debug(f"  📏 Usage ratio: {usage_ratio:.4f} ({usage_ratio:.2%})")
        logger.debug('  ✅ Includes system prompt + tools + messages (should be much higher than ~3%)')

    def _validate_compression_effectiveness(self, original_events, safe_boundary, original_token_count, compressed_token_count):
        _var_var_161 = len(original_events)
        _var_var_162 = 1
        _var_var_163 = _var_var_161 - safe_boundary - 1
        _var_var_164 = _var_var_162 + _var_var_163
        _var_var_165 = _var_var_161 - _var_var_164
        if _var_var_165 < self.min_net_event_reduction:
            logger.warning(f"Compression ineffective: net event reduction {_var_var_165} < {self.min_net_event_reduction}")
            return False
        if original_token_count > 0:
            if compressed_token_count > 0:
                _var_var_166 = (original_token_count - compressed_token_count) / original_token_count
                if _var_var_166 < self.min_token_reduction_ratio:
                    logger.warning(f"Compression ineffective: token reduction {_var_var_166:.2%} < {self.min_token_reduction_ratio:.2%}")
                    return False
                logger.debug(f"Token reduction: {original_token_count} -> {compressed_token_count} ({_var_var_166:.2%})")
        else:
            logger.debug('Token reduction check skipped: missing token counts')
        logger.debug(f"Compression effectiveness validated: {_var_var_165} event reduction, {_var_var_161} -> {_var_var_164} events")
        return True

    def _calculate_boundary_limits(self, total_events):
        _var_var_167 = self.min_preserve_events
        _var_var_168 = total_events - _var_var_167 - 1
        if _var_var_168 < 0:
            return (-1, -1)
        return (_var_var_168, _var_var_167)

    def _build_function_call_index(self, events):
        _var_var_169 = {}
        _var_var_170 = {}
        for _var_var_140, _var_var_103 in enumerate(events):
            try:
                for _var_var_171 in _var_var_103.get_function_calls():
                    _var_var_169[_var_var_171.id] = _var_var_140
                for _var_var_172 in _var_var_103.get_function_responses():
                    _var_var_170[_var_var_172.id] = _var_var_140
            except Exception:
                self._extract_function_calls_fallback(_var_var_103, _var_var_140, _var_var_169, _var_var_170)
        return (_var_var_169, _var_var_170)

    def _extract_function_calls_fallback(self, event, idx, call_positions, response_positions):
        if hasattr(event, 'content'):
            if not (event.content and hasattr(event.content, 'parts')):
                pass
        else:
            for _var_var_105 in event.content.parts:
                if hasattr(_var_var_105, 'function_call'):
                    if _var_var_105.function_call:
                        if hasattr(_var_var_105.function_call, 'id'):
                            _var_var_173 = _var_var_105.function_call.id
                            call_positions[_var_var_173] = idx
                if hasattr(_var_var_105, 'function_response'):
                    if _var_var_105.function_response:
                        if hasattr(_var_var_105.function_response, 'id'):
                            _var_var_174 = _var_var_105.function_response.id
                            response_positions[_var_var_174] = idx
            return

    def _validate_final_boundary(self, proposed_boundary, total_events, effective_min_preserve):
        if proposed_boundary < 0:
            return -1
        _var_var_175 = self.min_net_event_reduction
        _var_var_176 = proposed_boundary + 1
        _var_var_165 = _var_var_176 - 1
        if _var_var_165 < _var_var_175:
            return -1
        _var_var_163 = total_events - proposed_boundary - 1
        if _var_var_163 < effective_min_preserve:
            return -1
        return proposed_boundary

    def _extract_basic_token_count(self, event):
        if not (hasattr(event, 'usage_metadata') and event.usage_metadata):
            return 0
        else:
            _var_var_149 = event.usage_metadata.prompt_token_count or 0
            _var_var_150 = event.usage_metadata.candidates_token_count or 0
        return _var_var_149 + _var_var_150

    def _calculate_usage_ratio(self, total_tokens):
        if self.model_config:
            if self.model_config.max_input_tokens > 0:
                _var_var_58 = 0
        else:
            _var_var_58 = self.max_tokens_estimate
        _var_var_9 = self.context_limit - _var_var_58
        if _var_var_9 <= 0:
            logger.error(f"Invalid effective context window: {_var_var_9}")
            return 1
        _var_var_154 = total_tokens / _var_var_9
        logger.debug(f"Usage ratio calculation: {total_tokens}/{_var_var_9} = {_var_var_154:.4f}")
        return _var_var_154

    def _check_event_actions(self, event):
        try:
            if not (hasattr(event, 'actions') and event.actions):
                return False
            if not (hasattr(event.actions, 'state_delta') and event.actions.state_delta):
                return False
            return event.actions.state_delta.get('is_compressed_summary', False)
        except Exception:
            return False

    def _find_last_summary_index(self, events):
        for _var_var_140 in range(len(events) - 1, -1, -1):
            if self._check_event_actions(events[_var_var_140]):
                pass
            else:
                pass
        return -1

    def _validate_and_adjust_boundary(self, events, proposed_boundary):
        _var_var_177 = len(events)
        _var_var_168 = _var_var_177 - self.min_preserve_events - 1
        if proposed_boundary > _var_var_168:
            _var_var_178 = _var_var_168
            logger.debug(f"Boundary adjusted for preservation: {proposed_boundary} -> {_var_var_178}")
            proposed_boundary = _var_var_178
        _var_var_169, _var_var_170 = self._build_function_call_index(events)
        for _var_var_173 in _var_var_169:
            _var_var_179 = _var_var_169[_var_var_173]
            if _var_var_173 in _var_var_170:
                _var_var_180 = _var_var_170[_var_var_173]
                if _var_var_179 <= proposed_boundary != _var_var_180 <= proposed_boundary:
                    logger.warning(f"Tool call pair {_var_var_173} spans boundary: call at {_var_var_179}, response at {_var_var_180}")
                    if _var_var_179 <= proposed_boundary:
                        proposed_boundary = _var_var_179 - 1
                        logger.debug(f"Boundary adjusted to avoid splitting tool pair: -> {proposed_boundary}")
        _var_var_176 = proposed_boundary + 1
        _var_var_162 = 1
        _var_var_165 = _var_var_176 - _var_var_162
        if _var_var_165 < self.min_net_event_reduction:
            logger.debug(f"Compression skipped: net reduction too small ({_var_var_165} < {self.min_net_event_reduction})")
            return -1
        _var_var_163 = _var_var_177 - proposed_boundary - 1
        if _var_var_163 < self.min_preserve_events:
            logger.warning(f"Final boundary check failed: only {_var_var_163} events would be preserved")
            return -1
        return proposed_boundary

    def _event_has_function_calls(self, event):
        if hasattr(event, 'content'):
            if not (event.content and hasattr(event.content, 'parts')):
                pass
            return False
        else:
            for _var_var_105 in event.content.parts:
                if not (hasattr(_var_var_105, 'function_call') and _var_var_105.function_call):
                    if hasattr(_var_var_105, 'function_response'):
                        if _var_var_105.function_response:
                            return True
                else:
                    pass
            return False

    def _messages_from_last_content(self, llm_request):
        _var_var_75 = getattr(llm_request, 'contents', None) or []
        if not _var_var_75:
            return []
        for _var_var_181 in reversed(_var_var_75):
            if hasattr(_var_var_181, 'role'):
                if hasattr(_var_var_181, 'parts'):
                    list
                    return _var_var_181.parts()
        return self._convert_contents_to_messages([_var_var_75[-1]])

    async def _pre_token_count_non_gpt(self, identical_params):
        _var_var_64 = None
        _var_var_39 = _var_var_64.get('tokenCount', 0)
        logger.debug(f"✅ PRE-REQUEST TOKEN COUNT: {_var_var_39:,} tokens")
        return _var_var_39

    def _get_tpm_from_config(self):
        try:
            _var_var_182 = self.context_limit
            if self.model_config:
                logger.debug(f"📋 TPM from model config (via context_limit): {_var_var_182:,}")
            else:
                logger.debug(f"📋 TPM from compression config: {_var_var_182:,}")
            logger.debug('🔧 CompressionCallback TPM DEBUG:')
            logger.debug(f"  model_name: {self.model_name}")
            logger.debug(f"  model_config: {self.model_config}")
            if self.model_config:
                logger.debug(f"  model_config.context_window: {self.model_config.context_window}")
            logger.debug(f"  self.context_limit: {self.context_limit}")
            logger.debug(f"  final tpm: {_var_var_182}")
            return _var_var_182
        except Exception:
            logger.error(f"❌ Failed to get TPM from config: {_var_var_14}")
            return self.context_limit

    def _should_compress_by_user_formula(self, current_tokens, max_output_tokens):
        _var_var_182 = self._get_tpm_from_config()
        if self.model_config:
            _var_var_183 = self.model_config.compression_threshold_ratio
        else:
            _var_var_183 = 0.85
        _var_var_184 = _var_var_182 - max_output_tokens
        _var_var_185 = int(_var_var_184 * _var_var_183)
        _var_var_186 = current_tokens > _var_var_185
        logger.debug('🧮 USER FORMULA COMPRESSION CHECK:')
        logger.debug(f"  📊 Current tokens: {current_tokens:,}")
        logger.debug(f"  🏗️ TPM (context_limit): {_var_var_182:,}")
        logger.debug(f"  🎯 Output reservation: {max_output_tokens:,}")
        logger.debug(f"  ⚡ Available capacity: {_var_var_184:,}")
        logger.debug(f"  📐 Threshold ratio: {_var_var_183}")
        logger.debug(f"  🚪 Threshold: {_var_var_185:,}")
        logger.debug(f"  ⚖️ Formula check: {current_tokens:,} > {_var_var_185:,} = {_var_var_186}")
        return _var_var_186

    async def _pre_request_token_count_and_get_params(self, callback_context, llm_request, phase):
        try:
            with start_as_current_span('compression.pre_request_token_count', tracer_name=__name__, attributes={'compression.phase': phase}):
                with start_as_current_span('compression.extract_request_params', tracer_name=__name__):
                    _var_var_187 = None
                    return await self._extract_identical_llm_request_params(callback_context, llm_request)
                _var_var_39 = None
                _var_var_188 = _var_var_187.get('model') or 'unknown'
                logger.debug(f"✅ Unified API token count for {_var_var_188}: {_var_var_39:,} tokens")
                return await self._pre_token_count_non_gpt(_var_var_187)
        if not (_var_var_39, _var_var_187):
            pass
        except Exception:
            logger.warning(f"❌ PRE-REQUEST token count failed: {_var_var_14}")
            logger.warning('🔄 Trying fallback: checking last event usage data')
            _var_var_189 = self._get_tokens_from_last_event_usage(callback_context)
            if _var_var_189 > 0:
                logger.debug(f"✅ FALLBACK: Found {_var_var_189:,} tokens from last event usage")
                _var_var_190 = None
                return await self._extract_identical_llm_request_params(callback_context, llm_request)
                return (_var_var_189, {})
            logger.warning('⚠️ No usage data available, proceeding without compression')

    async def _pre_request_token_count_with_identical_params(self, callback_context, llm_request):
        logger.debug('📡 PRE-REQUEST: Building identical request parameters for token count')
        try:
            _var_var_187 = None
            logger.debug('📡 PRE-REQUEST TOKEN COUNT with identical params:')
            logger.debug(f"  Model: {_var_var_187['model']}")
            logger.debug(f"  Messages: {len(_var_var_187['messages'])}")
            if _var_var_187['system']:
                return '✅'
            else:
                pass
            logger.debug(f"  System: {'❌'}")
            logger.debug(f"  Tools: {len(_var_var_187.get('tools', []))}")
            if _var_var_187.get('thinking'):
                return '✅'
            else:
                pass
            logger.debug(f"  Thinking: {'❌'}")
            _var_var_64 = None
            _var_var_39 = _var_var_64.get('tokenCount', 0)
            logger.debug(f"✅ PRE-REQUEST TOKEN COUNT: {_var_var_39:,} tokens (identical params)")
            return _var_var_39
        except Exception:
            _var_var_14 = await count_tokens_async(model=_var_var_187['model'], messages=_var_var_187['messages'], system=_var_var_187.get('system'), tools=_var_var_187.get('tools', []), thinking=_var_var_187.get('thinking'), session_id=_var_var_187.get('session_id'), conv_id=_var_var_187.get('conv_id'), react_id=_var_var_187.get('react_id'), parent_toolcall_id=_var_var_187.get('parent_toolcall_id'), micro_compact_enabled=self.micro_compact_enabled)
            logger.warning(f"❌ PRE-REQUEST token count failed: {_var_var_14}")
            logger.warning('🔄 Trying fallback: checking last event usage data')
            _var_var_189 = self._get_tokens_from_last_event_usage(callback_context)
            if _var_var_189 > 0:
                logger.debug(f"✅ FALLBACK: Found {_var_var_189:,} tokens from last event usage")
                return await self._extract_identical_llm_request_params(callback_context, llm_request)
            logger.warning('⚠️ No usage data available, proceeding without compression')
            return 0

    async def _extract_identical_llm_request_params(self, callback_context, llm_request):
        logger.debug('📋 Extracting identical LLM request parameters')
        _var_var_188 = llm_request.model
        if not _var_var_188:
            try:
                _var_var_157 = callback_context._invocation_context.agent
                _var_var_188 = getattr(_var_var_157, 'model', None) or 'claude-sonnet-4-5@20250929'
            except AttributeError:
                _var_var_188 = 'claude-sonnet-4-5@20250929'
        else:
            pass
        _var_var_158 = self._extract_system_prompt_from_agent(callback_context)
        _var_var_159 = self._extract_tools_from_llm_request(llm_request)
        _var_var_191 = self._extract_thinking_config(llm_request)
        if isinstance(_var_var_191, dict):
            _var_var_192 = _var_var_191.get('type') == 'enabled'
        else:
            _var_var_192 = False
        _var_var_62 = self._convert_llm_contents_to_messages(llm_request, callback_context, is_thinking_mode=_var_var_192)
        logger.debug(f"  Messages: {_var_var_62}")
        _var_var_193 = self._extract_session_params(callback_context)
        _var_var_40 = {'model': _var_var_188, 'system': _var_var_158, 'tools': _var_var_159, 'messages': _var_var_62, 'parent_toolcall_id': get_current_parent_tool_id(), **_var_var_193}
        if _var_var_191 is not None:
            _var_var_40['thinking'] = _var_var_191
        return _var_var_40

    def _extract_session_params(self, callback_context, prefix):
        import uuid as _var_var_194
        try:
            _var_var_195 = str(_var_var_194.uuid4())
            _var_var_2 = None
            _var_var_196 = {}
            if hasattr(callback_context, '_invocation_context'):
                _var_var_197 = callback_context._invocation_context
                _var_var_2 = getattr(_var_var_197, 'session', None)
                if _var_var_2:
                    if isinstance(getattr(_var_var_2, 'state', None), dict):
                        _var_var_196 = _var_var_2.state or {}
            _var_var_198 = None
            if _var_var_2 is not None:
                _var_var_198 = getattr(_var_var_2, 'id', None) or getattr(_var_var_2, 'session_id', None)
            _var_var_199 = _var_var_196.get('start_session_id') or _var_var_198 or _var_var_195
            _var_var_200 = _var_var_196.get('conversation_id') or _var_var_198 or _var_var_195
            _var_var_201 = f"session_{_var_var_199}"
            _var_var_202 = f"conv_{_var_var_200}"
            _var_var_203 = f"{prefix}_{_var_var_195}"
            logger.debug(f"📋 Generated session params: session={_var_var_201}, conv={_var_var_202}, react={_var_var_203}")
            return {'session_id': _var_var_201, 'conv_id': _var_var_202, 'react_id': _var_var_203}
        except Exception:
            logger.warning(f"❌ Failed to extract session params: {_var_var_14}")
            _var_var_195 = str(_var_var_194.uuid4())
            return {'session_id': f"session_{prefix}_{_var_var_195}", 'conv_id': f"conv_{prefix}_{_var_var_195}", 'react_id': f"{prefix}_{_var_var_195}"}

    def _extract_system_prompt_from_agent(self, callback_context):
        try:
            _var_var_157 = callback_context._invocation_context.agent
            _var_var_204 = getattr(_var_var_157, 'instruction', None)
            if not _var_var_204:
                logger.debug('📝 No system prompt found')
                return
        _var_var_158 = self._format_system_prompt(_var_var_204)
        logger.debug(f"📝 Extracted system prompt: {len(_var_var_158)} blocks")
        return _var_var_158
        except Exception:
            logger.warning(f"❌ Failed to extract system prompt: {_var_var_14}")
            return

    def _format_system_prompt(self, system_instruction):
        _var_var_205 = '\n\n\n<!---VERDENT_SYSTEM_SPLIT--->\n\n\n'
        _var_var_206 = system_instruction.split(_var_var_205)
        _var_var_158 = []
        for _var_var_207 in _var_var_206:
            _var_var_208 = _var_var_207.split('\n\n')
            _var_var_209 = []
            for _var_var_105 in _var_var_208:
                if 'You are an agent. Your internal name' not in _var_var_105:
                    _var_var_209.append(_var_var_105)
            if _var_var_209:
                _var_var_210 = '\n\n'.join(_var_var_209)
                _var_var_158.append({'type': 'text', 'text': _var_var_210})
        return _var_var_158

    def _extract_tools_from_callback_context(self, callback_context):
        try:
            _var_var_157 = callback_context._invocation_context.agent
            if not (hasattr(_var_var_157, 'tools') and _var_var_157.tools):
                logger.debug('🔧 No tools found in agent')
                return []
            _var_var_159 = []
            for _var_var_78, _var_var_211 in enumerate(_var_var_157.tools):
                try:
                    if hasattr(_var_var_211, 'to_dict'):
                        _var_var_160 = _var_var_211.to_dict()
                        _var_var_159.append(_var_var_160)
                        logger.debug(f"  ✅ Tool {_var_var_78}: {getattr(_var_var_211, 'name', 'unnamed')}")
                    else:
                        if isinstance(_var_var_211, dict):
                            _var_var_159.append(_var_var_211)
                            logger.debug(f"  ✅ Tool {_var_var_78}: dict format")
                        else:
                            logger.debug(f"  ❌ Tool {_var_var_78}: unsupported format {type(_var_var_211)}")
                except Exception:
                    logger.warning(f"  ❌ Tool {_var_var_78} extraction failed: {_var_var_14}")
            logger.debug(f"🔧 Extracted {len(_var_var_159)} tools for token count")
            return _var_var_159
        except Exception:
            logger.warning(f"❌ Failed to extract tools: {_var_var_14}")
            return []

    def _extract_tools_from_llm_request(self, llm_request):
        from d_jix6my.f_nkd1zml6 import function_declaration_to_tool_param
        try:
            if llm_request.config:
                if llm_request.config.tools:
                    if len(llm_request.config.tools) > 0:
                        if llm_request.config.tools[0].function_declarations:
                            _var_var_213 = []
                            for _var_var_78, _var_var_211 in enumerate(llm_request.config.tools[0].function_declarations):
                                try:
                                    _var_var_214 = function_declaration_to_tool_param(_var_var_211)
                                    _var_var_160 = dict(_var_var_214)
                                    _var_var_213.append(_var_var_160)
                                    logger.debug(f"  ✅ Tool {_var_var_78}: {_var_var_211.name}")
                                except Exception:
                                    logger.warning(f"  ❌ Tool {_var_var_78} conversion failed: {_var_var_14}")
                            logger.debug(f"🔧 Extracted {len(_var_var_213)} tools from llm_request (same as main request)")
                            return _var_var_213
            logger.debug('🔧 No tools found in llm_request.config')
            return []
        except Exception:
            logger.warning(f"❌ Failed to extract tools from llm_request: {_var_var_14}")
            return []

    def _convert_current_events_to_messages(self, callback_context):
        try:
            _var_var_2 = callback_context._invocation_context.session
            _var_var_36 = _var_var_2.events
            _var_var_215 = callback_context.state.get('content_model_mapping', [])
            logger.debug(f"📋 Got content_model_mapping from callback_context.state: {_var_var_215}")
            _var_var_216 = self.model_name
            _var_var_62 = convert_events_to_messages(_var_var_36, content_model_mapping=_var_var_215, actual_model=_var_var_216)
            logger.debug(f"  Messages: {_var_var_62}")
            logger.debug(f"📝 Converted {len(_var_var_36)} events to {len(_var_var_62)} messages")
            logger.debug(f"  Messages: {_var_var_62}")
            return _var_var_62
        except Exception:
            logger.error(f"❌ Events to messages conversion failed: {_var_var_14}")
            return []

    def _convert_llm_contents_to_messages(self, llm_request, callback_context, is_thinking_mode):
        try:
            if not (llm_request and llm_request.contents):
                logger.warning('❌ No llm_request.contents available')
                return []
            else:
                _var_var_215 = None
                _var_var_216 = llm_request.model
                if callback_context:
                    try:
                        _var_var_215 = callback_context.state.get('content_model_mapping', [])
                        logger.debug(f"📋 Got content_model_mapping from callback_context.state: {_var_var_215}")
                    except Exception:
                        logger.debug(f"Failed to get content_model_mapping from callback_context.state: {_var_var_14}")
                else:
                    pass
        _var_var_62 = self._convert_contents_to_messages(llm_request.contents, content_model_mapping=_var_var_215, actual_model=_var_var_216, is_thinking_mode=is_thinking_mode)
        logger.debug(f"📝 Converted {len(llm_request.contents)} contents to {len(_var_var_62)} messages")
        return _var_var_62
        except Exception:
            logger.error(f"❌ Contents to messages conversion failed: {_var_var_14}")
            return []

    def _convert_contents_to_messages(self, contents, content_model_mapping, actual_model, is_thinking_mode):
        _var_var_62 = []
        for _var_var_140, _var_var_76 in enumerate(contents):
            if not (hasattr(_var_var_76, 'role') and hasattr(_var_var_76, 'parts')):
                pass
            else:
                if _var_var_76.role == 'model':
                    return 'assistant'
            _var_var_217 = _var_var_76.role
            _var_var_218 = []
            for _var_var_105 in _var_var_76.parts:
                _var_var_219 = self._convert_part_to_content_block(_var_var_105, len(_var_var_218), is_thinking_mode)
                if _var_var_219:
                    _var_var_218.append(_var_var_219)
            if _var_var_218:
                _var_var_220 = {'role': _var_var_217, 'content': _var_var_218}
                if content_model_mapping:
                    return get_model_by_index(content_model_mapping, _var_var_140)
                _var_var_221 = None
                if _var_var_221 or actual_model:
                    _var_var_220['model'] = _var_var_221 or actual_model
                _var_var_62.append(_var_var_220)
        return _var_var_62

    def _convert_part_to_content_block(self, part, block_index, is_thinking_mode):
        if hasattr(part, 'code_execution_result'):
            if part.code_execution_result:
                return self._convert_code_execution_result(part.code_execution_result, block_index)
        if hasattr(part, 'executable_code'):
            if part.executable_code:
                return self._convert_executable_code(part.executable_code, block_index)
        _var_var_222 = getattr(part, 'thought_signature', None)
        if isinstance(_var_var_222, str):
            part.thought_signature = _var_var_222.encode()
        _var_var_219 = part_to_message_block(part, is_thinking_mode=is_thinking_mode)
        if _var_var_219:
            if _var_var_219.get('type') == 'text':
                if _var_var_219.get('text') == '':
                    pass
        else:
            pass
        return _var_var_219

    def _convert_code_execution_result(self, cer, block_index):
        _var_var_223 = getattr(cer, 'outcome', 'UNKNOWN')
        _var_var_224 = getattr(cer, 'output', '')
        _var_var_225 = [f"Outcome: {_var_var_223}"]
        if _var_var_224:
            _var_var_225.append(f"Output:\n{_var_var_224}")
        if hasattr(cer, 'error'):
            if cer.error:
                _var_var_225.append(f"Error: {cer.error}")
        if hasattr(cer, 'return_code'):
            _var_var_225.append(f"Return Code: {cer.return_code}")
        _var_var_226 = '\n\n'.join(_var_var_225)
        _var_var_227 = f"getattr(cer, 'tool_use_id', None) or 'toolu_code_{block_index}"
        return {'type': 'tool_result', 'tool_use_id': _var_var_227, 'content': _var_var_226}

    def _convert_executable_code(self, ec, block_index):
        return {'type': 'tool_use', 'id': f"toolu_code_{block_index}", 'name': 'code_execution', 'input': {'language': getattr(ec, 'language', 'python'), 'code': getattr(ec, 'code', '')}}

    def _convert_function_call(self, fc, block_index, thought_signature):
        _var_var_64 = {'type': 'tool_use', 'id': getattr(fc, 'id', f"toolu_func_{block_index}"), 'name': getattr(fc, 'name', ''), 'input': getattr(fc, 'args', {})}
        if thought_signature:
            if isinstance(thought_signature, bytes):
                return thought_signature.decode()
            _var_var_64['thought_signature'] = thought_signature
        return _var_var_64

    def _convert_function_response(self, fr):
        _var_var_108 = getattr(fr, 'response', '')
        if isinstance(_var_var_108, dict):
            if 'result' in _var_var_108:
                _var_var_76 = str(_var_var_108['result'])
            _var_var_76 = str(_var_var_108)
        if isinstance(_var_var_108, list):
            for _var_var_76 in _var_var_108:
                pass
            if _var_var_108 is not None:
                return str(_var_var_108)
            _var_var_76 = ''
            return {'type': 'tool_result', 'tool_use_id': getattr(fr, 'id', ''), 'content': _var_var_76}

    def _extract_thinking_config(self, llm_request):
        try:
            if llm_request:
                if hasattr(llm_request, 'config'):
                    if llm_request.config:
                        _var_var_229 = getattr(llm_request.config, 'thinking_config', None)
                        if _var_var_229:
                            _var_var_230 = getattr(_var_var_229, 'include_thoughts', False)
                            if _var_var_230:
                                _var_var_231 = getattr(_var_var_229, 'thinking_budget', 16000)
                                _var_var_64 = {'type': 'enabled', 'budget_tokens': _var_var_231}
                                logger.debug(f"🧠 Extracted thinking config from llm_request: {_var_var_64}")
                                return _var_var_64
                            logger.debug('🧠 Thinking disabled in llm_request.config')
                            return
            if hasattr(self.compressor, 'thinking'):
                if self.compressor.thinking:
                    _var_var_191 = self.compressor.thinking
                    logger.debug(f"🧠 Extracted thinking config from compressor: {_var_var_191}")
                    return _var_var_191
            logger.debug('🧠 No thinking config found')
            return
        except Exception:
            logger.warning(f"❌ Failed to extract thinking config: {_var_var_14}")
            return

    async def _execute_compression_and_update_request(self, events, callback_context, llm_request, identical_params, accurate_token_count):
        logger.debug('🗜️ Starting compression with pre-built parameters and accurate token count')
        if llm_request.contents:
            return list(llm_request.contents)
        _var_var_232 = []
        try:
            _var_var_233 = None
            if _var_var_233:
                return await self._execute_with_upgraded_model(events, _var_var_233, callback_context, llm_request, accurate_token_count)
            else:
                pass
            return await self._execute_standard_compression_flow(events, callback_context, llm_request, accurate_token_count)
        except Exception:
            _var_var_14 = await self._check_model_upgrade_if_needed(events, callback_context, llm_request)
            llm_request.contents = _var_var_232
            logger.error(f"❌ Compression execution failed, rolling back contents: {_var_var_14}")

    async def _check_model_upgrade_if_needed(self, events, callback_context, llm_request):
        try:
            _var_var_234 = None
            return self._check_model_upgrade_needed_placeholder(_var_var_234, self.compression_config.max_tokens_estimate)
        except Exception:
            _var_var_14 = await self._pre_request_token_count_with_identical_params(callback_context, llm_request)
            logger.warning(f"⚠️ Model upgrade check failed: {_var_var_14}")
            return

    async def _execute_with_upgraded_model(self, events, upgraded_model, callback_context, llm_request, accurate_token_count):
        logger.debug(f"🚀 Upgraded model compression (placeholder): {upgraded_model}")

    async def _execute_standard_compression_flow(self, events, callback_context, llm_request, accurate_token_count):
        logger.debug('🔄 Executing standard compression flow with accurate token count')
        log_info(f"Context compression started: events_count={len(events)}, token_count={accurate_token_count}")
        _var_var_22 = None
        if self._is_compression_successful(_var_var_22):
            _var_var_235 = getattr(_var_var_22, 'original_token_count', 0)
            _var_var_236 = getattr(_var_var_22, 'compressed_token_count', 0)
            if _var_var_235 > 0:
                return 1 - _var_var_236 / _var_var_235 * 100
            _var_var_237 = 0
            log_info(f"Context compression completed: original_tokens={_var_var_235}, compressed_tokens={_var_var_236}, reduction={_var_var_237:.1f}%")
            return await self._process_successful_compression(_var_var_22, events, callback_context, llm_request)
        log_info(f"Context compression failed: result_status={getattr(_var_var_22, 'status', 'unknown')}")
        self._handle_compression_failure(_var_var_22)

    async def _call_compressor_with_prebuilt_params(self, events, callback_context, llm_request, accurate_token_count):
        logger.debug('📡 Calling compression agent with llm_request.contents directly')
        if not (llm_request and llm_request.contents):
            logger.error('❌ No llm_request.contents available, compression aborted')
            raise Exception('Compression requires llm_request.contents for consistency')
        else:
            try:
                _var_var_238, _var_var_239, _var_var_240 = _resolve_selected_compression_model(callback_context, llm_request, self.compressor_fallback_model)
                self.compressor.compression_model = _var_var_238
                logger.info('selected_compression_model=%s, reason=%s, request_model=%s, block_mode=%s', _var_var_238, _var_var_239, getattr(llm_request, 'model', None), _var_var_240)
                _var_var_193 = self._extract_session_params(callback_context, prefix='compression')
                if _var_var_193:
                    _var_var_241 = _var_var_193.get('session_id', '').replace('session_', '', 1)
                    _var_var_242 = _var_var_193.get('conv_id', '').replace('conv_', '', 1)
                    if self._manager_compact_executor:
                        return '✅ exists'
                    else:
                        pass
                    logger.info(f"🔀 Full-Compact routing: _is_manager_mode={self._is_manager_mode}, _manager_compact_executor={'❌ None'}")
                    if self._is_manager_mode:
                        if self._manager_compact_executor:
                            _var_var_243, _var_var_244, _var_var_245 = _resolve_selected_compression_model(callback_context, llm_request, self.manager_compact_fallback_model)
                            self._manager_compact_executor.compression_model = _var_var_243
                            logger.info('selected_compression_model=%s, reason=%s, request_model=%s, block_mode=%s', _var_var_243, _var_var_244, getattr(llm_request, 'model', None), _var_var_245)
                            _var_var_215 = callback_context.state.get('content_model_mapping', [])
                            _var_var_2 = None
                            try:
                                _var_var_2 = callback_context._invocation_context.session
                            except (AttributeError, Exception):
                                logger.warning('Failed to extract session from callback_context')
                        logger.info(f"✅ Manager mode: routing to ManagerCompactExecutor, session={_var_var_241}, conv={_var_var_242}")
                else:
                    logger.info(f"📊 Normal mode: routing to standard ContextCompressor, session={_var_var_241}, conv={_var_var_242}")
                    self.compressor.session_id = _var_var_241
                    self.compressor.conv_id = _var_var_242
                    self.compressor.react_id_prefix = 'compression'
                    if self._is_manager_mode:
                        self.compressor.mode = 'manager'
                    _var_var_215 = callback_context.state.get('content_model_mapping', [])
                    self.compressor._init_claude_client(content_model_mapping=_var_var_215)
                    if isinstance(_var_var_215, list):
                        return len(_var_var_215)
                    else:
                        pass
                    logger.debug(f"✅ Updated compression session params: session={_var_var_241}, conv={_var_var_242}, prefix=compression, mapping_entries={'dict'}")
            except Exception:
                _var_var_14 = None
                logger.warning(f"⚠️ Failed to update compression session params: {_var_var_14}")
        _var_var_246 = llm_request.contents
        _var_var_247 = self.compressor.compression_model
        logger.debug('🔄 Compression request with:')
        logger.debug(f"  Contents: {len(_var_var_246)} (DIRECT from llm_request)")
        logger.debug(f"  Accurate tokens: {accurate_token_count:,} (REUSED from pre-request)")
        logger.debug(f"  Model: {_var_var_247}")
        logger.debug('  System: COMPRESSION_SYSTEM_PROMPT (DIFFERENT)')
        logger.debug('  Tools: None (DIFFERENT)')
        _var_var_248 = None
        _var_var_249 = None
        _var_var_250 = None
        if callback_context:
            if callback_context.state:
                _var_var_248 = callback_context.state.get('user_rule') or None
                _var_var_249 = callback_context.state.get('project_rule') or None
                _var_var_250 = callback_context.state.get('parent_rule') or None
                if _var_var_248:
                    if _var_var_248.strip():
                        return _var_var_248
                _var_var_248 = None
                if _var_var_249:
                    if _var_var_249.strip():
                        return _var_var_249
                _var_var_249 = None
                if _var_var_250:
                    if _var_var_250.strip():
                        return _var_var_250
                _var_var_250 = None
                logger.debug(f"Read rules from callback_context.state: user={bool(_var_var_248)}, project={bool(_var_var_249)}, parent={bool(_var_var_250)}")
        if not _var_var_248:
            if not _var_var_249:
                if not _var_var_250:
                    try:
                        from d_ifyrmg.f_o3me1pq4 import get_working_directory
                        _var_var_252 = Path.home() / '.verdent' / 'AGENTS.md'
                        if _var_var_252.exists():
                            _var_var_248 = _var_var_252.read_text(encoding='utf-8').strip() or None
                        _var_var_253 = get_working_directory()
                        _var_var_254 = Path(_var_var_253) / 'AGENTS.md'
                        if _var_var_254.exists():
                            _var_var_249 = _var_var_254.read_text(encoding='utf-8').strip() or None
                        _var_var_255 = Path(_var_var_253).parent / 'AGENTS.md'
                        if _var_var_255.exists():
                            _var_var_250 = _var_var_255.read_text(encoding='utf-8').strip() or None
                        logger.debug(f"Fallback: Read rules from files: user={bool(_var_var_248)}, project={bool(_var_var_249)}, parent={bool(_var_var_250)}")
                        return await self._execute_manager_compact(llm_request, accurate_token_count, _var_var_241, _var_var_242, _var_var_215, callback_context, _var_var_2)
                    except Exception:
                        logger.warning(f"Failed to read rules from fallback: {_var_var_14}")
                else:
                    pass
        else:
            if callback_context:
                if callback_context.state:
                    return callback_context.state.get('content_model_mapping', [])
        else:
            pass
        _var_var_215 = []
        _var_var_3 = None
        if self.structured_compression_enabled and callback_context:
            if callback_context.state:
                _var_var_3 = {'session_id': callback_context.state.get('conversation_id'), 'last_submitted_plan_content': callback_context.state.get('last_submitted_plan_content'), 'group_id': callback_context.state.get('group_id'), 'global_bashbackground_tmux_sessions': callback_context.state.get('global_bashbackground_tmux_sessions'), 'global_bashbackground_subprocess_sessions': callback_context.state.get('global_bashbackground_subprocess_sessions')}
                logger.debug('Structured compression enabled, passing session_state')
        _var_var_22 = None
        logger.debug(f"📋 Used accurate token count ({accurate_token_count:,}) for precise compression statistics")
        return _var_var_22

    def _is_compression_successful(self, compression_result):
        return not compression_result and compression_result.error and compression_result.was_compressed and bool(compression_result.summary_content)

    def _handle_compression_failure(self, compression_result):
        if compression_result:
            return compression_result.error
        _var_var_256 = 'Unknown compression error'
        if isinstance(_var_var_256, str):
            if 'all_blocks_failed' in _var_var_256:
                raise BlockCompressionAllFailedError(_var_var_256)
        logger.error(f"❌ Compression agent failed: {_var_var_256}")
        raise Exception(f"Compression agent execution failed: {_var_var_256}")

    async def _execute_manager_compact(self, llm_request, accurate_token_count, session_id, conv_id, content_model_mapping, callback_context, session):
        from d_k81eg9.f_ix5s8c06 import CompressionResult
        self._manager_compact_executor.session_id = session_id
        self._manager_compact_executor.conv_id = conv_id
        self._manager_compact_executor._init_claude_client()
        logger.debug(f"Manager Compact executing: session={session_id}, conv={conv_id}, tokens={accurate_token_count:,}")
        _var_var_3 = None
        if session:
            try:
                if hasattr(session, 'state'):
                    return session.state
                else:
                    pass
                _var_var_3 = None
            except (AttributeError, Exception):
                logger.warning(f"Failed to extract session_state: {_var_var_14}")
        else:
            pass
        _var_var_258 = None
        if _var_var_258.error:
            logger.error(f"Manager Compact failed: {_var_var_258.error}")
            return CompressionResult(compressed_messages=[], original_token_count=accurate_token_count, compressed_token_count=0, was_compressed=False, summary_content=None, error=_var_var_258.error, api_usage={'input_tokens': _var_var_258.input_tokens, 'output_tokens': _var_var_258.output_tokens, 'compression_mode': _var_var_258.compression_mode})
        logger.info(f"Manager Compact completed: tokens={accurate_token_count:,}, API usage: input={_var_var_258.input_tokens}, output={_var_var_258.output_tokens}")
        return [](compressed_messages=accurate_token_count, original_token_count=await self._count_compressed_summary_tokens(_var_var_258.summary_content, callback_context, llm_request), compressed_token_count=None, was_compressed=True, summary_content=_var_var_258.summary_content, api_usage={'input_tokens': _var_var_258.input_tokens, 'output_tokens': _var_var_258.output_tokens, 'compression_mode': _var_var_258.compression_mode})

    async def _count_compressed_summary_tokens(self, base_summary, callback_context, llm_request):
        if not base_summary:
            return 0
        _var_var_259 = self._create_temp_summary_with_context(base_summary, callback_context, use_structured_mode=self.structured_compression_enabled)
        _var_var_221 = getattr(llm_request, 'model', None) or self.model_name or getattr(self.compressor, 'compression_model', None) or self.compression_config.context_compression_model
        _var_var_62 = self._convert_contents_to_messages([_var_var_259.content], actual_model=_var_var_221)
        if not _var_var_62:
            return 0
        try:
            _var_var_64 = None
            return _var_var_64.get('tokenCount', 0) or 0
        except Exception:
            _var_var_23 = await count_tokens_async(model=_var_var_221, messages=_var_var_62, micro_compact_enabled=self.micro_compact_enabled)
            logger.warning('Failed to count compressed summary tokens: %s', _var_var_23)
            return 0

    async def _process_successful_compression(self, compression_result, original_events, callback_context, llm_request, snapshot_event_count):
        logger.debug('Processing successful compression result')
        _var_var_52 = get_request_output_handler()
        if _var_var_52:
            _var_var_52.output_working_info('Context compressed successfully.')
        _var_var_261 = self._extract_summary_content(compression_result)
        _var_var_259 = self._create_temp_summary_with_context(_var_var_261, callback_context, use_structured_mode=self.structured_compression_enabled)
        _var_var_2 = callback_context._invocation_context.session
        _var_var_262 = []
        if snapshot_event_count is not None:
            if len(_var_var_2.events) > snapshot_event_count:
                _var_var_262 = list(_var_var_2.events[snapshot_event_count:])
                logger.info(f"Async compression: preserving {len(_var_var_262)} events added after snapshot (snapshot={snapshot_event_count}, current={len(_var_var_2.events)})")
        _var_var_263 = callback_context._invocation_context.session_service
        _var_var_264 = []
        if _var_var_262:
            for _var_var_265 in _var_var_262:
                _var_var_2.events.append(_var_var_265)
            logger.info('In-memory re-mounted %d post-snapshot events (DB rows untouched; they were already persisted by the ADK pipeline before compression applied)', len(_var_var_262))
        _var_var_266 = self._detect_snapshot_split_pair(_var_var_262, snapshot_event_count)
        if _var_var_266:
            logger.warning('Async compression snapshot split a tool pair at boundary=%s; orphan tool_results will be stripped from session.events + DB by persistence-layer strip; Protection 2 acts as last-resort bottom-line at the LLM boundary', snapshot_event_count)
        _var_var_260 = await self._clear_session_events(original_events, _var_var_259, callback_context)
        if _var_var_267:
            pass
        if _var_var_260 or _var_var_267:
            for _var_var_267, _var_var_262 in _var_var_262:
                pass
            for _var_var_264 in _var_var_2.events:
                if original_events:
                    return len(original_events)
                if _var_var_262:
                    return len(_var_var_262)
                logger.info('Pre-cleanup snapshot: session=%s session.events=%d keep_ids=%d original_events=%d post_snapshot_events=%d orphan_events_dropped=%d orphan_parts_stripped=%d', getattr(_var_var_2, 'id', '<unknown>'), len(_var_var_2.events), len(_var_var_264), 0, 0, len(_var_var_260), len(_var_var_267))
                if _var_var_264:
                    try:
                        return await self._sync_database_cleanup(_var_var_2, _var_var_263, _var_var_264)
                    except Exception:
                        list
                        logger.warning('DB cleanup raised from finally guard (should be swallowed inside _sync_database_cleanup; logging just in case)', exc_info=True)
                else:
                    logger.warning('DB cleanup SKIPPED from finally: keep_ids empty (aborted before summary was safely persisted); leaving DB untouched to avoid data loss')
                    return list
                    if _var_var_264:
                        try:
                            pass
                        except Exception:
                            await self._sync_database_cleanup(_var_var_2, _var_var_263, _var_var_264)
                            logger.warning('DB cleanup raised from finally guard (should be swallowed inside _sync_database_cleanup; logging just in case)', exc_info=True)
                    logger.warning('DB cleanup SKIPPED from finally: keep_ids empty (aborted before summary was safely persisted); leaving DB untouched to avoid data loss')
                if _var_var_262:
                    for _var_var_268 in _var_var_262:
                        _var_var_268 = self._strip_orphan_tool_results(_var_var_268, split_pair_detected=_var_var_266)
                        llm_request.contents = _var_var_268
                    else:
                        self._update_llm_request_with_temp_summary(_var_var_259, llm_request)
                    self._record_compression_state(len(original_events), _var_var_261, callback_context)
                    self._update_token_budget_after_full_compact(callback_context, getattr(compression_result, 'compressed_token_count', 0))
                    _var_var_269 = callback_context.state.get('compression_info') or {}
                    _var_var_269.update({'is_compressed_summary': True, 'persisted': True, 'compression_mode': getattr(compression_result, 'api_usage', {}) or {}.get('compression_mode', 'standard')})
                    _var_var_270 = getattr(_var_var_259, 'id', None)
                    if _var_var_270:
                        _var_var_269['summary_event_id'] = _var_var_270
                    callback_context.state['compression_info'] = _var_var_269
                    callback_context.state['compression_data'] = {'summary_content': _var_var_261}
                    callback_context.state['loaded_skills'] = []
                    callback_context.state['_plugin_snapshot'] = None
                    logger.debug('Reset loaded_skills and _plugin_snapshot after full compression')
                    if self._is_manager_mode:
                        if self._manager_compact_executor:
                            _var_var_247 = self._manager_compact_executor.compression_model
                    else:
                        if self.compressor:
                            return self.compressor.compression_model
                        _var_var_247 = 'claude-sonnet-4-5'
                    _var_var_271 = add_model_mapping([], 0, _var_var_247)
                    callback_context.state['content_model_mapping'] = _var_var_271
                    logger.debug(f"Updated content_model_mapping with compression model: {_var_var_247}")
                    try:
                        _var_var_157 = callback_context._invocation_context.agent
                        if hasattr(_var_var_157, 'canonical_model'):
                            if hasattr(_var_var_157.canonical_model, 'session_state'):
                                if _var_var_157.canonical_model.session_state is not None:
                                    _var_var_157.canonical_model.session_state['content_model_mapping'] = _var_var_271
                                    logger.info(f"Synced content_model_mapping to agent.canonical_model.session_state: {_var_var_271}")
                                else:
                                    logger.warning('agent.canonical_model.session_state is None, skip sync')
                            logger.debug('agent.canonical_model has no session_state attribute, skip sync')
                    except Exception:
                        logger.warning(f"Failed to sync content_model_mapping to canonical_model: {_var_var_14}")
            return

    def _strip_orphan_events_from_session(self, session, new_events_after_snapshot):
        _var_var_260 = set()
        _var_var_267 = []
        if not new_events_after_snapshot:
            return (_var_var_260, _var_var_267)
        _var_var_272 = set()
        for _var_var_265 in session.events:
            try:
                for _var_var_171 in _var_var_265.get_function_calls():
                    _var_var_273 = getattr(_var_var_171, 'id', None)
                    if _var_var_273:
                        _var_var_272.add(_var_var_273)
            except Exception:
                _var_var_76 = getattr(_var_var_265, 'content', None)
                for _var_var_105 in getattr(_var_var_76, 'parts', None) or []:
                    _var_var_171 = getattr(_var_var_105, 'function_call', None)
                    if _var_var_171:
                        return getattr(_var_var_171, 'id', None)
                    else:
                        pass
                    _var_var_273 = None
                    if _var_var_273:
                        _var_var_272.add(_var_var_273)
            for _var_var_265 in list(new_events_after_snapshot):
                _var_var_76 = getattr(_var_var_265, 'content', None)
                _var_var_104 = getattr(_var_var_76, 'parts', None) or []
                if not _var_var_104:
                    pass
            _var_var_274 = []
            _var_var_275 = []
            for _var_var_105 in _var_var_104:
                _var_var_172 = getattr(_var_var_105, 'function_response', None)
                if _var_var_172:
                    return getattr(_var_var_172, 'id', None)
                _var_var_276 = None
                if _var_var_276:
                    if _var_var_276 not in _var_var_272:
                        _var_var_275.append(_var_var_276)
                _var_var_274.append(_var_var_105)
            if not _var_var_275:
                pass
        _var_var_277 = getattr(_var_var_265, 'id', None)
        if not _var_var_274:
            try:
                session.events.remove(_var_var_265)
            except ValueError:
                pass
        if _var_var_277:
            _var_var_260.add(_var_var_277)
        logger.warning('Dropped pure-orphan tool_result event from session.events: event_id=%s orphan_ids=%s', _var_var_277, _var_var_275)
        try:
            _var_var_217 = getattr(_var_var_76, 'role', None)
            _var_var_265.content = types.Content(role=_var_var_217, parts=_var_var_274)
        except Exception:
            _var_var_265.content.parts = _var_var_274
        _var_var_267.append(_var_var_265)
        logger.warning('Stripped %d orphan tool_result part(s) from mixed event: event_id=%s orphan_ids=%s', len(_var_var_275), _var_var_277, _var_var_275)
        return (_var_var_260, _var_var_267)

    async def _sync_database_update_event_contents(self, session, session_service, events):
        if not events:
            pass
        else:
            pass
        if not (session_service and hasattr(session_service, 'database_session_factory')):
            logger.info('DB update SKIP: no database_session_factory; %d mixed event(s) will be DB/memory inconsistent until next compression', len(events))
        else:
            try:
                from sqlalchemy import update
                from google.adk.sessions.database_session_service import StorageEvent
                async with session_service.database_session_factory() as _var_var_280:
                    _var_var_281 = []
                    _var_var_282 = []
                    for _var_var_265 in events:
                        _var_var_277 = getattr(_var_var_265, 'id', None)
                        if not (_var_var_277 and getattr(_var_var_265, 'content', None)):
                            pass
                        else:
                            try:
                                _var_var_283 = _var_var_265.content.model_dump(exclude_none=True, mode='json')
                            except Exception:
                                logger.warning('DB update SKIP event=%s: content.model_dump failed', _var_var_277, exc_info=True)
                                _var_var_281.append(_var_var_277)
                    _var_var_284 = update(StorageEvent).where(StorageEvent.id == _var_var_277).where(StorageEvent.app_name == session.app_name).where(StorageEvent.user_id == session.user_id).where(StorageEvent.session_id == session.id).values(content=_var_var_283)
                    _var_var_282.append(_var_var_277)
                logger.info('DB update OK: rewrote content for %d mixed event(s) (orphan function_response parts stripped)', len(_var_var_282))
                if _var_var_281:
                    logger.warning('DB update PARTIAL: %d event(s) failed model_dump (skipped, DB/memory may drift): %s', len(_var_var_281), _var_var_281)
                return __AEXIT_CLEANUP__
            return await _var_var_280.commit()
            except Exception:
                await _var_var_280.execute(_var_var_284)
                logger.warning('DB update FAILED (non-fatal): %d event(s); DB/memory may drift until next compression, but Protection 2 still guards the LLM boundary', len(events), exc_info=True)
            return await None

    def _detect_snapshot_split_pair(self, new_events_after_snapshot, snapshot_event_count):
        if new_events_after_snapshot:
            if snapshot_event_count is None:
                pass
            return False
        _var_var_285 = set()
        for _var_var_265 in new_events_after_snapshot:
            try:
                for _var_var_171 in _var_var_265.get_function_calls():
                    _var_var_273 = getattr(_var_var_171, 'id', None)
                    if _var_var_273:
                        _var_var_285.add(_var_var_273)
            except Exception:
                _var_var_76 = getattr(_var_var_265, 'content', None)
                _var_var_104 = getattr(_var_var_76, 'parts', None) or []
                for _var_var_105 in _var_var_104:
                    _var_var_171 = getattr(_var_var_105, 'function_call', None)
                    if _var_var_171:
                        return getattr(_var_var_171, 'id', None)
                    else:
                        pass
                    _var_var_273 = None
                    if _var_var_273:
                        _var_var_285.add(_var_var_273)
            for _var_var_265 in new_events_after_snapshot:
                try:
                    _var_var_286 = _var_var_265.get_function_responses()
                except Exception:
                    _var_var_76 = getattr(_var_var_265, 'content', None)
                    _var_var_104 = getattr(_var_var_76, 'parts', None) or []
                    for _var_var_286 in _var_var_104:
                        pass
                    return list
                for _var_var_172 in _var_var_286:
                    _var_var_276 = getattr(_var_var_172, 'id', None)
                    if _var_var_276:
                        if _var_var_276 not in _var_var_285:
                            return True
            return False

    def _strip_orphan_tool_results(self, contents, split_pair_detected):
        if not contents:
            return contents
        _var_var_272 = set()
        for _var_var_76 in contents:
            _var_var_104 = getattr(_var_var_76, 'parts', None) or []
            for _var_var_105 in _var_var_104:
                _var_var_171 = getattr(_var_var_105, 'function_call', None)
                if _var_var_171:
                    return getattr(_var_var_171, 'id', None)
                _var_var_273 = None
                if _var_var_273:
                    _var_var_272.add(_var_var_273)
        _var_var_287 = []
        _var_var_288 = []
        _var_var_289 = len(contents)
        for _var_var_76 in contents:
            _var_var_104 = getattr(_var_var_76, 'parts', None)
            if not _var_var_104:
                _var_var_287.append(_var_var_76)
        _var_var_274 = []
        for _var_var_105 in _var_var_104:
            _var_var_172 = getattr(_var_var_105, 'function_response', None)
            if _var_var_172:
                return getattr(_var_var_172, 'id', None)
            _var_var_276 = None
            if _var_var_276:
                if _var_var_276 not in _var_var_272:
                    _var_var_288.append(_var_var_276)
            _var_var_274.append(_var_var_105)
        if not _var_var_274:
            pass
        if len(_var_var_274) != len(_var_var_104):
            try:
                _var_var_217 = getattr(_var_var_76, 'role', None)
                _var_var_287.append(types.Content(role=_var_var_217, parts=_var_var_274))
            except Exception:
                _var_var_76.parts = _var_var_274
                _var_var_287.append(_var_var_76)
        if _var_var_288:
            for _var_var_290 in _var_var_288:
                logger.warning('stripped orphan tool_result: id=%s (split_pair_detected=%s)', _var_var_290, split_pair_detected)
            logger.warning('Protection 2 stripped %d orphan tool_result(s); messages %d -> %d (split_pair_detected=%s)', len(_var_var_288), _var_var_289, len(_var_var_287), split_pair_detected)
        return _var_var_287

    def _extract_summary_content(self, compression_result):
        _var_var_291 = compression_result.summary_content
        if not _var_var_291:
            raise Exception('Compression result missing summary_content')
        logger.debug(f"📝 Compression summary: {len(_var_var_291)} chars")
        return _var_var_291

    def _create_temp_summary_with_context(self, base_summary, callback_context, use_structured_mode):
        _var_var_292 = getattr(callback_context, '_invocation_context', None)
        if _var_var_292:
            return getattr(_var_var_292, 'session', None)
        _var_var_2 = None
        _var_var_293 = None
        if not use_structured_mode and _var_var_2:
            if isinstance(getattr(_var_var_2, 'state', None), dict):
                _var_var_293 = _var_var_2.state.get('last_submitted_plan')
                if _var_var_293:
                    logger.debug(f"📝 Found last_submitted_plan from state: {len(_var_var_293)} chars")
        if self._is_manager_mode:
            _var_var_294 = '<compression_context>\n**CONTEXT COMPRESSION OCCURRED** - Manager session continues from compressed context.\n\n1. Check `<todo>` for [in_progress] and [pending] tasks\n2. **EXECUTE** the IMMEDIATE ACTION in `<notes>` section\n3. Review `<channels>` for active conversations (TUI and IM channels)\n4. Do NOT re-execute [completed] tasks or ask user what to do next\n\nLANGUAGE: Use the same language as in latest user messages.\n</compression_context>\n\n' + base_summary
            logger.debug('Created Manager Compact compression_context (streamlined)')
        else:
            if use_structured_mode:
                _var_var_294 = "<compression_context>\n**CONTEXT COMPRESSION OCCURRED** - This session continues from a previous conversation that exceeded context limits. The work is NOT complete. You MUST continue executing the remaining tasks.\n\n**CRITICAL - Read then Execute:**\n1. Read 'NARRATIVE SUMMARY' to understand context (decisions, errors, technical details)\n2. **EXECUTE** the 'Current State & IMMEDIATE NEXT ACTION' section at the END of NARRATIVE SUMMARY\n3. Check 'Current TODOs' for any [pending] or [in_progress] tasks\n4. Review 'Recent User Prompts' for the user's actual requests\n5. 'Recent Tool History' shows what was ALREADY DONE - do NOT re-execute those\n\n**DO NOT** ask the user what to do next - EXECUTE the IMMEDIATE NEXT ACTION.\nLANGUAGE: Use the same language as in 'Recent User Prompts'.\n</compression_context>\n\n" + base_summary
            else:
                _var_var_294 = "<compression_context>\nThis session is being continued from a previous conversation that ran out of context.\n**CRITICAL INSTRUCTION - DO NOT ASK USER WHAT TO DO NEXT:**\n1. Read the 'IMMEDIATE NEXT ACTION' or 'Current State & Next Action' section carefully\n2. If there are pending TODOs or incomplete tasks, EXECUTE THEM IMMEDIATELY\n3. DO NOT stop to ask the user for confirmation or next steps\n4. DO NOT list 'items to confirm' or 'waiting for user' - just proceed with the work\n5. Only stop if the task is genuinely complete or you encounter a blocking error\nLANGUAGE: Identify the user's language from 'Primary Requests and Intents' section in the summary, and continue responding in that same language.\n</compression_context>\n\n" + base_summary
        _var_var_295 = []
        _var_var_295.append(types.Part(text=_var_var_294))
        _var_var_296 = None
        try:
            if _var_var_2:
                if isinstance(getattr(_var_var_2, 'state', None), dict):
                    _var_var_296 = _var_var_2.state.get('mode')
            if _var_var_296 == 'plan':
                from d_is4skz.d_t03vcd.f_8xzx227m import get_plan_mode_notification
                from d_ifyrmg.f_rlrzqywu import format_tool_names
                _var_var_299 = get_plan_mode_notification()
                _var_var_295.append(types.Part(text=_var_var_299))
                logger.debug('Injected Plan Mode system-notification into temp_summary parts')
        except Exception:
            logger.debug(f"Plan Mode injection into temp_summary parts skipped due to error: {_var_var_14}")
        if _var_var_293:
            _var_var_300 = types.Part(text='<system-notification>\n[Last Submitted Plan]\n\n' + _var_var_293 + '\n</system-notification>')
            _var_var_295.append(_var_var_300)
            logger.debug('Added last_submitted_plan as independent part')
        _var_var_259 = Event(invocation_id=callback_context._invocation_context.invocation_id, author='user', content=types.Content(role='user', parts=_var_var_295))
        _var_var_259.actions = EventActions()
        _var_var_301 = {'is_compressed_summary': True, 'loaded_skills': [], 'compression_info': {'timestamp': datetime.datetime.now().isoformat(), 'compression_method': 'standard_flow', 'base_summary_length': len(base_summary), 'full_summary_length': len(_var_var_294), 'compression_triggered_by': 'token_threshold_exceeded'}}
        if _var_var_296 is not None:
            _var_var_301['mode'] = _var_var_296
        if _var_var_2:
            if isinstance(getattr(_var_var_2, 'state', None), dict):
                for _var_var_92 in ('plan_rule', 'conversation_id', 'start_session_id'):
                    _var_var_302 = _var_var_2.state.get(_var_var_92)
                    if _var_var_302 is not None:
                        _var_var_301[_var_var_92] = _var_var_302
        _var_var_259.actions.state_delta = _var_var_301
        _var_var_259.custom_metadata = {'is_compressed_summary': True, 'compression_info': _var_var_259.actions.state_delta['compression_info']}
        logger.debug(f"📝 Created temp_summary with context and metadata: {len(_var_var_294)} chars")
        logger.debug(f"   Base summary: {len(base_summary)} chars")
        logger.debug('   Added state_delta: is_compressed_summary=True')
        return _var_var_259

    def _update_llm_request_with_temp_summary(self, temp_summary, llm_request):
        logger.debug('📝 Updating LLM request with temp_summary (with context)')
        _var_var_268 = [temp_summary.content]
        llm_request.contents = _var_var_268
        if hasattr(temp_summary.content, 'parts'):
            if temp_summary.content.parts:
                if temp_summary.content.parts[0].text:
                    return temp_summary.content.parts[0].text
                _var_var_303 = ''
                _var_var_304 = len(_var_var_303)
        _var_var_304 = 0
        logger.debug(f"📝 LLM request updated with temp_summary: {_var_var_304} chars")
        logger.debug('   Content includes context explanation + base summary')

    def _create_summary_event_from_content(self, summary_content, callback_context):
        try:
            _var_var_305 = Event(invocation_id=callback_context._invocation_context.invocation_id, author='user', content=types.Content(role='user', parts=[types.Part(text=summary_content)]))
            logger.debug(f"📝 Created summary event: {len(summary_content)} chars")
            return _var_var_305
        except Exception:
            logger.error(f"❌ Failed to create summary event: {_var_var_14}")
            _var_var_306 = Event(invocation_id='compression_fallback', author='user', content=types.Content(role='user', parts=[types.Part(text=summary_content)]))
            return _var_var_306

    async def _clear_session_events(self, original_events, summary_event, callback_context):
        logger.debug('🧹 Clearing session events')
        _var_var_2 = callback_context._invocation_context.session
        _var_var_263 = callback_context._invocation_context.session_service
        _var_var_161 = len(_var_var_2.events)
        _var_var_2.events.clear()
        if _var_var_263:
            logger.debug('📝 Persisted compression summary event to database')
            return await _var_var_263.append_event(_var_var_2, summary_event)
        _var_var_2.events.append(summary_event)
        logger.warning('⚠️ No session_service available, summary event not persisted')
        logger.debug(f"🧹 Events: {_var_var_161} → 1 (summary)")

    async def _sync_database_cleanup(self, session, session_service, keep_event_ids):
        _var_var_307 = getattr(session, 'id', '<unknown>')
        if keep_event_ids:
            return len(keep_event_ids)
        _var_var_308 = 0
        logger.info('DB cleanup ENTER: session=%s keep_ids=%d has_factory=%s', _var_var_307, _var_var_308, bool(session_service and hasattr(session_service, 'database_session_factory')))
        if not (session_service and hasattr(session_service, 'database_session_factory')):
            logger.info('DB cleanup SKIP: session=%s reason=no_database_session_factory', _var_var_307)
        else:
            if not keep_event_ids:
                logger.warning('DB cleanup SKIP: session=%s reason=keep_event_ids_empty (refusing to delete all events)', _var_var_307)
            else:
                pass
            try:
                from sqlalchemy import delete, select, func
                from google.adk.sessions.database_session_service import StorageEvent
                async with session_service.database_session_factory() as _var_var_280:
                    _var_var_312 = [StorageEvent.app_name == session.app_name, StorageEvent.user_id == session.user_id, StorageEvent.session_id == session.id]
                    _var_var_313 = select(func.count()).select_from(StorageEvent).where(*_var_var_312)
                    _var_var_314 = select(func.count()).select_from(StorageEvent).where(*_var_var_312).where(StorageEvent.id.not_in(keep_event_ids))
                    _var_var_315 = None.scalar() or 0
                    _var_var_316 = None.scalar() or 0
                    logger.info('DB cleanup BEFORE DELETE: session=%s total_rows=%d keep_ids=%d expected_delete=%d', _var_var_307, _var_var_315, _var_var_308, _var_var_316)
                    _var_var_284 = delete(StorageEvent).where(*_var_var_312).where(StorageEvent.id.not_in(keep_event_ids))
                    _var_var_64 = None
                    _var_var_317 = None.scalar() or 0
                    if _var_var_64.rowcount is not None:
                        return _var_var_64.rowcount
                    else:
                        pass
                    logger.info('DB cleanup AFTER DELETE: session=%s deleted=%d residual_rows=%d keep_ids=%d expected_delete=%d', _var_var_307, -1, _var_var_317, _var_var_308, _var_var_316)
                    return __AEXIT_CLEANUP__
                return await _var_var_280.execute(_var_var_313)
            except Exception:
                await _var_var_280.commit()
                logger.warning('DB cleanup FAILED (non-fatal): session=%s keep_ids=%d', _var_var_307, _var_var_308, exc_info=True)
            return await _var_var_280.execute(_var_var_284)

    def _record_compression_state(self, original_count, summary_content, callback_context):
        callback_context.state['compression_success'] = {'timestamp': datetime.datetime.now().isoformat(), 'original_events': original_count, 'compressed_to': 1, 'summary_length': len(summary_content), 'compression_method': 'standard_flow', 'cache_disabled': True}
        logger.debug('📊 Compression success state recorded')

    def _update_token_budget_after_full_compact(self, callback_context, compressed_token_count):
        _var_var_61 = getattr(callback_context, 'state', None)
        if not _var_var_61 is not None or compressed_token_count <= 0:
            pass
        else:
            _var_var_318 = _normalize_token_budget_state(_var_var_61.get('token_budget_state', {}))
            if not (_var_var_318 and _var_var_318.get('enabled')):
                pass
            else:
                _var_var_318['last_response_tokens'] = compressed_token_count
                _var_var_318['reminder_stage'] = 0
                _var_var_61['token_budget_state'] = _var_var_318
                logger.info('Updated token budget after full compact: last_response_tokens=%s, reminder_stage=0', compressed_token_count)

    def _check_model_upgrade_needed_placeholder(self, current_tokens, max_output_tokens):
        logger.debug('🔄 Model upgrade check (placeholder)')

    async def _handle_compression_error_by_type(self, error, events, callback_context, llm_request, retry_count):
        logger.error(f"❌ Handling compression error (attempt {retry_count}): {error}")
        _var_var_319 = str(error).lower()
        if 'all_blocks_failed' in _var_var_319:
            logger.warning('All block compression attempts failed, applying truncation fallback')
        else:
            if self._is_timeout_error(_var_var_319):
                return await self._handle_timeout_error(error, events, callback_context, llm_request, retry_count)
            if self._is_input_too_long_error(_var_var_319):
                return await self._handle_input_too_long_error(error, events, callback_context, llm_request)
            if self._is_exceed_limit_error(_var_var_319):
                return await self._handle_exceed_limit_error(error, events, callback_context, llm_request)

    def _is_timeout_error(self, error_str):
        _var_var_320 = ['timeout', 'connection', 'timed out']
        return list(_var_var_320())

    def _is_input_too_long_error(self, error_str):
        _var_var_322 = ['input too long', 'input is too long', 'request too large', 'payload too large', '413', 'too large', 'request entity too large']
        return list(_var_var_322())

    async def _handle_input_too_long_error(self, error, events, callback_context, llm_request):
        logger.warning('Input too long error, attempting image compact fallback')
        if self.image_compact_enabled:
            if self.image_compactor:
                try:
                    _var_var_64 = None
                    if _var_var_64.was_compressed:
                        if _var_var_64.offloaded_image_count > 0:
                            logger.info(f"Image compact fallback completed: offloaded {_var_var_64.offloaded_image_count} images")
                            _var_var_52 = get_request_output_handler()
                            if _var_var_52:
                                _var_var_52.output_working_info(f"Image compact fallback: {_var_var_64.offloaded_image_count} images offloaded")
                    else:
                        logger.warning('Image compact produced no offload, falling back to full-compact')
                except Exception:
                    _var_var_14 = None
                    logger.warning(f"Image compact fallback failed: {_var_var_14}, falling back to full-compact")
                return await self.image_compactor.compact_on_error_fallback(events, llm_request, callback_context, error)
        if None:
            pass
        else:
            logger.error('Image compact and full-compact both unavailable/failed, applying truncation fallback')

    async def _try_full_compact_fallback(self, events, callback_context, llm_request):
        try:
            _var_var_52 = get_request_output_handler()
            if _var_var_52:
                _var_var_52.output_working_info('Image compact failed, falling back to full-compact...')
            logger.warning('Attempting full-compact fallback after image compact failure')
            _var_var_323 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
            self._last_full_compact_timestamp = time.time()
            logger.info('Full-compact fallback completed after image compact failure')
            return True
        except Exception:
            _var_var_14 = await self._execute_standard_compression_flow(events, callback_context, llm_request, _var_var_323)
            logger.warning(f"Full-compact fallback failed: {_var_var_14}")
            return False

    def _is_exceed_limit_error(self, error_str):
        return '400' in error_str and 'exceed' in error_str

    async def _handle_timeout_error(self, error, events, callback_context, llm_request, retry_count):
        _var_var_324 = 3
        if retry_count < _var_var_324:
            _var_var_325 = [1, 2, 4][retry_count]
            logger.warning(f"⏰ Timeout error, retrying in {_var_var_325}s (attempt {retry_count + 1}/{_var_var_324})")
            _var_var_323 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
            _var_var_45 = await asyncio.sleep(_var_var_325)
            try:
                return await self._execute_standard_compression_flow(events, callback_context, llm_request, _var_var_323)
            except Exception:
                pass
            return await self._handle_compression_error_by_type(_var_var_326, events, callback_context, llm_request, retry_count + 1)
        logger.error('❌ Timeout retries exhausted, applying truncation fallback')

    async def _handle_exceed_limit_error(self, error, events, callback_context, llm_request):
        logger.error('🚫 Request exceeds limit, applying aggressive truncation fallback')

    async def _handle_other_error(self, error, events, callback_context, llm_request, retry_count):
        _var_var_327 = self.compressor.compression_model
        _var_var_328 = self._get_larger_model_name(_var_var_327)
        if _var_var_328:
            logger.debug(f"🚀 Escalating to larger model: {_var_var_327} → {_var_var_328}")
            _var_var_323 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
            return await self._execute_escalated_compression_once(events, callback_context, llm_request, _var_var_187, _var_var_323, _var_var_328)
        logger.error('❌ No larger model available, applying truncation fallback')

    async def _retry_compression_flow(self, events, callback_context, llm_request, retry_count):
        try:
            _var_var_323 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
            logger.debug(f"✅ Retry {retry_count} succeeded")
            return await self._execute_standard_compression_flow(events, callback_context, llm_request, _var_var_323)
        except Exception:
            _var_var_45, _var_var_326 = None

    async def _retry_compression_with_truncated_events(self, truncated_events, callback_context, llm_request):
        try:
            _var_var_323 = await self._pre_request_token_count_and_get_params(callback_context, llm_request)
            logger.debug('✅ Compression succeeded after truncation')
            return await self._execute_standard_compression_flow(truncated_events, callback_context, llm_request, _var_var_323)
        except Exception:
            _var_var_45, _var_var_329 = None
            logger.error(f"❌ Truncation retry failed: {_var_var_329}")

    async def _apply_fallback_handling(self, events, callback_context, llm_request):
        logger.warning('⚠️ Final fallback: proceeding without compression')
        logger.debug('📋 FALLBACK HANDLING APPLIED:')
        logger.debug(f"  📊 Original events: {len(events)}")
        logger.debug(f"  🕒 Timestamp: {datetime.datetime.now().isoformat()}")
        logger.debug('  🔄 Reason: all_compression_attempts_failed')
        logger.debug('  ⚠️ Fallback applied: True')
        logger.debug('📝 LLM request will proceed with original content')

    def _apply_truncation(self, events, retention_ratio, max_output_tokens):
        _var_var_332 = max_output_tokens or self.max_tokens_estimate
        logger.debug(f"✂️ Applying token-based truncation with {retention_ratio:.0%} retention")
        logger.debug(f"📋 Using max_output_tokens: {_var_var_332:,}")
        _var_var_333 = self._identify_conversation_pairs_for_truncation(events)
        if not _var_var_333:
            logger.debug('No conversation pairs found, using simple truncation')
            _var_var_334 = self._apply_simple_truncation(events, retention_ratio)
            _var_var_331 = len(events) - len(_var_var_334)
            _var_var_330 = enumerate(_var_var_334)()
            for _var_var_335 in enumerate(_var_var_334):
                for _var_var_336 in _var_var_335:
                    return (_var_var_335, _var_var_336)
            return self._truncate_by_token_target(events, _var_var_333, retention_ratio, max_output_tokens=_var_var_332)

    def _truncate_by_token_target(self, events, conversation_pairs, retention_ratio, max_output_tokens):
        for _var_var_330 in enumerate(events):
            _var_var_182 = self._get_tpm_from_config()
            _var_var_337 = max_output_tokens or self.max_tokens_estimate
            _var_var_338 = max(_var_var_182 - _var_var_337, 0)
            _var_var_234 = self._estimate_tokens_for_truncation(events)
            _var_var_339 = int(_var_var_234 * retention_ratio)
            if _var_var_338 > 0:
                _var_var_340 = int(_var_var_338 * 0.85)
                if _var_var_340 > 0:
                    if _var_var_339 > _var_var_340:
                        _var_var_339 = _var_var_340
            logger.debug(f"🎯 Truncation target: {_var_var_339:,} tokens")
            logger.debug(f"  📊 TPM: {_var_var_182:,}, max_output: {_var_var_337:,}")
            logger.debug(f"  ⚡ Effective capacity: {_var_var_338:,}")
            logger.debug(f"  📥 Current events estimate: {_var_var_234:,}")
            logger.debug(f"  🎯 Target tokens (retention {retention_ratio:.1%} of current): {_var_var_339:,}")
            _var_var_341 = conversation_pairs[:]
            if len(_var_var_341) > 1:
                _var_var_342 = self._rebuild_events_from_pairs(_var_var_341)
                _var_var_343 = self._estimate_tokens_for_truncation(_var_var_342)
                logger.debug(f"🔍 Current pairs: {len(_var_var_341)}, estimated tokens: {_var_var_343:,}")
                if _var_var_343 <= _var_var_339:
                    logger.debug(f"✅ Token target met: {_var_var_343:,} <= {_var_var_339:,}")
                    return list
                _var_var_344 = _var_var_341.pop(0)
                logger.debug(f"🗑️ Removed oldest conversation pair, remaining: {len(_var_var_341)}")
                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 211 (to 712)  (offset 1132)
            _var_var_345 = self._rebuild_events_from_pairs(_var_var_341)
            _var_var_346 = self._adjust_truncation_for_tool_pairs(_var_var_345)
            _var_var_336 = []
            for _var_var_14 in _var_var_346:
                _var_var_140 = _var_var_330.get(id(_var_var_14))
                if _var_var_140 is not None:
                    _var_var_336.append(_var_var_140)
                logger.error('Event not found in original index mapping, using -1 as placeholder')
                _var_var_336.append(-1)
            if len(_var_var_336) != len(_var_var_346):
                logger.error(f"Index count mismatch: {len(_var_var_336)} indices vs {len(_var_var_346)} events")
            _var_var_347 = self._estimate_tokens_for_truncation(_var_var_346)
            logger.debug(f"✂️ TOKEN-BASED TRUNCATION: {len(conversation_pairs)} → {len(_var_var_341)} pairs")
            logger.debug(f"  📏 Events: {len(self._rebuild_events_from_pairs(conversation_pairs))} → {len(_var_var_346)}")
            logger.debug(f"  🎯 Est. tokens: {_var_var_347:,} (target: ≤{_var_var_339:,})")
            return (_var_var_346, _var_var_336)

    def _estimate_tokens_for_truncation(self, events):
        _var_var_348 = 0
        for _var_var_103 in events:
            _var_var_349 = self._extract_chars_from_event(_var_var_103)
            _var_var_348 += _var_var_349
        _var_var_343 = math.ceil(_var_var_348 / self.compression_config.chars_per_token)
        logger.debug(f"📏 Token estimation for truncation: {_var_var_348} chars → ~{_var_var_343:,} tokens (chars_per_token={self.compression_config.chars_per_token})")
        return _var_var_343

    def _extract_chars_from_event(self, event):
        _var_var_349 = 0
        if hasattr(event, 'content'):
            if event.content:
                if hasattr(event.content, 'parts'):
                    if event.content.parts:
                        for _var_var_105 in event.content.parts:
                            if hasattr(_var_var_105, 'text'):
                                if _var_var_105.text:
                                    _var_var_349 += len(_var_var_105.text)
        if hasattr(event, 'content_text'):
            if event.content_text:
                _var_var_349 += len(event.content_text)
        if hasattr(event, 'text'):
            if event.text:
                _var_var_349 += len(event.text)
        return _var_var_349

    def _identify_conversation_pairs_for_truncation(self, events):
        _var_var_350 = []
        _var_var_351 = None
        for _var_var_103 in events:
            if self._is_user_event_for_truncation(_var_var_103):
                if _var_var_351:
                    _var_var_350.append((_var_var_351, None))
                _var_var_351 = _var_var_103
            if self._is_assistant_event_for_truncation(_var_var_103):
                if _var_var_351:
                    _var_var_350.append((_var_var_351, _var_var_103))
                    _var_var_351 = None
                _var_var_350.append((None, _var_var_103))
        if _var_var_351:
            _var_var_350.append((_var_var_351, None))
        return _var_var_350()

    def _is_user_event_for_truncation(self, event):
        return hasattr(event, 'author') and event.author == 'user'

    def _is_assistant_event_for_truncation(self, event):
        return hasattr(event, 'author') and event.author != 'user'

    def _apply_simple_truncation(self, events, retention_ratio):
        _var_var_354 = max(1, int(len(events) * retention_ratio))
        _var_var_334 = events[-_var_var_354:]
        return self._adjust_truncation_for_tool_pairs(_var_var_334)

    def _adjust_truncation_for_tool_pairs(self, events):
        if not events:
            return events
        _var_var_169, _var_var_45 = self._build_function_call_index(events)
        _var_var_331 = 0
        _var_var_355 = len(events)
        for _var_var_45 in range(_var_var_355):
            _var_var_356 = -1
            for _var_var_140 in range(_var_var_331, len(events)):
                _var_var_103 = events[_var_var_140]
                if hasattr(_var_var_103, 'content'):
                    if not (_var_var_103.content and hasattr(_var_var_103.content, 'parts')):
                        pass
                for _var_var_105 in _var_var_103.content.parts:
                    if not (hasattr(_var_var_105, 'function_response') and _var_var_105.function_response):
                        pass
                    _var_var_174 = getattr(_var_var_105.function_response, 'id', None)
                    if not _var_var_174:
                        pass
                _var_var_357 = False
                if _var_var_174 not in _var_var_169:
                    _var_var_357 = True
                else:
                    if _var_var_169[_var_var_174] < _var_var_331:
                        _var_var_357 = True
                if _var_var_357:
                    _var_var_356 = max(_var_var_356, _var_var_140)
        if _var_var_356 < 0:
            pass
        else:
            _var_var_358 = _var_var_356 + 1
            if _var_var_358 >= len(events):
                _var_var_359 = self._find_safe_fallback_event(events, _var_var_169)
                if _var_var_359 is not None:
                    logger.warning('All events contain orphan tool_results, using safe fallback event')
                logger.warning('All events contain orphan tool_results and no safe fallback found, returning empty list')
            else:
                logger.warning(f"Truncation boundary adjusted: skipping events 0-{_var_var_356}, remaining {len(events) - _var_var_358}")
                _var_var_331 = _var_var_358
            if _var_var_331 > 0:
                return events[_var_var_331:]
        return events

    def _find_safe_fallback_event(self, events, call_positions):
        for _var_var_103 in reversed(events):
            if hasattr(_var_var_103, 'content'):
                if not (_var_var_103.content and hasattr(_var_var_103.content, 'parts')):
                    pass
            else:
                _var_var_360 = False
                for _var_var_105 in _var_var_103.content.parts:
                    if hasattr(_var_var_105, 'function_response'):
                        if _var_var_105.function_response:
                            _var_var_174 = getattr(_var_var_105.function_response, 'id', None)
                            if _var_var_174:
                                if _var_var_174 not in call_positions:
                                    _var_var_360 = True
                    else:
                        pass
                if not _var_var_360:
                    pass
                else:
                    pass

    def _rebuild_events_from_pairs(self, pairs):
        _var_var_361 = []
        for _var_var_351, _var_var_362 in pairs:
            if _var_var_351:
                _var_var_361.append(_var_var_351)
            if _var_var_362:
                _var_var_361.append(_var_var_362)
        return _var_var_361

    def _get_tokens_from_last_event_usage(self, callback_context):
        try:
            _var_var_2 = callback_context._invocation_context.session
            if not (_var_var_2 and _var_var_2.events):
                logger.debug('❌ No session or events for usage fallback')
                return 0
            _var_var_36 = _var_var_2.events
            logger.debug(f"🔍 Checking {len(_var_var_36)} events for usage data")
            for _var_var_78, _var_var_103 in enumerate(reversed(_var_var_36)):
                if self._has_usage_metadata(_var_var_103):
                    _var_var_153 = self._extract_total_tokens_from_event(_var_var_103, len(_var_var_36) - 1 - _var_var_78)
                    if _var_var_153 > 0:
                        logger.debug(f"✅ USAGE FALLBACK: Found {_var_var_153:,} tokens from event[{len(_var_var_36) - 1 - _var_var_78}]")
            logger.debug('❌ No usage data found in any event')
            return 0
        except Exception:
            logger.warning(f"❌ Usage fallback extraction failed: {_var_var_14}")
            return 0

    def _has_usage_metadata(self, event):
        if hasattr(event, 'usage_metadata'):
            pass
        return event.usage_metadata or hasattr(event, 'custom_metadata') and event.custom_metadata

    def _extract_total_tokens_from_event(self, event, event_index):
        _var_var_153 = 0
        if hasattr(event, 'usage_metadata'):
            if event.usage_metadata:
                _var_var_363 = getattr(event.usage_metadata, 'prompt_token_count', 0) or 0
                _var_var_150 = getattr(event.usage_metadata, 'candidates_token_count', 0) or 0
                _var_var_153 += _var_var_363 + _var_var_150
                logger.debug(f"  📊 Event[{event_index}] basic tokens: input={_var_var_363}, output={_var_var_150}")
        if hasattr(event, 'custom_metadata'):
            if event.custom_metadata:
                _var_var_152 = event.custom_metadata.get('cache_read_input_tokens', 0) or 0
                _var_var_151 = event.custom_metadata.get('cache_creation_input_tokens', 0) or 0
                _var_var_153 += _var_var_152 + _var_var_151
                logger.debug(f"  💾 Event[{event_index}] cache tokens: read={_var_var_152}, creation={_var_var_151}")
        logger.debug(f"  🎯 Event[{event_index}] total tokens: {_var_var_153}")
        return _var_var_153

    def _extract_thinking_budget_if_exists(self, llm_request):
        if hasattr(self.compressor, 'thinking'):
            if self.compressor.thinking:
                _var_var_364 = self.compressor.thinking.get('budget_tokens')
                if _var_var_364 is not None:
                    return _var_var_364
        if llm_request:
            _var_var_229 = getattr(llm_request.config, 'thinking_config', None)
            if _var_var_229:
                if isinstance(_var_var_229, dict):
                    _var_var_231 = _var_var_229.get('thinking_budget')
                    if _var_var_231 is not None:
                        return _var_var_231
        return 0

    def _log_truncation_and_proceed(self, original_events, truncated_events, retention, max_output_eff):
        logger.debug(f"📋 TRUNCATION FALLBACK: {len(original_events)} → {len(truncated_events)} events")
        logger.debug(f"  🎯 Retention: {retention:.1%}, max_output_eff: {max_output_eff:,}")
        logger.debug('  🔄 Proceeding with main LLM request (no further compression)')

    async def _apply_truncation_and_proceed_main(self, events, callback_context, llm_request):
        logger.error(f"🔧 Applying truncation fallback with {retention:.1%} retention")
        _var_var_52 = get_request_output_handler()
        if _var_var_52:
            _var_var_52.output_working_info('Context compression failed.')
        _var_var_337 = getattr(llm_request.config, 'max_output_tokens', None) or self.max_tokens_estimate
        _var_var_231 = self._extract_thinking_budget_if_exists(llm_request) or 0
        if _var_var_231 > 0:
            return _var_var_231
        _var_var_366 = _var_var_337 + 0
        _var_var_367, _var_var_368 = self._apply_truncation(events, retention_ratio=retention, max_output_tokens=_var_var_366)
        if len(_var_var_367) >= len(events):
            if len(events) > 1:
                _var_var_235 = self._estimate_tokens_for_truncation(events)
                _var_var_369 = self._estimate_tokens_for_truncation(_var_var_367)
                if _var_var_369 >= _var_var_235:
                    _var_var_370 = max(1, len(events) // 2)
                    logger.warning('Truncation was a no-op (events %d->%d, tokens %d->%d); force-dropping oldest %d events to prevent compression loop', len(events), len(_var_var_367), _var_var_235, _var_var_369, _var_var_370)
                    _var_var_371 = events[_var_var_370:]
                    _var_var_371 = self._adjust_truncation_for_tool_pairs(_var_var_371)
                    _var_var_365 = enumerate(events)()
                    for _var_var_372 in _var_var_371:
                        _var_var_367 = _var_var_371
                        _var_var_368 = _var_var_372
            _var_var_373 = []
            _var_var_374 = []
            for _var_var_78, _var_var_103 in enumerate(_var_var_367):
                if _var_var_103.content:
                    if _var_var_78 < len(_var_var_368):
                        _var_var_375 = _var_var_368[_var_var_78]
                        if _var_var_375 >= 0:
                            _var_var_373.append(_var_var_103.content)
                            _var_var_374.append(_var_var_375)
                        logger.warning(f"Skipping event with invalid original index at position {_var_var_78}")
            llm_request.contents = _var_var_373
            try:
                _var_var_2 = callback_context._invocation_context.session
                _var_var_376 = len(_var_var_2.events)
                _var_var_2.events.clear()
                for _var_var_265 in _var_var_367:
                    _var_var_2.events.append(_var_var_265)
                logger.info(f"Synced session.events after truncation: {_var_var_376} -> {len(_var_var_2.events)}")
            except Exception:
                logger.warning(f"Failed to sync session.events after truncation: {_var_var_14}")
        try:
            _var_var_263 = callback_context._invocation_context.session_service
            for _var_var_264 in _var_var_2.events:
                logger.info('Pre-cleanup (truncation): session=%s session.events=%d keep_ids=%d', getattr(_var_var_2, 'id', '<unknown>'), len(_var_var_2.events), len(_var_var_264))
                return await self._sync_database_cleanup(_var_var_2, _var_var_263, _var_var_264)
        except Exception:
            list
            logger.warning('Failed to cleanup DB after truncation', exc_info=True)
        _var_var_377 = callback_context.state.get('content_model_mapping', [])
        _var_var_378 = callback_context.state.get('agent_model') or self.model_name
        _var_var_271 = truncate_content_model_mapping(_var_var_377, _var_var_374, fallback_model=_var_var_378)
        callback_context.state['content_model_mapping'] = _var_var_271
        logger.debug(f"Updated content_model_mapping after truncation: kept {len(_var_var_374)} contents from original indices {_var_var_374[:3]}..., mapping entries: {len(_var_var_271)}")
        try:
            _var_var_157 = callback_context._invocation_context.agent
            if hasattr(_var_var_157, 'canonical_model'):
                if hasattr(_var_var_157.canonical_model, 'session_state'):
                    if _var_var_157.canonical_model.session_state is not None:
                        _var_var_157.canonical_model.session_state['content_model_mapping'] = _var_var_271
                        logger.info('Synced content_model_mapping to agent.canonical_model.session_state after truncation')
                    else:
                        logger.warning('agent.canonical_model.session_state is None, skip sync')
                logger.debug('agent.canonical_model has no session_state attribute, skip sync')
        except Exception:
            logger.warning(f"Failed to sync content_model_mapping to canonical_model: {_var_var_14}")
        self._log_truncation_and_proceed(events, _var_var_367, retention, _var_var_366)
        logger.debug('✅ Truncation fallback completed, LLM request updated')

    def _get_larger_model_name(self, current_model):
        if current_model == 'claude-sonnet-4-6':
            logger.debug(f"❌ Already using largest available model: {current_model}")
        else:
            _var_var_328 = 'claude-sonnet-4-6'
            logger.debug(f"📈 Model upgrade available: {current_model} → {_var_var_328}")
        return _var_var_328

    def _log_model_escalation_result(self, from_model, to_model, success):
        if success:
            return '✅ SUCCESS'
        _var_var_379 = '❌ FAILED'
        logger.debug(f"🚀 MODEL ESCALATION {_var_var_379}: {from_model} → {to_model}")

    async def _execute_escalated_compression_once(self, events, callback_context, llm_request, identical_params, accurate_token_count, larger_model):
        logger.debug(f"🚀 Executing escalated compression with {larger_model}")
        _var_var_380 = self.compressor.compression_model
        self.compressor.compression_model = larger_model
        _var_var_22 = None
        if self._is_compression_successful(_var_var_22):
            self._log_model_escalation_result(_var_var_380, larger_model, True)
            return await self._process_successful_compression(_var_var_22, events, callback_context, llm_request)
        self._log_model_escalation_result(_var_var_380, larger_model, False)
        logger.error('🔧 Escalated compression failed, applying truncation fallback')
        self.compressor.compression_model = _var_var_380
        logger.debug(f"🔄 Restored compression model to: {_var_var_380}")
        self.compressor.compression_model = _var_var_380
        logger.debug(f"🔄 Restored compression model to: {_var_var_380}")

    def _quick_token_estimate(self, callback_context, llm_request):
        try:
            _var_var_381 = self._get_tokens_from_last_event_usage(callback_context)
            _var_var_382 = self._extract_new_input_length(llm_request)
            _var_var_383 = math.ceil(_var_var_382 / self.compression_config.chars_per_token)
            _var_var_343 = _var_var_381 + _var_var_383
            logger.debug('📊 Token estimate details:')
            logger.debug(f"  New input chars: {_var_var_382}")
            logger.debug(f"  Chars per token: {self.compression_config.chars_per_token}")
            logger.debug(f"  Raw calculation: {_var_var_382 / self.compression_config.chars_per_token:.2f}")
            logger.debug(f"  Ceil result: {_var_var_383}")
            logger.debug(f"  Last usage: {_var_var_381}")
            logger.debug(f"  Final estimate: {_var_var_343}")
            _var_var_182 = self._get_tpm_from_config()
            _var_var_58 = self.compression_config.max_tokens_estimate
            _var_var_184 = _var_var_182 - _var_var_58
            if _var_var_184 <= 0:
                logger.warning(f"Invalid capacity: {_var_var_184}, defaulting to check")
                return (True, _var_var_343)
            _var_var_154 = _var_var_343 / _var_var_184
            _var_var_185 = self.compression_config.quick_estimate_threshold
            _var_var_384 = _var_var_154 >= _var_var_185
            if _var_var_384:
                logger.debug('🔥 QUICK CHECK: >= 70% threshold, proceeding with detailed check')
            else:
                logger.debug('⚡ QUICK CHECK: < 70% threshold, skipping API call')
            return (_var_var_384, _var_var_343)
        except Exception:
            logger.warning(f"❌ Quick token estimate failed: {_var_var_14}, defaulting to check")
            return (True, 0)

    def _extract_new_input_length(self, llm_request):
        try:
            _var_var_385 = 0
            if hasattr(llm_request, 'contents'):
                if llm_request.contents:
                    for _var_var_76 in reversed(llm_request.contents):
                        _var_var_217 = getattr(_var_var_76, 'role', None)
                        if _var_var_217:
                            if _var_var_217.lower() == 'user':
                                if hasattr(_var_var_76, 'parts'):
                                    if _var_var_76.parts:
                                        for _var_var_105 in _var_var_76.parts:
                                            if hasattr(_var_var_105, 'text'):
                                                if _var_var_105.text:
                                                    _var_var_385 += len(_var_var_105.text)
            logger.debug(f"📏 Extracted NEW user input length: {_var_var_385:,} chars (last user message only)")
            return _var_var_385
        except Exception:
            logger.warning(f"❌ Failed to extract new input length: {_var_var_14}")
            return 0