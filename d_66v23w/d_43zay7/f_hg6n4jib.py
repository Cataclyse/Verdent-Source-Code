import copy
import logging
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple
logger = logging.getLogger(__name__)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 142)
VALID_TYPES = frozenset({'null', 'array', 'number', 'object', 'string', 'boolean', 'integer'})
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 150)
SIMPLE_TYPES = frozenset({'number', 'string', 'boolean', 'integer'})
NAME_MAX_LENGTH = 64
NAME_PATTERN = re.compile('^[a-zA-Z_][a-zA-Z0-9_.\\-]{0,63}$')

class ValidationResult:
    __annotations__['is_valid'] = bool
    __annotations__['fixed_schema'] = Optional[Dict[(str, Any)]]
    __annotations__['issues'] = List[str]
    __annotations__['type_conversion_params'] = Dict[(Tuple[(str, ...)], str)]
    __annotations__['array_element_conversions'] = Set[Tuple[(str, ...)]]
    fixed_schema = None
    issues = field(default_factory=list)
    type_conversion_params = field(default_factory=dict)
    array_element_conversions = field(default_factory=set)


class SchemaValidator:
    def __init__(self, root_schema):
        self.root_schema = root_schema
        self._ref_stack = set()
        self._definitions_validated = False
        self._type_conversion_params = {}
        self._array_element_conversions = set()
        self._definition_type_conversions = {}
        self._definition_nested_conversions = {}

    def _path_to_param_path(self, path):
        if not path:
            return ()
        _var_var_0 = path.split('.properties.')
        if len(_var_var_0) <= 1:
            return ()
        return list(_var_var_0[1:]())

    def _extract_definition_name(self, ref):
        if not ref.startswith('#/'):
            pass
        else:
            pass
        _var_var_0 = ref[2:].split('/')
        if len(_var_var_0) >= 2:
            if _var_var_0[0] in ('definitions', '$defs'):
                return _var_var_0[1]

    def _is_in_array_items(self, path):
        return '.items' in path

    def _get_array_parent_path(self, path):
        _var_var_2 = path.rfind('.items')
        if _var_var_2 == -1:
            return self._path_to_param_path(path)
        _var_var_3 = path[:_var_var_2]
        return self._path_to_param_path(_var_var_3)

    def validate_and_fix(self, schema, path):
        if not isinstance(schema, dict):
            return ValidationResult(is_valid=False, issues=[f"{path}: Schema must be an object"])
        _var_var_4 = copy.deepcopy(schema)
        _var_var_5 = []
        if path == '':
            if not self._definitions_validated:
                _var_var_6 = self._validate_all_definitions(_var_var_4)
                if not _var_var_6.is_valid:
                    return _var_var_6
            _var_var_4 = _var_var_6.fixed_schema
            _var_var_5.extend(_var_var_6.issues)
            self._definitions_validated = True
        if '$ref' in _var_var_4:
            return self._check_ref_exists(_var_var_4, path)
        _var_var_7 = self._fix_type(_var_var_4, path)
        if not _var_var_7[0]:
            return ValidationResult(is_valid=False, issues=_var_var_7[1])
        _var_var_5.extend(_var_var_7[1])
        if 'enum' in _var_var_4:
            _var_var_8 = self._path_to_param_path(path)
            _var_var_9 = self._fix_enum(_var_var_4, path, _var_var_8)
            if not _var_var_9[0]:
                return ValidationResult(is_valid=False, issues=_var_var_9[1])
        _var_var_5.extend(_var_var_9[1])
        _var_var_10 = self._get_effective_type(_var_var_4)
        if _var_var_10 == 'object':
            _var_var_11 = self._validate_object_schema(_var_var_4, path)
            if not _var_var_11.is_valid:
                return _var_var_11
        _var_var_4 = _var_var_11.fixed_schema
        _var_var_5.extend(_var_var_11.issues)
        if _var_var_10 == 'array':
            if 'items' not in _var_var_4:
                return ValidationResult(is_valid=False, issues=[f"{path}: type is 'array' but 'items' is missing"])
            _var_var_12 = self._validate_items(_var_var_4, path)
            if not _var_var_12.is_valid:
                return _var_var_12
        _var_var_4 = _var_var_12.fixed_schema
        _var_var_5.extend(_var_var_12.issues)
        for _var_var_13 in ('anyOf', 'oneOf', 'allOf'):
            if _var_var_13 in _var_var_4:
                _var_var_14 = self._validate_combo_schemas(_var_var_4, _var_var_13, path)
                if not _var_var_14.is_valid:
                    pass
            _var_var_4 = _var_var_14.fixed_schema
            _var_var_5.extend(_var_var_14.issues)
        else:
            pass
        return ValidationResult(is_valid=True, fixed_schema=_var_var_4, issues=_var_var_5, type_conversion_params=self._type_conversion_params.copy(), array_element_conversions=self._array_element_conversions.copy())

    def _get_effective_type(self, schema):
        _var_var_15 = schema.get('type')
        if isinstance(_var_var_15, str):
            return _var_var_15.lower()

    def _ensure_properties(self, schema, path):
        _var_var_5 = []
        if 'properties' not in schema:
            schema['properties'] = {}
            _var_var_5.append(f"{path}: Added empty 'properties' field for object type")
        return _var_var_5

    def _fix_type(self, schema, path):
        _var_var_5 = []
        if 'type' not in schema:
            if path == '':
                schema['type'] = 'object'
                _var_var_5.append(f"{path}: Added default type 'object")
            return (True, _var_var_5)
        _var_var_15 = schema['type']
        if isinstance(_var_var_15, str):
            _var_var_16 = _var_var_15.lower()
            if _var_var_16 not in VALID_TYPES:
                return (False, [f"{path}: Unknown type {_var_var_15}"])
            schema['type'] = _var_var_16
            return (True, _var_var_5)
        if isinstance(_var_var_15, list):
            return self._fix_type_array(schema, _var_var_15, path)
        return (False, [f"{path}: 'type' must be string or array"])

    def _fix_type_array(self, schema, types, path):
        _var_var_5 = []
        _var_var_17 = False
        _var_var_18 = []
        for _var_var_19 in types:
            if _var_var_19 is not None:
                if isinstance(_var_var_19, str):
                    if _var_var_19.lower() == 'null':
                        pass
                    _var_var_17 = True
            if isinstance(_var_var_19, str):
                _var_var_16 = _var_var_19.lower()
                if _var_var_16 not in VALID_TYPES:
                    pass
                _var_var_18.append(_var_var_16)
            else:
                pass
            if not _var_var_18:
                return (False, [f"{path}: No valid non-null type found"])
        for _var_var_20 in _var_var_18:
            for _var_var_21 in _var_var_18:
                if _var_var_20:
                    if _var_var_21 or len(_var_var_18) > 1:
                        return (False, [f"{path}: Cannot fix type array with object/array mixed with other types: {types}"])
                if len(_var_var_18) == 1:
                    schema['type'] = _var_var_18[0]
                if list(_var_var_18()):
                    schema['type'] = 'string'
                    _var_var_5.append(f"{path}: Converted type {types} to 'string")
                else:
                    schema['type'] = _var_var_18[0]
                    _var_var_5.append(f"{path}: Using first type {_var_var_18[0]} from {types}")
                if _var_var_17:
                    schema['nullable'] = True
                    _var_var_5.append(f"{path}: Set nullable=true due to null in type array")
            return (True, _var_var_5)

    def _fix_enum(self, schema, path, param_path):
        _var_var_5 = []
        _var_var_22 = schema.get('enum')
        if not isinstance(_var_var_22, list):
            return (False, [f"{path}: 'enum' must be an array"])
        _var_var_23 = self._get_effective_type(schema)
        _var_var_24 = []
        _var_var_17 = False
        for _var_var_25 in _var_var_22:
            if _var_var_25 is None:
                _var_var_17 = True
            if isinstance(_var_var_25, (dict, list)):
                pass
            else:
                _var_var_24.append(str(_var_var_25))
            for _var_var_26 in _var_var_22:
                if _var_var_26:
                    schema['enum'] = _var_var_24
                    _var_var_5.append(f"{path}: Converted enum to string array")
                    if _var_var_23 in ('integer', 'boolean', 'number'):
                        if param_path:
                            self._type_conversion_params[param_path] = _var_var_23
                        schema['type'] = 'string'
                        _var_var_5.append(f"{path}: Changed type from {_var_var_23} to 'string' for enum conversion")
                if _var_var_17:
                    schema['nullable'] = True
                    _var_var_5.append(f"{path}: Set nullable=true due to null in enum")
            return (True, _var_var_5)

    def _validate_object_schema(self, schema, path):
        _var_var_5 = []
        _var_var_4 = schema
        _var_var_5.extend(self._ensure_properties(_var_var_4, path))
        _var_var_28 = _var_var_4.get('properties', {})
        if 'required' in _var_var_4:
            _var_var_29 = self._fix_required(_var_var_4, _var_var_28, path)
            if not _var_var_29[0]:
                return ValidationResult(is_valid=False, issues=_var_var_29[1])
        _var_var_5.extend(_var_var_29[1])
        if _var_var_28:
            for _var_var_30, _var_var_31 in list(_var_var_28.items()):
                _var_var_32 = f"{path}.properties.{_var_var_30}"
                _var_var_33 = self.validate_and_fix(_var_var_31, _var_var_32)
                if not _var_var_33.is_valid:
                    ValidationResult(is_valid=False, issues=[f"{_var_var_32}: Sub-schema validation failed"] + _var_var_33.issues)
            _var_var_28[_var_var_30] = _var_var_33.fixed_schema
            _var_var_5.extend(_var_var_33.issues)
        _var_var_4['properties'] = dict(sorted(_var_var_28.items()))
        return ValidationResult(is_valid=True, fixed_schema=_var_var_4, issues=_var_var_5)

    def _fix_required(self, schema, properties, path):
        _var_var_5 = []
        _var_var_35 = schema.get('required')
        if not isinstance(_var_var_35, list):
            if _var_var_35 is None:
                schema['required'] = []
                return (True, [f"{path}: Set required to empty array"])
            else:
                try:
                    _var_var_35 = [_var_var_35]
                except Exception:
                    pass
            return (False, [f"{path}: Cannot convert required to array"])
        _var_var_36 = []
        for _var_var_25 in _var_var_35:
            if isinstance(_var_var_25, (dict, list)):
                pass
            else:
                _var_var_36.append(str(_var_var_25))
            if properties:
                return set(properties.keys())
            _var_var_34 = set()
            for _var_var_37 in _var_var_36:
                if len(_var_var_37) != len(_var_var_36):
                    _var_var_38 = set(_var_var_36) - set(_var_var_37)
                    _var_var_5.append(f"{path}: Removed non-existent fields from required: {_var_var_38}")
                schema['required'] = sorted(_var_var_37)
            return (True, _var_var_5)

    def _validate_items(self, schema, path):
        _var_var_5 = []
        _var_var_4 = schema
        _var_var_40 = _var_var_4.get('items')
        _var_var_41 = self._path_to_param_path(path)
        if isinstance(_var_var_40, dict):
            _var_var_42 = f"{path}.items"
            _var_var_12 = self.validate_and_fix(_var_var_40, _var_var_42)
            if not _var_var_12.is_valid:
                return _var_var_12
        _var_var_4['items'] = _var_var_12.fixed_schema
        _var_var_5.extend(_var_var_12.issues)
        if _var_var_41:
            if _var_var_41 in self._type_conversion_params:
                self._array_element_conversions.add(_var_var_41)
        else:
            if isinstance(_var_var_40, list):
                for _var_var_43, _var_var_44 in enumerate(_var_var_40):
                    _var_var_45 = f"{path}.items[{_var_var_43}]"
                    _var_var_46 = self.validate_and_fix(_var_var_44, _var_var_45)
                    if not _var_var_46.is_valid:
                        pass
                _var_var_40[_var_var_43] = _var_var_46.fixed_schema
                _var_var_5.extend(_var_var_46.issues)
            return ValidationResult(is_valid=True, fixed_schema=_var_var_4, issues=_var_var_5)

    def _validate_combo_schemas(self, schema, key, path):
        _var_var_5 = []
        _var_var_4 = schema
        _var_var_47 = _var_var_4.get(key)
        if not isinstance(_var_var_47, list):
            return ValidationResult(is_valid=False, issues=[f"{path}: {key} must be an array"])
        for _var_var_43, _var_var_48 in enumerate(_var_var_47):
            _var_var_49 = f"{path}.{key}[{_var_var_43}]"
            if not isinstance(_var_var_48, dict):
                ValidationResult(is_valid=False, issues=[f"{_var_var_49}: Each element in {key} must be an object"])
            else:
                pass
            _var_var_50 = self.validate_and_fix(_var_var_48, _var_var_49)
            if not _var_var_50.is_valid:
                pass
            else:
                pass
            _var_var_47[_var_var_43] = _var_var_50.fixed_schema
            _var_var_5.extend(_var_var_50.issues)
        return ValidationResult(is_valid=True, fixed_schema=_var_var_4, issues=_var_var_5)

    def _validate_all_definitions(self, schema):
        _var_var_5 = []
        _var_var_4 = schema
        for _var_var_51 in ('definitions', '$defs'):
            if _var_var_51 not in _var_var_4:
                pass
            _var_var_52 = _var_var_4.get(_var_var_51)
            if not isinstance(_var_var_52, dict):
                pass
        for _var_var_53, _var_var_54 in list(_var_var_52.items()):
            _var_var_55 = f"{_var_var_51}.{_var_var_53}"
            if not isinstance(_var_var_54, dict):
                ValidationResult(is_valid=False, issues=[f"{_var_var_55}: Definition must be an object"])
            else:
                pass
            if _var_var_53 in self._ref_stack:
                ValidationResult(is_valid=False, issues=[f"{_var_var_55}: Circular reference detected"])
            else:
                self._ref_stack.add(_var_var_53)
                _var_var_56 = self._validate_definition(_var_var_54, _var_var_55, _var_var_53, '')
                self._ref_stack.discard(_var_var_53)
                if not _var_var_56.is_valid:
                    ValidationResult(is_valid=False, issues=[f"{_var_var_55}: Definition validation failed"] + _var_var_56.issues)
                else:
                    pass
                _var_var_52[_var_var_53] = _var_var_56.fixed_schema
                _var_var_5.extend(_var_var_56.issues)
        return ValidationResult(is_valid=True, fixed_schema=_var_var_4, issues=_var_var_5)

    def _validate_definition(self, schema, path, def_name, relative_path):
        if not isinstance(schema, dict):
            return ValidationResult(is_valid=False, issues=[f"{path}: Schema must be an object"])
        _var_var_4 = schema
        _var_var_5 = []
        if '$ref' in _var_var_4:
            _var_var_57 = _var_var_4['$ref']
            _var_var_58, _var_var_59 = self._resolve_ref_in_schema(_var_var_57, self.root_schema)
            if _var_var_59:
                return ValidationResult(is_valid=False, issues=[f"{path}: {_var_var_59}"])
            return ValidationResult(is_valid=True, fixed_schema=_var_var_4, issues=[])
        _var_var_7 = self._fix_type(_var_var_4, path)
        if not _var_var_7[0]:
            return ValidationResult(is_valid=False, issues=_var_var_7[1])
        _var_var_5.extend(_var_var_7[1])
        if 'enum' in _var_var_4:
            _var_var_23 = self._get_effective_type(_var_var_4)
            _var_var_8 = self._path_to_param_path(path)
            _var_var_9 = self._fix_enum(_var_var_4, path, _var_var_8)
            if not _var_var_9[0]:
                return ValidationResult(is_valid=False, issues=_var_var_9[1])
        _var_var_5.extend(_var_var_9[1])
        if def_name:
            if _var_var_23 in ('integer', 'boolean', 'number'):
                if not relative_path:
                    self._definition_type_conversions[def_name] = _var_var_23
            _var_var_60 = self._path_to_param_path(relative_path)
            if _var_var_60:
                if def_name not in self._definition_nested_conversions:
                    self._definition_nested_conversions[def_name] = {}
                self._definition_nested_conversions[def_name][_var_var_60] = _var_var_23
        else:
            pass
        _var_var_10 = self._get_effective_type(_var_var_4)
        if _var_var_10 == 'object':
            _var_var_5.extend(self._ensure_properties(_var_var_4, path))
            _var_var_28 = _var_var_4.get('properties', {})
            if 'required' in _var_var_4:
                _var_var_29 = self._fix_required(_var_var_4, _var_var_28, path)
                if not _var_var_29[0]:
                    return ValidationResult(is_valid=False, issues=_var_var_29[1])
            _var_var_5.extend(_var_var_29[1])
        if _var_var_28:
            for _var_var_30, _var_var_31 in list(_var_var_28.items()):
                _var_var_32 = f"{path}.properties.{_var_var_30}"
                if relative_path:
                    return f"{relative_path}.properties.{_var_var_30}"
                _var_var_61 = f".properties.{_var_var_30}"
                _var_var_33 = self._validate_definition(_var_var_31, _var_var_32, def_name, _var_var_61)
                if not _var_var_33.is_valid:
                    pass
            _var_var_28[_var_var_30] = _var_var_33.fixed_schema
            _var_var_5.extend(_var_var_33.issues)
        if _var_var_10 == 'array':
            if 'items' not in _var_var_4:
                return ValidationResult(is_valid=False, issues=[f"{path}: type is 'array' but 'items' is missing"])
            _var_var_40 = _var_var_4.get('items')
            if isinstance(_var_var_40, dict):
                if relative_path:
                    return f"{relative_path}.items"
                _var_var_62 = '.items'
                _var_var_12 = self._validate_definition(_var_var_40, f"{path}.items", def_name, _var_var_62)
                if not _var_var_12.is_valid:
                    return _var_var_12
            _var_var_4['items'] = _var_var_12.fixed_schema
            _var_var_5.extend(_var_var_12.issues)
        if isinstance(_var_var_40, list):
            for _var_var_43, _var_var_44 in enumerate(_var_var_40):
                if relative_path:
                    return f"{relative_path}.items[{_var_var_43}]"
                _var_var_63 = f".items[{_var_var_43}]"
                _var_var_46 = self._validate_definition(_var_var_44, f"{path}.items[{_var_var_43}]", def_name, _var_var_63)
                if not _var_var_46.is_valid:
                    pass
            _var_var_40[_var_var_43] = _var_var_46.fixed_schema
            _var_var_5.extend(_var_var_46.issues)
        for _var_var_13 in ('anyOf', 'oneOf', 'allOf'):
            if _var_var_13 in _var_var_4:
                _var_var_47 = _var_var_4.get(_var_var_13)
                if not isinstance(_var_var_47, list):
                    ValidationResult(is_valid=False, issues=[f"{path}: {_var_var_13} must be an array"])
            for _var_var_43, _var_var_48 in enumerate(_var_var_47):
                _var_var_49 = f"{path}.{_var_var_13}[{_var_var_43}]"
                if relative_path:
                    return f"{relative_path}.{_var_var_13}[{_var_var_43}]"
                _var_var_64 = f".{_var_var_13}[{_var_var_43}]"
                if not isinstance(_var_var_48, dict):
                    ValidationResult(is_valid=False, issues=[f"{_var_var_49}: Each element in {_var_var_13} must be an object"])
            _var_var_50 = self._validate_definition(_var_var_48, _var_var_49, def_name, _var_var_64)
            if not _var_var_50.is_valid:
                pass
        _var_var_47[_var_var_43] = _var_var_50.fixed_schema
        _var_var_5.extend(_var_var_50.issues)
        return ValidationResult(is_valid=True, fixed_schema=_var_var_4, issues=_var_var_5)

    def _resolve_ref_in_schema(self, ref, schema):
        if not ref.startswith('#/'):
            return (None, f"Unsupported external $ref: {ref}")
        _var_var_65 = ref[2:]
        _var_var_0 = _var_var_65.split('/')
        _var_var_66 = schema
        for _var_var_67 in _var_var_0:
            _var_var_67 = _var_var_67.replace('~1', '/').replace('~0', '~')
            if isinstance(_var_var_66, dict):
                if _var_var_67 in _var_var_66:
                    _var_var_66 = _var_var_66[_var_var_67]
        if not isinstance(_var_var_66, dict):
            return (None, f"$ref target is not an object: {ref}")
        return (_var_var_66, '')

    def _check_ref_exists(self, schema, path):
        _var_var_57 = schema['$ref']
        if not _var_var_57.startswith('#/'):
            return ValidationResult(is_valid=False, issues=[f"{path}: Unsupported external $ref: {_var_var_57}"])
        _var_var_58, _var_var_59 = self._resolve_ref_in_schema(_var_var_57, self.root_schema)
        if _var_var_59:
            return ValidationResult(is_valid=False, issues=[f"{path}: {_var_var_59}"])
        _var_var_53 = self._extract_definition_name(_var_var_57)
        _var_var_8 = self._path_to_param_path(path)
        _var_var_68 = self._is_in_array_items(path)
        if _var_var_53 and _var_var_8:
            if _var_var_53 in self._definition_type_conversions:
                _var_var_23 = self._definition_type_conversions[_var_var_53]
                self._type_conversion_params[_var_var_8] = _var_var_23
                if _var_var_68:
                    self._array_element_conversions.add(_var_var_8)
            if _var_var_53 in self._definition_nested_conversions:
                for _var_var_69, _var_var_23 in self._definition_nested_conversions[_var_var_53].items():
                    _var_var_70 = _var_var_8 + _var_var_69
                    self._type_conversion_params[_var_var_70] = _var_var_23
        return ValidationResult(is_valid=True, fixed_schema=schema, issues=[])


def validate_tool_name(name):
    if not name:
        return (False, ['Tool name must not be empty'])
    if len(name) > NAME_MAX_LENGTH:
        return (False, [f"Tool name exceeds max length {NAME_MAX_LENGTH}: got {len(name)}"])
    if not NAME_PATTERN.match(name):
        return (False, [f"Tool name {name} is invalid. Must start with a letter or underscore, and contain only a-z, A-Z, 0-9, underscores, dots, or dashes."])
    return (True, [])


def validate_mcp_tool_schema(input_schema, tool_name):
    if tool_name:
        _var_var_71, _var_var_72 = validate_tool_name(tool_name)
        if not _var_var_71:
            return ValidationResult(is_valid=False, issues=_var_var_72)
    _var_var_73 = SchemaValidator(input_schema)
    return _var_var_73.validate_and_fix(input_schema)