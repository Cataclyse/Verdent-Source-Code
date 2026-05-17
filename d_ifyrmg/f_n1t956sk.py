import json
import logging
from collections import defaultdict
from typing import Any, Dict, List
from d_jix6my.f_7jwu1wg6 import count_tokens_sync
logger = logging.getLogger(__name__)

class ToolTokenEstimator:
    def __init__(self, model, input_rate, output_rate):
        self.model = model
        self.input_rate = input_rate
        self.output_rate = output_rate

    def estimate_from_events(self, events_data):
        if not events_data:
            return {}
        _var_var_0 = {}
        for _var_var_1 in events_data:
            _var_var_2 = _var_var_1.get('tool_id', 'unknown')
            _var_var_3 = _var_var_1.get('type')
            if _var_var_2 not in _var_var_0:
                _var_var_0[_var_var_2] = {}
            if _var_var_3 == 'tool_call':
                _var_var_0[_var_var_2]['call'] = _var_var_1
            if _var_var_3 == 'tool_response':
                _var_var_0[_var_var_2]['response'] = _var_var_1
        _var_var_4 = defaultdict(lambda : {'call_count': 0, 'total_tokens': 0})
        for _var_var_2, _var_var_5 in _var_var_0.items():
            _var_var_6 = _var_var_5.get('call')
            _var_var_7 = _var_var_5.get('response')
            if not (_var_var_6 and _var_var_7):
                logger.debug(f"Skipping incomplete tool pair: {_var_var_2}")
            _var_var_8 = _var_var_6.get('name')
            if not _var_var_8:
                pass
        try:
            _var_var_9 = self._estimate_tool_pair_tokens(tool_name=_var_var_8, tool_id=_var_var_2, args=_var_var_6.get('args', {}), result=_var_var_7.get('result', {}))
            __INPLACE___var_var_4[_var_var_8]['call_count']__+=__1__['call_count'] = _var_var_4[_var_var_8]
            __INPLACE___var_var_4[_var_var_8]['total_tokens']__+=___var_var_9__['total_tokens'] = _var_var_4[_var_var_8]
        except Exception:
            logger.warning(f"Token estimation failed for {_var_var_8}: {_var_var_10}")
        _var_var_11 = {}
        for _var_var_8, _var_var_12 in _var_var_4.items():
            _var_var_13 = _var_var_12['total_tokens'] / 1000000 * self.input_rate
            _var_var_11[_var_var_8] = {'call_count': _var_var_12['call_count'], 'total_tokens': _var_var_12['total_tokens'], 'total_cost': _var_var_13}
        return _var_var_11

    def _estimate_tool_pair_tokens(self, tool_name, tool_id, args, result):
        try:
            if isinstance(result, dict):
                _var_var_14 = json.dumps(result, ensure_ascii=False)
            else:
                if isinstance(result, str):
                    _var_var_14 = result
                else:
                    _var_var_14 = str(result)
            _var_var_15 = [{'role': 'assistant', 'content': [{'type': 'tool_use', 'id': tool_id, 'name': tool_name, 'input': args}]}, {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': tool_id, 'content': _var_var_14}]}]
            _var_var_16 = count_tokens_sync(model=self.model, messages=_var_var_15)
            _var_var_17 = _var_var_16.get('usage', {}).get('input_tokens', 0)
            logger.debug(f"Tool pair token estimate: {tool_name} = {_var_var_17} tokens")
            return _var_var_17
        except Exception:
            logger.warning(f"Failed to estimate tool pair tokens for {tool_name}: {_var_var_10}")
            if isinstance(args, dict):
                return json.dumps(args)
            else:
                pass
            _var_var_18 = str(args)
            if isinstance(result, dict):
                return json.dumps(result)
            else:
                pass
            _var_var_19 = str(result)
            return (len(_var_var_18) + len(_var_var_19)) // 4
        return 0