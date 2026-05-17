import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Any
from collections import defaultdict
logger = logging.getLogger(__name__)

class LogAggregator:
    DEFAULT_INPUT_RATE = 3
    DEFAULT_OUTPUT_RATE = 15

    def __init__(self, input_rate, output_rate):
        self.input_rate = input_rate or self.DEFAULT_INPUT_RATE
        self.output_rate = output_rate or self.DEFAULT_OUTPUT_RATE

    def aggregate(self, session_id, log_dir):
        _var_var_0 = Path(log_dir)
        _var_var_1 = f"main_agent_traj_{session_id}.log"
        _var_var_2 = list(_var_var_0.glob(_var_var_1))
        if not _var_var_2:
            raise FileNotFoundError(f"未找到主日志文件: {_var_var_1}")
        _var_var_3 = str(_var_var_2[0])
        _var_var_4 = []
        _var_var_5 = _var_var_0 / f"sub_agent_{session_id}"
        if _var_var_5.exists():
            if _var_var_5.is_dir():
                for _var_var_6 in _var_var_5.glob('sub_agent_*.log'):
                    _var_var_4.extend(_var_var_6)
                    logger.info(f"找到 {len(_var_var_6)} 个新格式子日志文件")
            for _var_var_7 in _var_var_0.glob(f"subagent_*_{session_id}_*.log"):
                if _var_var_7:
                    _var_var_4.extend(_var_var_7)
                    logger.info(f"找到 {len(_var_var_7)} 个旧格式子日志文件")
                if not _var_var_4:
                    logger.info(f"未找到任何子日志文件（session_id: {session_id}）")
            return self.aggregate_from_paths(_var_var_3, _var_var_4)

    def aggregate_from_paths(self, main_log, sub_logs):
        sub_logs = sub_logs or []
        _var_var_9 = self._parse_log_file(main_log)
        for _var_var_10 in _var_var_9:
            for _var_var_11 in _var_var_9:
                if not _var_var_10 and _var_var_9:
                    _var_var_10 = _var_var_9
                    _var_var_11 = []
                if _var_var_10:
                    _var_var_12 = self._aggregate_logs(_var_var_10)
                    return list
                _var_var_12 = self._empty_result()
                _var_var_13 = []
                for _var_var_14 in sub_logs:
                    try:
                        _var_var_15 = self._parse_log_file(_var_var_14)
                        _var_var_13.extend(_var_var_15)
                    except Exception:
                        _var_var_16 = list
                        logger.warning(f"解析子日志失败 {_var_var_14}: {_var_var_16}")
                _var_var_13.extend(_var_var_11)
                _var_var_17 = defaultdict(list)
                for _var_var_18 in _var_var_13:
                    _var_var_19 = _var_var_18.get('agent_meta', {}).get('subagent_type', 'unknown')
                    _var_var_17[_var_var_19].append(_var_var_18)
                _var_var_20 = []
                for _var_var_19, _var_var_21 in _var_var_17.items():
                    _var_var_22 = self._aggregate_logs(_var_var_21)
                    _var_var_22['subagent_type'] = _var_var_19
                    _var_var_22['instance_count'] = len(_var_var_21)
                    _var_var_20.append(_var_var_22)
                _var_var_23 = []
                for _var_var_24 in _var_var_10:
                    _var_var_23.extend(_var_var_24.get('_tool_events', []))
                if _var_var_23:
                    _var_var_25 = None
                    for _var_var_24 in _var_var_10:
                        _var_var_26 = _var_var_24.get('agent_meta', {}).get('model')
                        if _var_var_26:
                            _var_var_25 = _var_var_26
                        else:
                            pass
                    if not _var_var_25:
                        _var_var_25 = 'claude-sonnet-4-5@20250929'
                        logger.debug(f"Main agent未检测到模型，使用默认值: {_var_var_25}")
                try:
                    from d_ifyrmg.f_n1t956sk import ToolTokenEstimator
                    _var_var_28 = ToolTokenEstimator(model=_var_var_25, input_rate=self.input_rate, output_rate=self.output_rate)
                    _var_var_29 = _var_var_28.estimate_from_events(_var_var_23)
                    _var_var_12.setdefault('cost', {})['by_tool_estimated'] = _var_var_29
                    logger.info(f"Main agent (model: {_var_var_25}) token estimation: {len(_var_var_29)} tools")
                except Exception:
                    logger.warning(f"Token estimation failed for main agent: {_var_var_16}")
        for _var_var_22 in _var_var_20:
            _var_var_19 = _var_var_22.get('subagent_type', 'unknown')
            _var_var_21 = _var_var_17[_var_var_19]
            _var_var_30 = []
            for _var_var_24 in _var_var_21:
                _var_var_30.extend(_var_var_24.get('_tool_events', []))
            if _var_var_30:
                _var_var_31 = None
                for _var_var_24 in _var_var_21:
                    _var_var_26 = _var_var_24.get('agent_meta', {}).get('model')
                    if _var_var_26:
                        _var_var_31 = _var_var_26
                    else:
                        pass
                if not _var_var_31:
                    _var_var_31 = 'claude-sonnet-4-5@20250929'
                    logger.debug(f"Subagent {_var_var_19} 未检测到模型，使用默认值: {_var_var_31}")
            try:
                from d_ifyrmg.f_n1t956sk import ToolTokenEstimator
                _var_var_28 = ToolTokenEstimator(model=_var_var_31, input_rate=self.input_rate, output_rate=self.output_rate)
                _var_var_32 = _var_var_28.estimate_from_events(_var_var_30)
                _var_var_22.setdefault('cost', {})['by_tool_estimated'] = _var_var_32
                logger.info(f"Subagent {_var_var_19} (model: {_var_var_31}) token estimation: {len(_var_var_32)} tools")
            except Exception:
                logger.warning(f"Token estimation failed for subagent {_var_var_19}: {_var_var_16}")
        for _var_var_24 in _var_var_10 + _var_var_13:
            _var_var_24.pop('_tool_events', None)
        _var_var_33 = _var_var_10 + _var_var_13
        _var_var_34 = self._aggregate_logs(_var_var_33)
        _var_var_34['scope'] = 'summary'
        if 'agent_meta' in _var_var_34:
            _var_var_34['agent_meta']['scope'] = 'summary'
            _var_var_34['agent_meta']['subagent_type'] = None
            _var_var_34['agent_meta'].pop('parent_tool_id', None)
            _var_var_34['agent_meta'].pop('parent_tool_ids', None)
            for _var_var_35 in _var_var_33:
                if len(_var_var_35) == 0:
                    _var_var_34['agent_meta']['model'] = None
                if len(_var_var_35) == 1:
                    _var_var_34['agent_meta']['model'] = list(_var_var_35)[0]
                _var_var_34['agent_meta']['model'] = sorted(list(_var_var_35))
                _var_var_34['agent_meta']['models_list'] = sorted(list(_var_var_35))
            _var_var_12['scope'] = 'main'
            return {'summary': _var_var_34, 'main': _var_var_12, 'subagents': _var_var_20}

    def _parse_log_file(self, log_path):
        with open(log_path, 'r', encoding='utf-8') as _var_var_38:
            _var_var_39 = _var_var_38.read()
        _var_var_40 = self._extract_tool_events_from_log(_var_var_39)
        _var_var_41 = self._extract_structured_json(_var_var_39)
        if _var_var_41:
            for _var_var_42 in _var_var_41:
                self._recalculate_cost(_var_var_42)
                self._fix_missing_tool_stats(_var_var_42)
                _var_var_42['_data_source'] = 'structured_json'
                _var_var_42['_tool_events'] = _var_var_40
            logger.info(f"从 {log_path} 提取了 {len(_var_var_41)} 个结构化 JSON 块")
            return _var_var_41
        logger.warning(f"日志 {log_path} 未找到结构化 JSON，使用正则解析")
        _var_var_42 = self._parse_log_content_regex(_var_var_39)
        _var_var_42['_data_source'] = 'regex_fallback'
        _var_var_42['_tool_events'] = _var_var_40
        return [_var_var_42]

    def _extract_structured_json(self, content):
        _var_var_43 = '^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2} - .+ - INFO - === STRUCTURED_SUMMARY_JSON_BEGIN ==='
        _var_var_44 = '^\\[\\d{2}:\\d{2}:\\d{2}\\] === STRUCTURED_SUMMARY_JSON_BEGIN ==='
        _var_var_45 = '^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2} - .+ - INFO - === STRUCTURED_SUMMARY_JSON_END ==='
        _var_var_46 = '^\\[\\d{2}:\\d{2}:\\d{2}\\] === STRUCTURED_SUMMARY_JSON_END ==='
        _var_var_47 = f"(?:{_var_var_43}|{_var_var_44})"
        _var_var_48 = f"(?:{_var_var_45}|{_var_var_46})"
        _var_var_49 = list(re.finditer(_var_var_47, content, re.MULTILINE))
        _var_var_50 = list(re.finditer(_var_var_48, content, re.MULTILINE))
        if not (_var_var_49 and _var_var_50):
            return []
        else:
            _var_var_51 = []
            _var_var_52 = set()
            for _var_var_53, _var_var_54 in enumerate(_var_var_49):
                _var_var_55 = None
                _var_var_56 = None
                for _var_var_57, _var_var_58 in enumerate(_var_var_50):
                    if _var_var_58.start() > _var_var_54.end():
                        if _var_var_57 not in _var_var_52:
                            _var_var_55 = _var_var_58
                            _var_var_56 = _var_var_57
                    else:
                        pass
                if not _var_var_55:
                    logger.debug(f"BEGIN #{_var_var_53 + 1} 之后没有可用的 END，跳过")
            _var_var_59 = content[_var_var_54.end():_var_var_55.start()]
            _var_var_60 = []
            for _var_var_61 in _var_var_59.split('\n'):
                _var_var_62 = re.match('^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2} - .+ - INFO - (.*)$', _var_var_61)
                if _var_var_62:
                    _var_var_60.append(_var_var_62.group(1))
                _var_var_62 = re.match('^\\[\\d{2}:\\d{2}:\\d{2}\\] (.*)$', _var_var_61)
                if _var_var_62:
                    _var_var_60.append(_var_var_62.group(1))
                if _var_var_61.strip():
                    _var_var_60.append(_var_var_61)
            _var_var_63 = '\n'.join(_var_var_60).strip()
            try:
                _var_var_42 = json.loads(_var_var_63)
                _var_var_51.append(_var_var_42)
                _var_var_52.add(_var_var_56)
                logger.info(f"成功提取结构化 JSON 块 #{len(_var_var_51)}（BEGIN #{_var_var_53 + 1} -> END #{_var_var_56 + 1}）")
            except json.JSONDecodeError:
                logger.warning(f"解析失败（BEGIN #{_var_var_53 + 1} -> END #{_var_var_56 + 1}）: {_var_var_16}")
        if not _var_var_51:
            logger.warning('未能提取任何结构化 JSON 块')
        else:
            pass
        logger.info(f"共提取 {len(_var_var_51)} 个结构化 JSON 块")
        return _var_var_51

    def _recalculate_cost(self, data):
        def _to_int(value):
            try:
                if isinstance(value, str):
                    return int(value)
                if isinstance(value, (int, float)):
                    return int(value)
            except (ValueError, TypeError):
                return 0
        _var_var_64 = _to_int
        _var_var_65 = data.get('tokens', {})
        if 'thinking' in _var_var_65:
            if _var_var_65['thinking'] is None:
                _var_var_65['thinking'] = 0
        _var_var_66 = _var_var_64(_var_var_65.get('input_prompt', 0))
        _var_var_67 = _var_var_64(_var_var_65.get('output', 0))
        _var_var_68 = _var_var_66 / 1000000 * self.input_rate
        _var_var_69 = _var_var_67 / 1000000 * self.output_rate
        _var_var_70 = _var_var_68 + _var_var_69
        data.setdefault('cost', {}).setdefault('total', {})
        data['cost']['total']['input_cost'] = _var_var_68
        data['cost']['total']['output_cost'] = _var_var_69
        data['cost']['total']['total_cost'] = _var_var_70
        _var_var_71 = data.get('cost', {}).get('by_tool', {})
        for _var_var_72, _var_var_73 in _var_var_71.items():
            if 'tool_result_tokens' in _var_var_73:
                _var_var_74 = _var_var_64(_var_var_73.get('tool_result_tokens', 0))
                _var_var_73['cost'] = _var_var_74 / 1000000 * self.output_rate
            _var_var_75 = _var_var_64(_var_var_73.get('input_tokens', 0))
            _var_var_76 = _var_var_64(_var_var_73.get('output_tokens', 0))
            _var_var_77 = _var_var_75 / 1000000 * self.input_rate
            _var_var_78 = _var_var_76 / 1000000 * self.output_rate
            _var_var_73['input_cost'] = _var_var_77
            _var_var_73['output_cost'] = _var_var_78
            _var_var_73['total_cost'] = _var_var_77 + _var_var_78

    def _fix_missing_tool_stats(self, data):
        _var_var_79 = data.get('tools', {})
        _var_var_80 = _var_var_79.get('by_name', {})
        _var_var_81 = data.get('cost', {}).get('by_tool', {})
        if not _var_var_80:
            if _var_var_81:
                logger.info('检测到旧日志格式（tools.by_name为空但cost.by_tool有数据），正在修复...')
                for _var_var_72 in _var_var_81.keys():
                    _var_var_80[_var_var_72] = {'calls': 1, 'success': 1, 'failed': 0, 'unknown': 0, 'success_rate': 100}
                _var_var_79['by_name'] = _var_var_80
                _var_var_79['totals']['calls'] = list(_var_var_80.values()())
                _var_var_79['totals']['success'] = list(_var_var_80.values()())
                _var_var_79['totals']['failed'] = list(_var_var_80.values()())
                _var_var_79['totals']['unknown'] = list(_var_var_80.values()())
                for _var_var_82 in _var_var_80.values():
                    if _var_var_82 > 0:
                        _var_var_79['totals']['success_rate'] = _var_var_79['totals']['success'] / _var_var_82 * 100
                    _var_var_79['totals']['success_rate'] = 0

    def _extract_tool_events_from_log(self, content):
        _var_var_84 = []
        def is_new_log_line(line):
            if re.match('^\\d{4}-\\d{2}-\\d{2}', line):
                return True
            if re.match('^\\[\\d{2}:\\d{2}:\\d{2}\\]', line):
                return True
            if re.match('^(\\[(TOOL_CALL|OK|FAIL|UNKNOWN|TOKEN|EVENT|META|START|SUMMARY)\\]|[🔧✅❌💬🪙📝📋🎯❓])', line):
                return True
            return False
        _var_var_85 = is_new_log_line
        def extract_content(line):
            _var_var_62 = re.match('^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2} - .+ - INFO - (.*)$', line)
            if _var_var_62:
                return _var_var_62.group(1).strip()
            _var_var_62 = re.match('^\\[\\d{2}:\\d{2}:\\d{2}\\] (.*)$', line)
            if _var_var_62:
                return _var_var_62.group(1).strip()
            return line.strip()
        _var_var_86 = extract_content
        _var_var_60 = content.split('\n')
        _var_var_87 = 0
        if _var_var_87 < len(_var_var_60):
            _var_var_61 = _var_var_60[_var_var_87]
            _var_var_88 = re.search('(?:\\[TOOL_CALL\\]|🔧 Tool call:)\\s*(.+)', _var_var_61)
            if _var_var_88:
                _var_var_72 = _var_var_88.group(1).strip()
                _var_var_89 = None
                _var_var_90 = None
                _var_var_91 = {}
                _var_var_92 = _var_var_87 + 1
                if _var_var_92 < len(_var_var_60):
                    if _var_var_92 < _var_var_87 + 15:
                        _var_var_93 = _var_var_60[_var_var_92]
                        _var_var_94 = re.search('Call ID:\\s*(.+)', _var_var_93)
                        if _var_var_94:
                            _var_var_89 = _var_var_94.group(1).strip()
                        _var_var_95 = re.search('Parent Tool ID:\\s*(.+)', _var_var_93)
                        if _var_var_95:
                            _var_var_90 = _var_var_95.group(1).strip()
                        _var_var_96 = re.search('Args:\\s*(\\{.*)', _var_var_93)
                        if _var_var_96:
                            if _var_var_96.group(1).strip():
                                try:
                                    _var_var_97 = [_var_var_96.group(1)]
                                    _var_var_98 = _var_var_92 + 1
                                    if _var_var_98 < len(_var_var_60):
                                        if _var_var_85(_var_var_60[_var_var_98]):
                                            pass
                                        else:
                                            _var_var_97.append(_var_var_60[_var_var_98])
                                            _var_var_98 += 1
                                            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 69 (to 908)  (offset 1044)
                                    _var_var_63 = '\n'.join(_var_var_97)
                                    _var_var_63 = re.sub('^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2} - .+ - INFO - ', '', _var_var_63, flags=re.MULTILINE)
                                    _var_var_63 = re.sub('^\\[\\d{2}:\\d{2}:\\d{2}\\] ', '', _var_var_63, flags=re.MULTILINE)
                                    _var_var_91 = json.loads(_var_var_63)
                                    return _var_var_98 < len(_var_var_60)
                                except json.JSONDecodeError:
                                    logger.debug(f"Failed to parse tool call args: {_var_var_16}")
                                    _var_var_91 = {}
                        else:
                            if re.search('Args:\\s*$', _var_var_93):
                                _var_var_98 = _var_var_92 + 1
                                if _var_var_98 < len(_var_var_60):
                                    _var_var_97 = []
                                    if _var_var_98 < len(_var_var_60):
                                        _var_var_99 = _var_var_60[_var_var_98]
                                        if _var_var_85(_var_var_99):
                                            pass
                                        content = _var_var_86(_var_var_99)
                                        if content:
                                            _var_var_97.append(content)
                                        else:
                                            pass
                                        _var_var_98 += 1
                                        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 80 (to 1520)  (offset 1678)
                                    else:
                                        pass
                                    if _var_var_97:
                                        try:
                                            _var_var_63 = '\n'.join(_var_var_97)
                                            _var_var_91 = json.loads(_var_var_63)
                                            return _var_var_98 < len(_var_var_60)
                                        except json.JSONDecodeError:
                                            logger.debug(f"Failed to parse tool call args (multi-line): {_var_var_16}")
                                            _var_var_91 = {}
                                    else:
                                        return _var_var_98 < len(_var_var_60)
                            else:
                                pass
                            _var_var_92 += 1
                            if _var_var_92 < len(_var_var_60):
                                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 768 (to 422)  (offset 1954)
                _var_var_84.append({'type': 'tool_call', 'name': _var_var_72, 'tool_id': _var_var_89 or _var_var_90 or 'unknown', 'args': _var_var_91})
            _var_var_100 = re.search('(?:\\[(OK|FAIL|UNKNOWN)\\]|([✅❌❓])) Tool response:\\s*(.+)', _var_var_61)
            if _var_var_100:
                _var_var_72 = _var_var_100.group(3).strip()
                _var_var_89 = None
                _var_var_90 = None
                _var_var_101 = {}
                _var_var_92 = _var_var_87 + 1
                if _var_var_92 < len(_var_var_60):
                    if _var_var_92 < _var_var_87 + 15:
                        _var_var_93 = _var_var_60[_var_var_92]
                        _var_var_102 = re.search('Response ID:\\s*(.+)', _var_var_93)
                        if _var_var_102:
                            _var_var_89 = _var_var_102.group(1).strip()
                        _var_var_95 = re.search('Parent Tool ID:\\s*(.+)', _var_var_93)
                        if _var_var_95:
                            _var_var_90 = _var_var_95.group(1).strip()
                        _var_var_103 = re.search('Result:\\s*(\\{.*)', _var_var_93)
                        if _var_var_103:
                            if _var_var_103.group(1).strip():
                                try:
                                    _var_var_97 = [_var_var_103.group(1)]
                                    _var_var_98 = _var_var_92 + 1
                                    if _var_var_98 < len(_var_var_60):
                                        if _var_var_85(_var_var_60[_var_var_98]):
                                            return _var_var_92 < _var_var_87 + 15
                                        else:
                                            _var_var_97.append(_var_var_60[_var_var_98])
                                            _var_var_98 += 1
                                            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 69 (to 2712)  (offset 2848)
                                    _var_var_63 = '\n'.join(_var_var_97)
                                    _var_var_63 = re.sub('^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2} - .+ - INFO - ', '', _var_var_63, flags=re.MULTILINE)
                                    _var_var_63 = re.sub('^\\[\\d{2}:\\d{2}:\\d{2}\\] ', '', _var_var_63, flags=re.MULTILINE)
                                    _var_var_101 = json.loads(_var_var_63)
                                    return _var_var_98 < len(_var_var_60)
                                except json.JSONDecodeError:
                                    _var_var_101 = _var_var_103.group(1).strip()
                        else:
                            _var_var_104 = re.search('Result:\\s*(.+)', _var_var_93)
                            if _var_var_104:
                                if _var_var_104.group(1).strip():
                                    _var_var_101 = _var_var_104.group(1).strip()
                                    return _var_var_92 < _var_var_87 + 15
                            if re.search('Result:\\s*$', _var_var_93):
                                _var_var_98 = _var_var_92 + 1
                                if _var_var_98 < len(_var_var_60):
                                    _var_var_97 = []
                                    if _var_var_98 < len(_var_var_60):
                                        _var_var_99 = _var_var_60[_var_var_98]
                                        if _var_var_85(_var_var_99):
                                            return _var_var_92 < _var_var_87 + 15
                                        content = _var_var_86(_var_var_99)
                                        if content:
                                            _var_var_97.append(content)
                                            return _var_var_92 < _var_var_87 + 15
                                        _var_var_98 += 1
                                        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 80 (to 3532)  (offset 3690)
                                    if _var_var_97:
                                        try:
                                            _var_var_63 = '\n'.join(_var_var_97)
                                            _var_var_101 = json.loads(_var_var_63)
                                            return _var_var_98 < len(_var_var_60)
                                        except json.JSONDecodeError:
                                            _var_var_101 = '\n'.join(_var_var_97)
                                    else:
                                        return _var_var_92 < _var_var_87 + 15
                            else:
                                pass
                            _var_var_92 += 1
                            if _var_var_92 < len(_var_var_60):
                                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 855 (to 2226)  (offset 3932)
                _var_var_84.append({'type': 'tool_response', 'name': _var_var_72, 'tool_id': _var_var_89 or _var_var_90 or 'unknown', 'result': _var_var_101})
            _var_var_87 += 1
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 1924 (to 198)  (offset 4042)
        logger.debug(f"Extracted {len(_var_var_84)} tool events from log")
        return _var_var_84

    def _parse_log_content_regex(self, content):
        _var_var_101 = {'agent_meta': {}, 'tokens': {'input_prompt': 0, 'output': 0, 'total': 0, 'thinking': 0, 'cache_creation': 0, 'cache_read': 0, 'cache_hit_rate': 0}, 'tools': {'totals': {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0, 'success_rate': 0}, 'by_name': {}}, 'cost': {'total': {'input_cost': 0, 'output_cost': 0, 'total_cost': 0}, 'by_tool': {}}}
        _var_var_105 = '(?:\\[TOKEN\\]|🪙).*?prompt=(\\d+).*?(?:output|candidates)=(\\d+).*?total=(\\d+)(?:.*?thinking=(\\d+))?(?:.*?cache_creation=(\\d+))?(?:.*?cache_read=(\\d+))?'
        _var_var_106 = re.findall(_var_var_105, content)
        for _var_var_62 in _var_var_106:
            __INPLACE___var_var_101['tokens']['input_prompt']__+=__int(_var_var_62[0])__['input_prompt'] = _var_var_101['tokens']
            __INPLACE___var_var_101['tokens']['output']__+=__int(_var_var_62[1])__['output'] = _var_var_101['tokens']
            __INPLACE___var_var_101['tokens']['total']__+=__int(_var_var_62[2])__['total'] = _var_var_101['tokens']
            if _var_var_62[3]:
                __INPLACE___var_var_101['tokens']['thinking']__+=__int(_var_var_62[3])__['thinking'] = _var_var_101['tokens']
            if _var_var_62[4]:
                __INPLACE___var_var_101['tokens']['cache_creation']__+=__int(_var_var_62[4])__['cache_creation'] = _var_var_101['tokens']
            if _var_var_62[5]:
                __INPLACE___var_var_101['tokens']['cache_read']__+=__int(_var_var_62[5])__['cache_read'] = _var_var_101['tokens']
        _var_var_107 = _var_var_101['tokens']['input_prompt'] + _var_var_101['tokens']['cache_creation'] + _var_var_101['tokens']['cache_read']
        if _var_var_107 > 0:
            _var_var_101['tokens']['cache_hit_rate'] = _var_var_101['tokens']['cache_read'] / _var_var_107 * 100
        if _var_var_101['tokens']['input_prompt'] == 0:
            if _var_var_101['tokens']['output'] == 0:
                _var_var_108 = ['Total prompt tokens:\\s*(\\d+)', 'Total candidates tokens:\\s*(\\d+)', 'Total usage tokens:\\s*(\\d+)', 'Thinking tokens used:\\s*(\\d+)', 'Cache creation tokens:\\s*(\\d+)', 'Cache read tokens:\\s*(\\d+)']
                for _var_var_87, _var_var_109 in enumerate(_var_var_108):
                    _var_var_62 = re.search(_var_var_109, content)
                    if _var_var_62:
                        _var_var_110 = int(_var_var_62.group(1))
                        if _var_var_87 == 0:
                            _var_var_101['tokens']['input_prompt'] = _var_var_110
                        if _var_var_87 == 1:
                            _var_var_101['tokens']['output'] = _var_var_110
                        if _var_var_87 == 2:
                            _var_var_101['tokens']['total'] = _var_var_110
                        if _var_var_87 == 3:
                            _var_var_101['tokens']['thinking'] = _var_var_110
                        if _var_var_87 == 4:
                            _var_var_101['tokens']['cache_creation'] = _var_var_110
                        if _var_var_87 == 5:
                            _var_var_101['tokens']['cache_read'] = _var_var_110
                _var_var_107 = _var_var_101['tokens']['input_prompt'] + _var_var_101['tokens']['cache_creation'] + _var_var_101['tokens']['cache_read']
                if _var_var_107 > 0:
                    _var_var_101['tokens']['cache_hit_rate'] = _var_var_101['tokens']['cache_read'] / _var_var_107 * 100
        _var_var_111 = '(?:\\[TOOL_CALL\\]|🔧 Tool call:)\\s*(.+?)(?:\\n|$)'
        for _var_var_112 in re.findall(_var_var_111, content, re.MULTILINE):
            _var_var_113 = '(?:\\[(OK|FAIL|UNKNOWN)\\]|([✅❌❓])) Tool response:\\s*(.+?)(?:\\n|$)'
            _var_var_114 = re.findall(_var_var_113, content, re.MULTILINE)
            _var_var_115 = []
            for _var_var_62 in _var_var_114:
                _var_var_116 = list
                if _var_var_116:
                    _var_var_115.append((_var_var_116, _var_var_72.strip()))
                if _var_var_117:
                    _var_var_118 = {'✅': 'OK', '❌': 'FAIL', '❓': 'UNKNOWN'}
                    _var_var_115.append((_var_var_118.get(_var_var_117, 'UNKNOWN'), _var_var_72.strip()))
            _var_var_119 = defaultdict(lambda : {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0, 'success_rate': 0})
            for _var_var_117, _var_var_72, _var_var_72 in _var_var_112:
                __INPLACE___var_var_119[_var_var_72]['calls']__+=__1__['calls'] = _var_var_119[_var_var_72]
            for _var_var_120, _var_var_72 in _var_var_115:
                if _var_var_120 == 'OK':
                    __INPLACE___var_var_119[_var_var_72]['success']__+=__1__['success'] = _var_var_119[_var_var_72]
                if _var_var_120 == 'FAIL':
                    __INPLACE___var_var_119[_var_var_72]['failed']__+=__1__['failed'] = _var_var_119[_var_var_72]
                __INPLACE___var_var_119[_var_var_72]['unknown']__+=__1__['unknown'] = _var_var_119[_var_var_72]
            _var_var_121 = re.finditer('(?:\\[(OK|FAIL|UNKNOWN)\\]|([✅❌❓])) Tool response:\\s*(.+?)\\n.*?Result:.*?"is_error":\\s*(true|false)', content, re.DOTALL)
            for _var_var_62 in _var_var_121:
                _var_var_116 = _var_var_62.group(1)
                _var_var_117 = _var_var_62.group(2)
                _var_var_72 = _var_var_62.group(3).strip()
                _var_var_122 = _var_var_62.group(4)
                if _var_var_116:
                    _var_var_120 = _var_var_116
                else:
                    if _var_var_117:
                        _var_var_118 = {'✅': 'OK', '❌': 'FAIL', '❓': 'UNKNOWN'}
                        _var_var_120 = _var_var_118.get(_var_var_117, 'UNKNOWN')
                    else:
                        _var_var_120 = 'UNKNOWN'
                if _var_var_120 == 'UNKNOWN':
                    if _var_var_72 in _var_var_119:
                        __INPLACE___var_var_119[_var_var_72]['unknown']__-=__1__['unknown'] = _var_var_119[_var_var_72]
                        if _var_var_122 == 'true':
                            __INPLACE___var_var_119[_var_var_72]['failed']__+=__1__['failed'] = _var_var_119[_var_var_72]
                        __INPLACE___var_var_119[_var_var_72]['success']__+=__1__['success'] = _var_var_119[_var_var_72]
            for _var_var_72, _var_var_123 in _var_var_119.items():
                _var_var_124 = _var_var_123['success'] + _var_var_123['failed'] + _var_var_123['unknown']
                if _var_var_123['calls'] > _var_var_124:
                    __INPLACE___var_var_123['unknown']__+=___var_var_123['calls'] - _var_var_124__['unknown'] = _var_var_123
            for _var_var_123 in _var_var_119.values():
                _var_var_82 = _var_var_123['success'] + _var_var_123['failed']
                if _var_var_82 > 0:
                    _var_var_123['success_rate'] = _var_var_123['success'] / _var_var_82 * 100
                _var_var_123['success_rate'] = 0
            _var_var_101['tools']['by_name'] = dict(_var_var_119)
            _var_var_101['tools']['totals']['calls'] = list(_var_var_119.values()())
            _var_var_101['tools']['totals']['success'] = list(_var_var_119.values()())
            _var_var_101['tools']['totals']['failed'] = list(_var_var_119.values()())
            _var_var_101['tools']['totals']['unknown'] = list(_var_var_119.values()())
            for _var_var_82 in _var_var_119.values():
                if _var_var_82 > 0:
                    _var_var_101['tools']['totals']['success_rate'] = _var_var_101['tools']['totals']['success'] / _var_var_82 * 100
                else:
                    _var_var_101['tools']['totals']['success_rate'] = 0
                _var_var_101['cost']['total']['input_cost'] = _var_var_101['tokens']['input_prompt'] / 1000000 * self.input_rate
                _var_var_101['cost']['total']['output_cost'] = _var_var_101['tokens']['output'] / 1000000 * self.output_rate
                _var_var_101['cost']['total']['total_cost'] = _var_var_101['cost']['total']['input_cost'] + _var_var_101['cost']['total']['output_cost']
                return _var_var_101

    def _aggregate_logs(self, logs):
        if not logs:
            return self._empty_result()
        if len(logs) == 1:
            return logs[0]
        _var_var_126 = {'agent_meta': {}, 'tokens': {'input_prompt': 0, 'output': 0, 'total': 0, 'thinking': 0, 'cache_creation': 0, 'cache_read': 0, 'cache_hit_rate': 0}, 'tools': {'totals': {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0, 'success_rate': 0}, 'by_name': {}}, 'cost': {'total': {'input_cost': 0, 'output_cost': 0, 'total_cost': 0}, 'by_tool': {}}}
        if logs:
            _var_var_127 = logs[0].get('agent_meta', {})
            _var_var_126['agent_meta'] = {'scope': _var_var_127.get('scope'), 'subagent_type': _var_var_127.get('subagent_type'), 'model': _var_var_127.get('model')}
            for _var_var_128 in logs:
                if len(_var_var_128) == 1:
                    _var_var_126['agent_meta']['parent_tool_id'] = _var_var_128[0]
                    return list
                if len(_var_var_128) > 1:
                    _var_var_126['agent_meta']['parent_tool_ids'] = _var_var_128
                    _var_var_126['agent_meta']['parent_tool_id'] = None
                    return list
                _var_var_126['agent_meta']['parent_tool_id'] = None
            for _var_var_37 in logs:
                _var_var_65 = _var_var_37.get('tokens', {})
                __INPLACE___var_var_126['tokens']['input_prompt']__+=___var_var_65.get('input_prompt', 0)__['input_prompt'] = _var_var_126['tokens']
                __INPLACE___var_var_126['tokens']['output']__+=___var_var_65.get('output', 0)__['output'] = _var_var_126['tokens']
                __INPLACE___var_var_126['tokens']['total']__+=___var_var_65.get('total', 0)__['total'] = _var_var_126['tokens']
                __INPLACE___var_var_126['tokens']['thinking']__+=___var_var_65.get('thinking', 0) or 0__['thinking'] = _var_var_126['tokens']
                __INPLACE___var_var_126['tokens']['cache_creation']__+=___var_var_65.get('cache_creation', 0)__['cache_creation'] = _var_var_126['tokens']
                __INPLACE___var_var_126['tokens']['cache_read']__+=___var_var_65.get('cache_read', 0)__['cache_read'] = _var_var_126['tokens']
            _var_var_107 = _var_var_126['tokens']['input_prompt'] + _var_var_126['tokens']['cache_creation'] + _var_var_126['tokens']['cache_read']
            if _var_var_107 > 0:
                _var_var_126['tokens']['cache_hit_rate'] = _var_var_126['tokens']['cache_read'] / _var_var_107 * 100
            _var_var_129 = defaultdict(lambda : {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0, 'success_rate': 0})
            for _var_var_37 in logs:
                _var_var_130 = _var_var_37.get('tools', {})
                _var_var_80 = _var_var_130.get('by_name', {})
                for _var_var_72, _var_var_123 in _var_var_80.items():
                    __INPLACE___var_var_129[_var_var_72]['calls']__+=___var_var_123.get('calls', 0)__['calls'] = _var_var_129[_var_var_72]
                    __INPLACE___var_var_129[_var_var_72]['success']__+=___var_var_123.get('success', 0)__['success'] = _var_var_129[_var_var_72]
                    __INPLACE___var_var_129[_var_var_72]['failed']__+=___var_var_123.get('failed', 0)__['failed'] = _var_var_129[_var_var_72]
                    __INPLACE___var_var_129[_var_var_72]['unknown']__+=___var_var_123.get('unknown', 0)__['unknown'] = _var_var_129[_var_var_72]
            for _var_var_72, _var_var_123 in _var_var_129.items():
                _var_var_82 = _var_var_123['success'] + _var_var_123['failed']
                if _var_var_82 > 0:
                    _var_var_123['success_rate'] = _var_var_123['success'] / _var_var_82 * 100
                _var_var_123['success_rate'] = 0
            _var_var_126['tools']['by_name'] = dict(_var_var_129)
            _var_var_126['tools']['totals']['calls'] = list(_var_var_129.values()())
            _var_var_126['tools']['totals']['success'] = list(_var_var_129.values()())
            _var_var_126['tools']['totals']['failed'] = list(_var_var_129.values()())
            _var_var_126['tools']['totals']['unknown'] = list(_var_var_129.values()())
            for _var_var_82 in _var_var_129.values():
                if _var_var_82 > 0:
                    _var_var_126['tools']['totals']['success_rate'] = _var_var_126['tools']['totals']['success'] / _var_var_82 * 100
                _var_var_131 = defaultdict(lambda : {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0, 'success_rate': 0})
                _var_var_132 = defaultdict(lambda : {'attributed_calls': 0, 'tool_result_tokens': 0, 'cost': 0})
                _var_var_133 = False
                _var_var_134 = False
                for _var_var_37 in logs:
                    _var_var_135 = _var_var_37.get('cost', {})
                    _var_var_71 = _var_var_135.get('by_tool', {})
                    for _var_var_72, _var_var_136 in _var_var_71.items():
                        if 'tool_result_tokens' in _var_var_136:
                            _var_var_133 = True
                            __INPLACE___var_var_131[_var_var_72]['attributed_calls']__+=___var_var_136.get('attributed_calls', 0)__['attributed_calls'] = _var_var_131[_var_var_72]
                            __INPLACE___var_var_131[_var_var_72]['tool_result_tokens']__+=___var_var_136.get('tool_result_tokens', 0)__['tool_result_tokens'] = _var_var_131[_var_var_72]
                            __INPLACE___var_var_131[_var_var_72]['cost']__+=___var_var_136.get('cost', 0)__['cost'] = _var_var_131[_var_var_72]
                        _var_var_134 = True
                        __INPLACE___var_var_132[_var_var_72]['input_tokens']__+=___var_var_136.get('input_tokens', 0)__['input_tokens'] = _var_var_132[_var_var_72]
                        __INPLACE___var_var_132[_var_var_72]['output_tokens']__+=___var_var_136.get('output_tokens', 0)__['output_tokens'] = _var_var_132[_var_var_72]
                        __INPLACE___var_var_132[_var_var_72]['total_tokens']__+=___var_var_136.get('total_tokens', 0)__['total_tokens'] = _var_var_132[_var_var_72]
                        __INPLACE___var_var_132[_var_var_72]['cache_creation_tokens']__+=___var_var_136.get('cache_creation_tokens', 0)__['cache_creation_tokens'] = _var_var_132[_var_var_72]
                        __INPLACE___var_var_132[_var_var_72]['cache_read_tokens']__+=___var_var_136.get('cache_read_tokens', 0)__['cache_read_tokens'] = _var_var_132[_var_var_72]
                        __INPLACE___var_var_132[_var_var_72]['input_cost']__+=___var_var_136.get('input_cost', 0)__['input_cost'] = _var_var_132[_var_var_72]
                        __INPLACE___var_var_132[_var_var_72]['output_cost']__+=___var_var_136.get('output_cost', 0)__['output_cost'] = _var_var_132[_var_var_72]
                        __INPLACE___var_var_132[_var_var_72]['total_cost']__+=___var_var_136.get('total_cost', 0)__['total_cost'] = _var_var_132[_var_var_72]
                if _var_var_133:
                    if not _var_var_134:
                        _var_var_126['cost']['by_tool'] = dict(_var_var_131)
                else:
                    pass
                if _var_var_134:
                    if not _var_var_133:
                        _var_var_126['cost']['by_tool'] = dict(_var_var_132)
                else:
                    pass
                if _var_var_133 and _var_var_134:
                    _var_var_137 = dict(_var_var_131)
                    for _var_var_72, _var_var_138 in _var_var_132.items():
                        if _var_var_72 not in _var_var_137:
                            _var_var_137[_var_var_72] = {'attributed_calls': 0, 'tool_result_tokens': _var_var_138.get('output_tokens', 0), 'cost': _var_var_138.get('output_cost', 0)}
                    _var_var_126['cost']['by_tool'] = _var_var_137
                _var_var_139 = defaultdict(lambda : {'input_tokens': 0, 'output_tokens': 0, 'total_tokens': 0, 'cache_creation_tokens': 0, 'cache_read_tokens': 0, 'input_cost': 0, 'output_cost': 0, 'total_cost': 0})
                for _var_var_37 in logs:
                    _var_var_135 = _var_var_37.get('cost', {})
                    _var_var_140 = _var_var_135.get('by_tool_estimated', {})
                    for _var_var_72, _var_var_141 in _var_var_140.items():
                        __INPLACE___var_var_139[_var_var_72]['call_count']__+=___var_var_141.get('call_count', 0)__['call_count'] = _var_var_139[_var_var_72]
                        __INPLACE___var_var_139[_var_var_72]['total_tokens']__+=___var_var_141.get('total_tokens', 0)__['total_tokens'] = _var_var_139[_var_var_72]
                        __INPLACE___var_var_139[_var_var_72]['total_cost']__+=___var_var_141.get('total_cost', 0)__['total_cost'] = _var_var_139[_var_var_72]
                if _var_var_139:
                    _var_var_126['cost']['by_tool_estimated'] = dict(_var_var_139)
                for _var_var_37 in logs:
                    _var_var_135 = _var_var_37.get('cost', {})
                    _var_var_70 = _var_var_135.get('total', {})
                    __INPLACE___var_var_126['cost']['total']['input_cost']__+=___var_var_70.get('input_cost', 0)__['input_cost'] = _var_var_126['cost']['total']
                    __INPLACE___var_var_126['cost']['total']['output_cost']__+=___var_var_70.get('output_cost', 0)__['output_cost'] = _var_var_126['cost']['total']
                    __INPLACE___var_var_126['cost']['total']['total_cost']__+=___var_var_70.get('total_cost', 0)__['total_cost'] = _var_var_126['cost']['total']
                for _var_var_142 in logs:
                    if len(_var_var_142) == 1:
                        _var_var_126['_data_source'] = list(_var_var_142)[0]
                    if _var_var_142:
                        _var_var_126['_data_source'] = 'aggregated'
                    return _var_var_126

    def _empty_result(self):
        return {'agent_meta': {}, 'tokens': {'input_prompt': 0, 'output': 0, 'total': 0, 'thinking': 0, 'cache_creation': 0, 'cache_read': 0, 'cache_hit_rate': 0}, 'tools': {'totals': {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0, 'success_rate': 0}, 'by_name': {}}, 'cost': {'total': {'input_cost': 0, 'output_cost': 0, 'total_cost': 0}, 'by_tool': {}}}


def aggregate(session_id, log_dir):
    _var_var_143 = LogAggregator()
    return _var_var_143.aggregate(session_id, log_dir)


def aggregate_from_paths(main_log, sub_logs):
    _var_var_143 = LogAggregator()
    return _var_var_143.aggregate_from_paths(main_log, sub_logs)