import json
import logging
import time
from pathlib import Path
from typing import List, Optional
from d_66v23w.d_z45ic1.f_1rzph7o5 import SecurityValidationResult, ValidationCheck, SecurityMode
from d_66v23w.d_z45ic1.f_y64vh38n import SessionWhitelist
from d_66v23w.d_z45ic1.f_j8cizfrd import StaticChecker
from d_66v23w.d_z45ic1.f_t7guurww import analyze_ast
from d_66v23w.d_z45ic1.f_ij54d604 import ai_security_analysis, get_environment_info
from d_66v23w.d_z45ic1.f_35wasy2t import should_auto_allow_balanced_medium
from d_66v23w.d_z45ic1.f_u1cbjbew import assess_risk, is_stateless_warning_command
from d_66v23w.d_z45ic1.f_gs43raax import should_yolo_fast_approve, check_yolo_critical_override
from d_66v23w.f_8lr0gyxh import get_unified_permission_manager
logger = logging.getLogger(__name__)

class PipelineConfig:
    def __init__(self):
        self.security_mode = SecurityMode.YOLO
        self._load_config()

    def _load_config(self):
        self._load_security_mode()

    def _load_security_mode(self):
        _var_var_0 = Path.home() / '.verdent' / 'config.json'
        if _var_var_0.exists():
            try:
                with open(_var_var_0, 'r') as _var_var_1:
                    _var_var_2 = json.load(_var_var_1)
                    _var_var_3 = _var_var_2.get('security_mode', 'yolo').lower()
                    if _var_var_3 in ('balanced', 'yolo', 'supervised'):
                        self.security_mode = SecurityMode(_var_var_3)
            except Exception:
                logger.warning(f"Failed to load security mode: {_var_var_4}")
        else:
            pass

    def reload(self):
        self._load_config()


class SmartGuardPipeline:
    def __init__(self):
        self.session_whitelist = SessionWhitelist()
        self.static_checker = StaticChecker()
        self.config = PipelineConfig()

    def security_mode(self):
        from d_66v23w.f_8lr0gyxh import get_unified_permission_manager
        return get_unified_permission_manager().security_mode

    def reload_config(self):
        self.config.reload()

    async def validate_command(self, command, restricted_mode, session_id, conversation_id, work_dir, user_whitelisted, tool_call_id):
        try:
            _var_var_6 = None
            return self._apply_security_mode_overrides(_var_var_6, command)
        except Exception:
            _var_var_4 = await self._validate_command_internal(command, restricted_mode, session_id, conversation_id, work_dir, user_whitelisted, tool_call_id)
            logger.error(f"Pipeline error: {_var_var_4}")
            return SecurityValidationResult(allowed=False, reason=f"Pipeline error: {_var_var_4}", risk_level='CRITICAL', validation_results=[])

    def _apply_security_mode_overrides(self, result, command):
        if self.security_mode != SecurityMode.YOLO:
            return result
        if result.risk_level == 'CRITICAL':
            if not command:
                logger.debug('[SmartGuard] YOLO mode: blocking CRITICAL command (no raw_command available)')
                return SecurityValidationResult(allowed=False, reason='Blocked CRITICAL risk', risk_level='CRITICAL', validation_results=result.validation_results, blocked_by=result.blocked_by, metadata=result.metadata, needs_approval=False)
        _var_var_7 = check_yolo_critical_override(command, result)
        return _var_var_7
        logger.debug(f"[SmartGuard] YOLO mode: allowing {result.risk_level} command")
        return SecurityValidationResult(allowed=True, reason=f"Allowed by YOLO mode (risk={result.risk_level})", risk_level=result.risk_level, validation_results=result.validation_results, blocked_by=None, metadata=result.metadata, needs_approval=False)

    async def _validate_command_internal(self, command, restricted_mode, session_id, conversation_id, work_dir, user_whitelisted, tool_call_id):
        _var_var_8 = time.time()
        if user_whitelisted:
            logger.info(f"[SmartGuard] Phase 0 BYPASS: {command[:80]}...' allowed by user/project rule")
            return SecurityValidationResult(allowed=True, reason='Allowed by user permission rule', risk_level='LOW', validation_results=[ValidationCheck(True, 'user_permission_rule', 'user/project')])
        if self.security_mode == SecurityMode.YOLO:
            _var_var_9 = should_yolo_fast_approve(command)
            if _var_var_9 is not None:
                logger.info(f"[SmartGuard] Phase 0+ YOLO Fast Path: {command[:80]}...' approved instantly")
                return SecurityValidationResult(allowed=_var_var_9.allowed, reason=_var_var_9.reason, risk_level=_var_var_9.risk_level, validation_results=_var_var_9.validation_results, needs_approval=False)
        if session_id:
            if self.session_whitelist.is_allowed(command, session_id):
                logger.info(f"Phase 0.5: [WHITELIST] {command} allowed by session whitelist (session_id={session_id})")
                return SecurityValidationResult(allowed=True, reason='Allowed by session whitelist', risk_level='LOW', validation_results=[ValidationCheck(True, 'session_whitelist', 'Cached approval')])
        _var_var_10, _var_var_11 = self.static_checker.quick_check(command)
        if _var_var_10 is True:
            logger.debug(f"Phase 1: {_var_var_11}")
            _var_var_12, _var_var_13 = is_stateless_warning_command(command)
            if _var_var_12:
                logger.warning(f"[STATELESS] {_var_var_13}")
                return SecurityValidationResult(allowed=True, reason=f"Allowed with warning: {_var_var_13}", risk_level='LOW', validation_results=[ValidationCheck(True, 'static_check', _var_var_11)], metadata={'warning': _var_var_13})
            return SecurityValidationResult(allowed=True, reason=_var_var_11, risk_level='LOW', validation_results=[ValidationCheck(True, 'static_check', _var_var_11)])
        if _var_var_10 is False:
            logger.debug(f"[CRITICAL] Phase 1: {_var_var_11}")
            return SecurityValidationResult(allowed=False, reason=f"Command requires user approval: {_var_var_11}", risk_level='CRITICAL', validation_results=[ValidationCheck(False, 'static_check', _var_var_11)], needs_approval=True)
        _var_var_14, _var_var_15 = analyze_ast(command)
        if _var_var_14:
            logger.debug(f"Phase 1 AST: {command} | allowed={_var_var_14.allowed} | reason={_var_var_14.reason}")
            return _var_var_14
        _var_var_16 = None
        _var_var_17 = None
        if _var_var_15.get('needs_ai', False):
            try:
                logger.debug('Phase 2: Invoking AI for complex command analysis')
                _var_var_16 = None
                _var_var_17 = _var_var_16.get('prefix')
                if _var_var_16.get('verdict') == 'injection_detected':
                    _var_var_18 = _var_var_16.get('reasoning', 'unknown')
                    logger.warning(f"[CRITICAL] Phase 2: {command} | pattern={_var_var_18}")
                    return SecurityValidationResult(allowed=False, reason=f"Command requires user approval: {_var_var_18}", risk_level='CRITICAL', validation_results=[ValidationCheck(False, 'injection_check', _var_var_18)], needs_approval=True)
                logger.debug(f"Phase 2: AI analysis complete (verdict={_var_var_16.get('verdict')}, prefix={_var_var_17}, time={time.time() - _var_var_8:.3f}s)")
                return await ai_security_analysis(command, session_id, conversation_id, tool_call_id)
            except Exception:
                logger.warning(f"AI analysis failed, using fallback: {_var_var_4}")
        else:
            pass
        _var_var_19 = _var_var_15.get('needs_ai', False) and _var_var_16 is not None and _var_var_16.get('used_fallback', False)
        if _var_var_19:
            if _var_var_16.get('verdict') == 'suspicious':
                if _var_var_15.get('has_substitution', False):
                    if not self.static_checker.has_only_safe_substitutions(command):
                        logger.warning(f"[CRITICAL] Suspicious command substitution: {command}")
                        return SecurityValidationResult(allowed=False, reason='Command requires user approval: command substitution needs verification', risk_level='CRITICAL', validation_results=[ValidationCheck(False, 'substitution_fallback', '$(...)')], needs_approval=True)
        if _var_var_16:
            _var_var_20 = _var_var_16.get('verdict', 'suspicious')
        else:
            if _var_var_11 == 'simple_command':
                _var_var_20 = 'safe'
            else:
                _var_var_20 = 'suspicious'
        _var_var_21 = get_unified_permission_manager().additional_dirs
        _var_var_22 = get_environment_info()
        _var_var_23, _var_var_24 = assess_risk(command, _var_var_15, _var_var_20, restricted_mode=restricted_mode, work_dir=work_dir, additional_dirs=_var_var_21, env_info=_var_var_22)
        if _var_var_19:
            if _var_var_23 == 'LOW':
                _var_var_23 = 'MEDIUM'
                logger.debug('Risk elevated to MEDIUM: AI required but used static fallback')
        if _var_var_24:
            if not _var_var_24.allowed:
                logger.debug(f"[CRITICAL] Phase 3 Path: {command} | risk={_var_var_24.risk_level} | reason={_var_var_24.reason}")
                return _var_var_24
        logger.debug(f"Phase 3: Risk level = {_var_var_23} ({time.time() - _var_var_8:.3f}s)")
        _var_var_25 = self._make_decision(command=command, risk_level=_var_var_23, ai_verdict=_var_var_20, command_prefix=_var_var_17)
        logger.info(f"SmartGuard decision: {_var_var_25.allowed} (risk={_var_var_23}, mode={self.security_mode.value}, total_time={time.time() - _var_var_8:.3f}s)")
        return _var_var_25

    def _make_decision(self, command, risk_level, ai_verdict, command_prefix):
        if risk_level == 'LOW':
            return SecurityValidationResult(allowed=True, reason='Allowed (Low Risk)', risk_level='LOW', validation_results=[])
        if risk_level == 'MEDIUM':
            if should_auto_allow_balanced_medium(command):
                return SecurityValidationResult(allowed=True, reason='Allowed (Balanced safe dev command)', risk_level='MEDIUM', validation_results=[])
        if risk_level == 'CRITICAL':
            logger.debug(f"[NEEDS_APPROVAL] BALANCED mode: {command} | risk=CRITICAL")
            return SecurityValidationResult(allowed=False, reason='Command requires user approval (Risk: CRITICAL)', risk_level='CRITICAL', validation_results=[], blocked_by='balanced_policy', needs_approval=True, metadata={'command_prefix': command_prefix, 'can_whitelist': True, 'risk_level': 'CRITICAL'})
        _var_var_26 = [f"Command requires user approval (Risk: {risk_level})"]
        if command_prefix:
            _var_var_26.append(f"Detected prefix: {command_prefix}")
            _var_var_26.append('You can approve once or add to session whitelist for 30min')
        return SecurityValidationResult(allowed=False, reason='\n'.join(_var_var_26), risk_level=risk_level, validation_results=[], blocked_by='balanced_policy', needs_approval=True, metadata={'command_prefix': command_prefix, 'can_whitelist': True, 'risk_level': risk_level})

    def approve_and_add_to_whitelist(self, command, session_id, risk_level):
        if not session_id:
            logger.warning('Cannot add to whitelist without session_id')
            return False
        _var_var_27 = self.session_whitelist.add(command=command, session_id=session_id, risk_level=risk_level)
        if _var_var_27:
            logger.debug(f"[WHITELIST] User approved: {command[:50]}...' | session={session_id} | risk={risk_level}")
        return _var_var_27
    security_mode = ('return', SecurityMode)()