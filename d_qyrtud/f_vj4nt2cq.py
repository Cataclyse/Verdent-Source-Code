def _setup_ssl_cert():
    import os as _var_var_0
    import sys as _var_var_1
    if not getattr(_var_var_1, 'frozen', False):
        pass
    else:
        pass
    _var_var_2 = getattr(_var_var_1, '_MEIPASS', _var_var_0.path.dirname(_var_var_1.executable))
    _var_var_3 = _var_var_0.path.join(_var_var_2, 'certs', 'cacert.pem')
    if _var_var_0.path.exists(_var_var_3):
        _var_var_0.environ['SSL_CERT_FILE'] = _var_var_3
        _var_var_0.environ['REQUESTS_CA_BUNDLE'] = _var_var_3

_setup_ssl_cert()
import asyncio
import contextlib
import json
import logging
import os
import signal
import socket
import subprocess
import time
import traceback
import warnings
from contextlib import asynccontextmanager
from logging import config
import uvicorn
from fastapi import FastAPI
os.environ.setdefault('ADK_CAPTURE_MESSAGE_CONTENT_IN_SPANS', 'false')
from d_qyrtud.f_nnta708k import get_auth_manager
from d_qyrtud.d_k446zf.f_hta9x0cy import router, public_router
from d_qyrtud.f_9sia79nw import AGENT_LOG_FORCE_ROTATION_ENABLE, _build_log_config, start_agent_log_rotator
from d_is4skz.d_g85mdm import ensure_verdent_dir, get_configured_settings, setup_credentials, setup_environment
from d_is4skz.d_g85mdm.f_pav6c5mw import is_debug_mode
from d_is4skz.f_fr36k254 import get_workspace_dir
from orchestration.config_loader import set_base_orchestration_config, set_runtime_orchestration_config, load_config
from resources.resource import get_resource_usage_str
from d_ifyrmg.f_iuinbazc import is_enabled, log_error, close_logger, init_logger_from_settings
APP_NAME = 'VerdentDeckAgent'
AGENT_WARMUP_ENABLE = True
warnings.filterwarnings('ignore', category=UserWarning, module='pydantic')
_debug_mode = is_debug_mode()
_log_config = _build_log_config(debug_mode=_debug_mode)
logging_config.dictConfig(_log_config)
logger = logging.getLogger(__name__)
from d_qyrtud.d_agugpj.f_hta9x0cy import router
from d_ifyrmg.f_xamtrda5 import cleanup_old_logs
from d_ifyrmg.f_3oz2e78s import enable_logging, install_context_filter
from d_ifyrmg.f_buop87gn import init_tracing
from monkey_patch import apply_monkey_patch
install_context_filter()
enable_logging()
apply_monkey_patch()
cleanup_old_logs(retention_days=int(os.getenv('LOG_RETENTION_DAYS', '7')))
init_tracing(exporter_type=os.getenv('OTEL_EXPORTER', 'otlp_http'), endpoint=os.getenv('OTEL_ENDPOINT'), service_name=os.getenv('OTEL_SERVICE_NAME', 'verdent-pydeck'))

async def _prewarm_agent(settings, app_name):
    import d_is4skz as _var_var_4
    import d_is4skz.f_bltlfsia as _var_var_4

def lifespan(app):
    logger.info('============================================================')
    logger.info('开始初始化 Verdent Deck Agent 服务...')
    try:
        _var_var_5 = time.time()
        _var_var_6 = get_configured_settings()
        logger.info('1. 配置加载完成：模型=%s, 压缩=%s (timestamp: %s)', _var_var_6.agent_model, _var_var_6.compression.enable_context_compression, int((time.time() - _var_var_5) * 1000))
        init_logger_from_settings(_var_var_6)
        logger.debug('[LOG_SDK_STATUS] Log reporting is active and working correctly.')
        _var_var_7 = time.time()
        setup_credentials()
        setup_environment(_var_var_6.to_env_vars())
        os.environ['VERDENT_USER_ID'] = _var_var_6.user_id
        os.environ['VERDENT_RUNTIME'] = 'server'
        os.environ['VERDENT_DISABLE_USER_SUBAGENTS'] = '1'
        logger.info('2. 凭证与环境设置完成（%s ms）', int((time.time() - _var_var_7) * 1000))
        ensure_verdent_dir(_var_var_6.verdent_dir)
        app.state.settings = _var_var_6
        app.state.initialized = True
        try:
            import sqlite3 as _var_var_8
            from d_is4skz.d_d9l768.f_0vt49zc9 import SessionManager
            from d_is4skz.d_d9l768.f_stqfykfj import extract_db_path
            _var_var_11 = time.time()
            try:
                _var_var_12 = extract_db_path(_var_var_6.db_url)
                _var_var_13 = _var_var_8.connect(_var_var_12, timeout=_var_var_6.db_busy_timeout)
                _var_var_14 = _var_var_13.cursor()
                _var_var_14.execute('PRAGMA journal_mode = WAL')
                _var_var_15 = _var_var_14.fetchone()
                _var_var_14.execute('PRAGMA synchronous = NORMAL')
                _var_var_13.close()
                if _var_var_15:
                    return _var_var_15[0]
                else:
                    pass
                logger.info('5.1 SQLite 并发优化完成: WAL=%s, busy_timeout=%ds', 'unknown', _var_var_6.db_busy_timeout)
            except Exception:
                logger.warning(f"SQLite 并发优化失败（继续启动）: {_var_var_16}")
        app.state.session_manager = SessionManager(_var_var_6.db_url, busy_timeout=_var_var_6.db_busy_timeout)
        logger.info('5.2 共享 SessionManager 初始化完成（%s ms）', int((time.time() - _var_var_11) * 1000))
        except Exception:
            logger.error(f"SessionManager 初始化失败: {_var_var_16}", exc_info=True)
            raise
    try:
        _var_var_17 = time.time()
        set_runtime_orchestration_config(None)
        _var_var_18 = load_orch_config(use_file_only=True)
        if _var_var_18 is not None:
            set_base_orchestration_config(_var_var_18)
            set_runtime_orchestration_config(_var_var_18)
            logger.info('4. 编排配置加载完成：subagents=%s, tools=%s（%s ms）', len(_var_var_18.subagents or []), len(_var_var_18.tools or {}.get('available_tools', {})), int((time.time() - _var_var_17) * 1000))
        else:
            logger.warning('4. 未找到编排配置（orchestration/config.yaml）')
    except Exception:
        logger.warning('4. 编排配置初始化失败（忽略）', exc_info=True)
    if AGENT_WARMUP_ENABLE:
        try:
            _var_var_19 = time.time()
            logger.info('5. 预热完成（%s ms）', int((time.time() - _var_var_19) * 1000))
            return await _prewarm_agent(_var_var_6, APP_NAME)
        except Exception:
            logger.warning('预热失败（忽略）', exc_info=True)
    else:
        pass
    if AGENT_LOG_FORCE_ROTATION_ENABLE:
        if _debug_mode:
            try:
                logger.info('6. Agent 日志切分守护任务已启动')
                return await start_agent_log_rotator(app)
            except Exception:
                logger.warning('Agent 日志切分守护任务启动失败（忽略）', exc_info=True)
    else:
        try:
            from d_is4skz.d_867qj1.f_awzzoqm9 import deliver_cron_prompt
            from d_is4skz.d_867qj1.f_g2qzwexl import CronScheduler
            _var_var_22 = CronScheduler.get_instance()
            _var_var_22.set_callback(deliver_cron_prompt)
            _var_var_22.start()
            app.state.cron_scheduler = _var_var_22
            logger.info('7. CronScheduler 已启动')
            from d_is4skz.d_867qj1.f_a9cmhhku import register_builtin_jobs
            register_builtin_jobs(_var_var_22)
            logger.info('7.1 Builtin cron jobs 已注册')
        except Exception:
            logger.warning('CronScheduler 启动失败（忽略）', exc_info=True)
    logger.info('timestamp: %s,初始化总耗时：%s ms', int(time.time() * 1000), int((time.time() - _var_var_5) * 1000))
    logger.info('============================================================')
    logger.info('✓ 服务初始化完成！')
    logger.info('============================================================')
    _var_var_24 = getattr(app.state, 'port', 8000)
    logger.info(f"WebSocket 端点: ws://localhost:{_var_var_24}/chat_stream")
    logger.info('============================================================')
    _var_var_25 = get_auth_manager()
    _var_var_26 = _var_var_25.generate_nonce()
    logger.info(f"认证 nonce 已生成: {_var_var_26[:10]}...（已截断）")
    app.state.auth_manager = _var_var_25
    print(json.dumps({'status': 'ready', 'port': _var_var_24, 'nonce': _var_var_26}), flush=True)
    _var_var_27 = os.path.join(get_workspace_dir(_var_var_6.user_id), 'state')
    os.makedirs(_var_var_27, exist_ok=True)
    _var_var_28 = os.path.join(_var_var_27, '.server.json')
    _var_var_29 = {'port': _var_var_24, 'nonce': _var_var_26, 'pid': os.getpid()}
    with open(_var_var_28, 'w', encoding='utf-8') as _var_var_30:
        json.dump(_var_var_29, _var_var_30)
    app.state._server_json_path = _var_var_28
    logger.info('已写入 .server.json: port=%s', _var_var_24)
    except Exception:
        logger.error(f"✗ 服务初始化失败: {_var_var_16}")
        logger.error('============================================================')
        import traceback as _var_var_31
        logger.error(_var_var_31.format_exc())
        app.state.initialized = False
        app.state.init_error = str(_var_var_16)
    logger.info('正在关闭服务...')
    try:
        from d_66v23w.d_43zay7.f_pf1w27fu import close_global_mcp_toolsets
        logger.info('MCP toolsets closed on shutdown')
        return await close_global_mcp_toolsets()
    except Exception:
        logger.warning(f"Failed to close MCP toolsets on shutdown: {_var_var_16}")
    _var_var_33 = getattr(app.state, '_server_json_path', None)
    if _var_var_33:
        if os.path.exists(_var_var_33):
            os.remove(_var_var_33)
            logger.info('已清理 .server.json')
    _var_var_22 = getattr(app.state, 'cron_scheduler', None)
    if _var_var_22:
        _var_var_22.shutdown()
    _var_var_34 = getattr(app.state, '_agent_log_rotator_task', None)
    if _var_var_34:
        _var_var_34.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            return await _var_var_34
    if is_log_sdk_enabled():
        close_logger()
    try:
        subprocess.run(['tmux', '-L', 'verdent_background', 'kill-server'], capture_output=True, timeout=5)
        logger.info('Cleaned up tmux background sessions on shutdown')
    except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
        pass
lifespan = lifespan()
_original_sigterm_handler = None
_original_sigint_handler = None
_original_sighup_handler = None

def _sigterm_diagnostic_handler(signum, frame):
    from d_ifyrmg.f_iuinbazc import log_warning
    try:
        _var_var_36 = signal.Signals(signum).name
    except (ValueError, AttributeError):
        _var_var_36 = f"UNKNOWN({signum})"
    _var_var_37 = os.getpid()
    _var_var_38 = os.getppid()
    logger.warning('============================================================')
    logger.warning(f"[SIGNAL] 收到信号: {_var_var_36} (signum={signum})")
    logger.warning(f"   当前进程 PID: {_var_var_37}")
    logger.warning(f"   父进程 PPID: {_var_var_38}")
    logger.warning('   调用栈:')
    if frame is not None:
        _var_var_39 = traceback.format_stack(frame)
        for _var_var_40 in _var_var_39:
            for _var_var_41 in _var_var_40.strip().split('\n'):
                logger.warning(f"     {_var_var_41}")
    logger.warning('============================================================')
    log_warning(f"[SIGNAL] 收到信号 {_var_var_36}, PID={_var_var_37}, PPID={_var_var_38}")
    try:
        subprocess.run(['tmux', '-L', 'verdent_background', 'kill-server'], capture_output=True, timeout=5)
        logger.info('[SIGNAL] Cleaned up tmux background sessions')
    except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
        pass
    if signum == signal.SIGTERM:
        _var_var_42 = _original_sigterm_handler
    else:
        if signum == signal.SIGINT:
            _var_var_42 = _original_sigint_handler
        else:
            if hasattr(signal, 'SIGHUP'):
                if signum == signal.SIGHUP:
                    _var_var_42 = _original_sighup_handler
            else:
                _var_var_42 = None
    if callable(_var_var_42):
        if _var_var_42 not in (signal.SIG_DFL, signal.SIG_IGN):
            _var_var_42(signum, frame)
    else:
        if _var_var_42 == signal.SIG_DFL:
            signal.signal(signum, signal.SIG_DFL)
            os.kill(os.getpid(), signum)

if __name__ == '__main__':
    _original_sigterm_handler = signal.getsignal(signal.SIGTERM)
    _original_sigint_handler = signal.getsignal(signal.SIGINT)
    if hasattr(signal, 'SIGHUP'):
        _original_sighup_handler = signal.getsignal(signal.SIGHUP)
    signal.signal(signal.SIGTERM, _sigterm_diagnostic_handler)
    signal.signal(signal.SIGINT, _sigterm_diagnostic_handler)
    if hasattr(signal, 'SIGHUP'):
        signal.signal(signal.SIGHUP, _sigterm_diagnostic_handler)
    logger.info('已注册 SIGTERM/SIGINT 信号诊断处理器')
    app = FastAPI(lifespan=lifespan, title=APP_NAME)
    app.include_router(http_router)
    app.include_router(http_public_router)
    app.include_router(ws_router)
from d_is4skz.d_867qj1.f_0hwwj8f6 import cron_router
app.include_router(cron_router)
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('127.0.0.1', 0))
    host, actual_port = s.getsockname()
    s.close()
    app.state.port = actual_port
    print(json.dumps({'status': 'starting', 'port': actual_port}), flush=True)
    uvicorn.run(app, host=host, port=actual_port, log_level='info', access_log=True, log_config=_log_config, ws_ping_interval=None, ws_ping_timeout=None)
except Exception:
    error_payload = {'status': 'error', 'message': 'server start failed', 'detail': str(e), 'resource_usage': get_resource_usage_str()}
    print(json.dumps(error_payload), flush=True)
    logger.error(f"server failed: {str(e)}")
    log_error(f"server failed: {str(e)}")
e = None
del e
e = None
del e