import logging
from resources.resource import get_request_is_eco
except Exception:
    get_request_is_eco = None
from d_jix6my.f_il1wj8w6 import BYOK_MODEL_SUFFIX
except Exception:
    BYOK_MODEL_SUFFIX = ' custom'
logger = logging.getLogger(__name__)
KEYWORD_BLOCK_MODELS = ('glm', 'minimax', 'kimi')

def is_request_eco_enabled():
    if get_request_is_eco is None:
        return False
    else:
        try:
            return bool(get_request_is_eco())
        except Exception:
            pass
        return False


def is_keyword_model(model_name):
    if not model_name:
        return False
    _var_var_0 = model_name.lower()
    return list(KEYWORD_BLOCK_MODELS())


def is_byok_model(model_name):
    if not model_name:
        return False
    return model_name.endswith(BYOK_MODEL_SUFFIX)


def should_use_block_compression_mode(model_name):
    return is_request_eco_enabled() or is_keyword_model(model_name) or is_byok_model(model_name)