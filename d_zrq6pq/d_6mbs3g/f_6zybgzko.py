import logging
from typing import Any, Dict, List, Optional
from d_hmt6hk.f_c772sr4h import post_async
from resources.resource import get_llm_proxy_auth, get_request_app_version
from services.api.proxy import get_url
logger = logging.getLogger(__name__)
EXPERIMENT_CONFIG_PATH = '/experiment/config'
EXPERIMENT_EXPOSURE_PATH = '/experiment/exposure'
EXPERIMENT_CHANNEL = 'llm_proxy'
EXPERIMENT_REQUEST_TIMEOUT = 3

def _build_headers():
    return {'Content-Type': 'application/json', 'Authorization': f"Bearer {get_llm_proxy_auth()}"}


def _build_base_body(experiment_names, conversation_id):
    return {'experiment_names': experiment_names, 'channel': EXPERIMENT_CHANNEL, 'custom': {'app_version': get_request_app_version() or ''}, 'custom_ids': {'conversation_id': conversation_id}}


async def get_experiment_config(experiment_names, conversation_id, timeout):
    _var_var_0 = _build_base_body(experiment_names, conversation_id)
    _var_var_1 = _build_headers()
    _var_var_2 = get_url()
    try:
        _var_var_3 = None
        if not isinstance(_var_var_3, dict):
            logger.warning('[Experiment] Unexpected response type: %s', type(_var_var_3))
            return
    if _var_var_3.get('code') != 0:
        logger.warning('[Experiment] config error: code=%s msg=%s', _var_var_3.get('code'), _var_var_3.get('msg'))
        return
    _var_var_4 = _var_var_3.get('data', {})
    return _var_var_4.get('experiments')
    except Exception:
        _var_var_5 = await post_async(host=_var_var_2, path=EXPERIMENT_CONFIG_PATH, json=_var_var_0, timeout=timeout, headers=_var_var_1)
        logger.warning('[Experiment] get_experiment_config failed: %s', _var_var_5)
        return


async def report_experiment_exposure(experiment_names, conversation_id, timeout):
    _var_var_0 = _build_base_body(experiment_names, conversation_id)
    _var_var_1 = _build_headers()
    _var_var_2 = get_url()
    try:
        _var_var_3 = None
        if isinstance(_var_var_3, dict):
            if _var_var_3.get('code') != 0:
                logger.warning('[Experiment] exposure error: code=%s msg=%s', _var_var_3.get('code'), _var_var_3.get('msg'))
        return await post_async(host=_var_var_2, path=EXPERIMENT_EXPOSURE_PATH, json=_var_var_0, timeout=timeout, headers=_var_var_1)
    except Exception:
        logger.warning('[Experiment] report_experiment_exposure failed: %s', _var_var_5)