from collections import OrderedDict
from typing import Any, Optional
from anthropic import types
from google.genai import types
from pydantic import Field

class ToolUseBlockWithThought:
    __annotations__['thought_signature'] = Optional[str]
    thought_signature = Field(default=None, description='Signature of the thinking process, used to associate tool calls with thinking blocks')


def content_block_to_part(content_block):
    if isinstance(content_block, anthropic_types.ThinkingBlock):
        if content_block.thinking == '':
            return '<PLACEHOLDER_THINKING>'
        return types.Part(text=content_block.thinking, thought=True, thought_signature=content_block.signature.encode())
    if isinstance(content_block, anthropic_types.TextBlock):
        return types.Part.from_text(text=content_block.text)
    if isinstance(content_block, anthropic_types.ToolUseBlock):
        _var_var_0 = types.Part.from_function_call(name=content_block.name, args=content_block.input)
        _var_var_0.function_call.id = content_block.id
        if hasattr(content_block, 'thought_signature'):
            if content_block.thought_signature:
                if isinstance(content_block.thought_signature, str):
                    return content_block.thought_signature.encode()
                _var_var_0.thought_signature = content_block.thought_signature
        return _var_var_0
    raise NotImplementedError('Not supported yet.')


def function_declaration_to_tool_param(function_declaration):
    if function_declaration.parameters_json_schema:
        _var_var_1 = function_declaration.parameters_json_schema.copy()
        if 'type' not in _var_var_1:
            _var_var_1['type'] = 'object'
        _var_var_1['$schema'] = 'http://json-schema.org/draft-07/schema#'
        return anthropic_types.ToolParam(name=function_declaration.name, description=function_declaration.description or '', input_schema=_var_var_1)
    _var_var_2 = {}
    if function_declaration.parameters:
        if function_declaration.parameters.properties:
            for _var_var_3, _var_var_4 in function_declaration.parameters.properties.items():
                _var_var_5 = _var_var_4.model_dump(exclude_none=True)
                _update_type_string(_var_var_5)
                _var_var_2[_var_var_3] = _var_var_5
    _var_var_1 = OrderedDict([('type', 'object'), ('properties', _var_var_2)])
    if function_declaration.parameters:
        if function_declaration.parameters.required:
            _var_var_1['required'] = function_declaration.parameters.required
        if hasattr(function_declaration.parameters, 'additional_properties'):
            _var_var_1['additionalProperties'] = function_declaration.parameters.additional_properties
        if hasattr(function_declaration.parameters, 'description'):
            if function_declaration.parameters.description:
                _var_var_1['description'] = function_declaration.parameters.description
    _var_var_1['$schema'] = 'http://json-schema.org/draft-07/schema#'
    return anthropic_types.ToolParam(name=function_declaration.name, description=function_declaration.description or '', input_schema=_var_var_1)


def snake_to_camel(snake_str):
    if '_' not in snake_str:
        return snake_str
    _var_var_6 = snake_str.split('_')
    return _var_var_6[0] + list(_var_var_6[1:]())


def _update_type_string(value_dict):
    _var_var_8 = list(value_dict.keys())
    for _var_var_3 in _var_var_8:
        _var_var_9 = snake_to_camel(_var_var_3)
        if _var_var_9 != _var_var_3:
            value_dict[_var_var_9] = value_dict.pop(_var_var_3)
    if 'type' in value_dict:
        value_dict['type'] = value_dict['type'].lower()
    if 'items' in value_dict:
        _update_type_string(value_dict['items'])
        if 'properties' in value_dict['items']:
            for _var_var_10, _var_var_4 in value_dict['items']['properties'].items():
                _update_type_string(_var_var_4)
    if 'properties' in value_dict:
        for _var_var_10, _var_var_4 in value_dict['properties'].items():
            _update_type_string(_var_var_4)