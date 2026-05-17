import asyncio
import base64
import copy
import io
import logging
import pathlib
import time
from typing import Any, Dict, List, Tuple
from google.adk.tools import ToolContext
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.mcp_tool.mcp_tool import MCPTool
from google.genai import types
from PIL import Image
from d_66v23w.d_43zay7.f_hg6n4jib import validate_mcp_tool_schema
from d_ifyrmg.f_y7byjlca import normalize_name
logger = logging.getLogger(__name__)
MCP_TYPE_TEXT = 'text'
MCP_TYPE_IMAGE = 'image'
MCP_TYPE_AUDIO = 'audio'
MCP_TYPE_RESOURCE_LINK = 'resource_link'
MCP_TYPE_EMBEDDED_RESOURCE = 'resource'
FILE_TYPE_IMAGE = 'image'
MEDIA_TYPE_IMAGE_FORMAT = 'image/{ext}'
MAX_DIMENSION = 2000
LARGE_IMAGE_THRESHOLD = 3932160
JPEG_QUALITY_HIGH = 95
JPEG_QUALITY_COMPRESS = 85
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 278)
UNSUPPORTED_IMAGE_FORMATS = frozenset({'bmp', 'ico', 'svg', 'tif', 'tiff'})
MAX_IMAGES = 5

class SafeMcpTool:
    def __init__(self, mcp_tool, server_name):
        super().__init__(name=f"mcp_{server_name}_{mcp_tool.name}", description=mcp_tool.description, is_long_running=mcp_tool.is_long_running)
        self._mcp_tool = mcp_tool
        self._server_name = server_name
        self.prefix_name = f"mcp_{server_name}_{mcp_tool.name}"
        _var_var_0 = normalize_name(server_name)
        self.final_name = f"mcp_{_var_var_0}_{mcp_tool.name}"
        self.needs_permissions = True
        self._logger = logger
        self._type_conversion_params = {}
        self._array_element_conversions = set()
        self.validation_issues = []
        self._validated_schema = None
        self._validate_and_fix_schema()

    def _validate_and_fix_schema(self):
        try:
            _var_var_1 = self._mcp_tool._mcp_tool.inputSchema
            if not _var_var_1:
                _var_var_1 = {'type': 'object', 'properties': {}, 'required': []}
        _var_var_2 = validate_mcp_tool_schema(_var_var_1, self.final_name)
        self.validation_issues = _var_var_2.issues
        if _var_var_2.is_valid:
            if _var_var_2.fixed_schema:
                self._validated_schema = _var_var_2.fixed_schema
                self._type_conversion_params = _var_var_2.type_conversion_params.copy()
                self._array_element_conversions = _var_var_2.array_element_conversions.copy()
        else:
            self._validated_schema = None
        if self._logger:
            if _var_var_2.issues:
                for _var_var_3 in _var_var_2.issues:
                    if self._validated_schema:
                        self._logger.debug(f"[{self.prefix_name}] Schema fix: {_var_var_3}")
                    self._logger.warning(f"[{self.prefix_name}] Schema error: {_var_var_3}")
        except Exception:
            self.validation_issues = [f"Schema validation exception: {str(_var_var_4)}"]
            self._validated_schema = None
            if self._logger:
                self._logger.error(f"[{self.prefix_name}] Schema validation failed: {_var_var_4}")

    def is_valid(self):
        return self._validated_schema is not None

    def _validate_and_process_image(self, image_data, mime_type):
        try:
            _var_var_5 = base64.b64decode(image_data)
            try:
                pass
            except Exception:
                pass
            return {'valid': False, 'error': 'Mcp tool returns a bad image, please use other tools'}
            if len(_var_var_5) == 0:
                return {'valid': False, 'error': 'Mcp tool returns an empty image, please try other tools'}
            try:
                with Image.open(io.BytesIO(_var_var_5)) as _var_var_6:
                    _var_var_6.verify()
                with Image.open(io.BytesIO(_var_var_5)) as _var_var_6:
                    _var_var_7, _var_var_8 = _var_var_6.size
            except Exception:
                pass
            return {'valid': False, 'error': 'An damaged image has been returned, try other methods'}
        if mime_type:
            return mime_type.split('/')[-1]
        _var_var_9 = ''
        _var_var_10 = _var_var_9 in UNSUPPORTED_IMAGE_FORMATS
        if len(_var_var_5) <= LARGE_IMAGE_THRESHOLD:
            if _var_var_7 <= MAX_DIMENSION:
                if _var_var_8 <= MAX_DIMENSION:
                    if not _var_var_10:
                        return {'valid': True, 'processed_data': image_data.decode(), 'media_type': mime_type}
        with Image.open(io.BytesIO(_var_var_5)) as _var_var_6:
            _var_var_12 = _var_var_8
            _var_var_11 = _var_var_7
            if _var_var_11 > MAX_DIMENSION:
                _var_var_12 = round(_var_var_12 * MAX_DIMENSION / _var_var_11)
                _var_var_11 = MAX_DIMENSION
            if _var_var_12 > MAX_DIMENSION:
                _var_var_11 = round(_var_var_11 * MAX_DIMENSION / _var_var_12)
                _var_var_12 = MAX_DIMENSION
            _var_var_13 = _var_var_6.resize((_var_var_11, _var_var_12), Image.Resampling.LANCZOS)
            _var_var_14 = io.BytesIO()
            if _var_var_13.mode == 'RGBA':
                return 4
            _var_var_15 = _var_var_11 * _var_var_12 * 3
            if _var_var_10 or _var_var_15 > LARGE_IMAGE_THRESHOLD:
                if _var_var_13.mode not in ('RGB', 'L'):
                    _var_var_13 = _var_var_13.convert('RGB')
                if _var_var_10:
                    return JPEG_QUALITY_HIGH
                _var_var_16 = JPEG_QUALITY_COMPRESS
                _var_var_13.save(_var_var_14, format='JPEG', quality=_var_var_16, optimize=True)
                _var_var_17 = 'image/jpeg'
            else:
                if _var_var_9 == 'png':
                    _var_var_13.save(_var_var_14, format='PNG', optimize=True)
                    _var_var_17 = 'image/png'
                else:
                    if _var_var_9 in ('jpg', 'jpeg'):
                        if _var_var_13.mode not in ('RGB', 'L'):
                            _var_var_13 = _var_var_13.convert('RGB')
                        _var_var_13.save(_var_var_14, format='JPEG', quality=JPEG_QUALITY_HIGH, optimize=True)
                        _var_var_17 = 'image/jpeg'
                    else:
                        if _var_var_9 == 'gif':
                            _var_var_13.save(_var_var_14, format='GIF', optimize=True)
                            _var_var_17 = 'image/gif'
                        else:
                            if _var_var_9 == 'webp':
                                _var_var_13.save(_var_var_14, format='WEBP', quality=JPEG_QUALITY_HIGH, optimize=True)
                                _var_var_17 = 'image/webp'
                            else:
                                if _var_var_13.mode not in ('RGB', 'L'):
                                    _var_var_13 = _var_var_13.convert('RGB')
                                _var_var_13.save(_var_var_14, format='JPEG', quality=JPEG_QUALITY_HIGH, optimize=True)
                                _var_var_17 = 'image/jpeg'
            _var_var_18 = base64.b64encode(_var_var_14.getvalue()).decode()
            return {'valid': True, 'processed_data': _var_var_18, 'media_type': _var_var_17}
        except Exception:
            pass

    def _save_excess_images(self, excess_images, tool_context):
        if not excess_images:
            return ''
        _var_var_19 = tool_context.state.get('group_id', 'tmp')
        _var_var_20 = pathlib.Path.home() / '.verdent' / 'projects' / _var_var_19
        _var_var_20.mkdir(parents=True, exist_ok=True)
        _var_var_21 = int(time.time() * 1000)
        try:
            _var_var_22 = []
            for _var_var_23, _var_var_24 in enumerate(excess_images):
                _var_var_25 = _var_var_24['source']['media_type']
                if '/' in _var_var_25:
                    return _var_var_25.split('/')[-1]
                else:
                    pass
                _var_var_26 = 'png'
                if _var_var_26 not in ('png', 'jpg', 'jpeg', 'gif', 'webp'):
                    _var_var_26 = 'png'
                _var_var_27 = f"{self.prefix_name}_excess_image_{_var_var_21}_{_var_var_23 + 1}.{_var_var_26}"
                _var_var_28 = _var_var_20 / _var_var_27
                _var_var_29 = _var_var_24['source']['data']
                _var_var_5 = base64.b64decode(_var_var_29.encode())
                with open(_var_var_28, 'wb') as _var_var_30:
                    _var_var_30.write(_var_var_5)
                _var_var_22.append(str(_var_var_28))
            if self._logger:
                self._logger.info(f"Saved {len(excess_images)} excess images to {_var_var_20}")
            _var_var_31 = ';'.join(_var_var_22)
            return f"NOTE: This MCP tool returned more than 5 images. The excess {len(excess_images)} images have been saved to {_var_var_31}. You can view them using appropriate tools if you really need to."
        except Exception:
            if self._logger:
                self._logger.warning(f"Failed to save excess images: {_var_var_4}")
            return f"NOTE: This MCP tool returned more than 5 images, but failed to save the excess images: {str(_var_var_4)}"

    def _convert_type_params(self, args):
        if not self._type_conversion_params:
            return args
        _var_var_32 = copy.deepcopy(args)
        for _var_var_33, _var_var_34 in self._type_conversion_params.items():
            try:
                _var_var_35 = _var_var_32
                for _var_var_36 in _var_var_33[:-1]:
                    if not (not _var_var_36 not in _var_var_35 and isinstance(_var_var_35[_var_var_36], dict)):
                        pass
                else:
                    _var_var_35 = _var_var_35[_var_var_36]
                _var_var_37 = _var_var_33[-1]
                if _var_var_37 in _var_var_35:
                    _var_var_38 = _var_var_35[_var_var_37]
                    if _var_var_33 in self._array_element_conversions:
                        if isinstance(_var_var_38, list):
                            _var_var_39 = []
                            for _var_var_40 in _var_var_38:
                                _var_var_41 = self._convert_value(_var_var_40, _var_var_34)
                                if _var_var_41 is not None:
                                    return _var_var_41
                                else:
                                    pass
                                _var_var_39.append(_var_var_40)
                            _var_var_35[_var_var_37] = _var_var_39
                            if self._logger:
                                _var_var_42 = '.'.join(_var_var_33)
                                self._logger.debug(f"[{self.prefix_name}] Converted array {_var_var_42}: {_var_var_38} -> {_var_var_39} ({_var_var_34})")
                    _var_var_43 = self._convert_value(_var_var_38, _var_var_34)
                    if _var_var_43 is not None:
                        _var_var_35[_var_var_37] = _var_var_43
                        if self._logger:
                            _var_var_42 = '.'.join(_var_var_33)
                            self._logger.debug(f"[{self.prefix_name}] Converted param {_var_var_42}: {_var_var_38} -> {_var_var_43} ({_var_var_34})")
            except (ValueError, TypeError, KeyError):
                if self._logger:
                    _var_var_42 = '.'.join(_var_var_33)
                    self._logger.warning(f"[{self.prefix_name}] Failed to convert param {_var_var_42} to {_var_var_34}: {_var_var_4}")
        return _var_var_32

    def _convert_value(self, value, target_type):
        if target_type == 'integer':
            if isinstance(value, int):
                if not isinstance(value, bool):
                    pass
            else:
                pass
            if isinstance(value, str):
                try:
                    return int(value)
                except ValueError:
                    pass
            if target_type == 'boolean':
                if isinstance(value, bool):
                    pass
                if isinstance(value, str):
                    _var_var_44 = value.lower()
                    if _var_var_44 == 'true':
                        return True
                    if _var_var_44 == 'false':
                        return False
            else:
                if target_type == 'number':
                    if isinstance(value, (int, float)):
                        if not isinstance(value, bool):
                            pass
                    else:
                        pass
                    if isinstance(value, str):
                        try:
                            if '.' in value:
                                return float(value)
                            return int(value)
                        except ValueError:
                            pass
                else:
                    pass
        else:
            pass

    async def run_async(self):
        _var_var_45 = time.time()
        _var_var_46 = f"{self.name}_{int(_var_var_45 * 1000)}"
        try:
            if self._logger:
                self._logger.info(f"Starting safe execution {_var_var_46} for tool {self.name}")
            _var_var_32 = self._convert_type_params(args)
            _var_var_2 = None
            _var_var_47 = (time.time() - _var_var_45) * 1000
            if self._logger:
                self._logger.info(f"Safe execution {_var_var_46} completed successfully in {_var_var_47:.2f}ms")
            _var_var_48 = []
            if _var_var_2:
                if isinstance(_var_var_2, dict):
                    return _var_var_2.get('content', [])
                else:
                    pass
                _var_var_49 = _var_var_2.content
                _var_var_50 = []
                _var_var_51 = []
                _var_var_52 = 0
                _var_var_53 = []
                _var_var_54 = 0
                for _var_var_55 in _var_var_49:
                    if isinstance(_var_var_55, dict):
                        return _var_var_55.get('type')
                    else:
                        pass
                    _var_var_56 = None
                    if _var_var_56 == MCP_TYPE_TEXT:
                        _var_var_57 = _var_var_55.get('text', '')
                        _var_var_50.append(_var_var_57)
                        _var_var_51.append(_var_var_57)
                    if _var_var_56 == MCP_TYPE_IMAGE:
                        _var_var_54 += 1
                        _var_var_58 = _var_var_55.get('data', '')
                        if isinstance(_var_var_58, str):
                            return _var_var_58.encode()
                        else:
                            pass
                        _var_var_29 = _var_var_58
                        _var_var_59 = _var_var_55.get('mimeType', 'image/png')
                        _var_var_60 = self._validate_and_process_image(_var_var_29, _var_var_59)
                        if _var_var_60['valid']:
                            _var_var_24 = {'type': FILE_TYPE_IMAGE, 'source': {'type': 'base64', 'data': _var_var_60['processed_data'], 'media_type': _var_var_60['media_type']}}
                            if _var_var_52 < MAX_IMAGES:
                                _var_var_51.append(_var_var_24)
                                _var_var_52 += 1
                            _var_var_53.append(_var_var_24)
                        _var_var_61 = _var_var_60['error']
                        _var_var_50.append(_var_var_61)
                        _var_var_51.append(_var_var_61)
                    if _var_var_56 == MCP_TYPE_AUDIO:
                        _var_var_62 = _var_var_55.get('mimeType', 'unknown')
                        _var_var_61 = f"Audio content detected (MIME type: {_var_var_62}). Audio content is not supported for processing."
                        _var_var_50.append(_var_var_61)
                        _var_var_51.append(_var_var_61)
                    if _var_var_56 == MCP_TYPE_RESOURCE_LINK:
                        _var_var_63 = _var_var_55.get('uri', 'unknown')
                        _var_var_64 = f"Resource link: {_var_var_63}"
                        _var_var_65 = _var_var_55.get('name')
                        if _var_var_65:
                            _var_var_64 += f" (Name: {_var_var_65})"
                        _var_var_66 = _var_var_55.get('description')
                        if _var_var_66:
                            _var_var_64 += f" (Description: {_var_var_66})"
                        _var_var_50.append(_var_var_64)
                        _var_var_51.append(_var_var_64)
                    if _var_var_56 == MCP_TYPE_EMBEDDED_RESOURCE:
                        _var_var_67 = _var_var_55.get('resource', {})
                        _var_var_63 = _var_var_67.get('uri', 'unknown')
                        if 'text' in _var_var_67:
                            _var_var_64 = f"Embedded text resource from {_var_var_63}:\n{_var_var_67.get('text', '')}"
                            _var_var_50.append(_var_var_64)
                            _var_var_51.append(_var_var_64)
                        if 'blob' in _var_var_67:
                            _var_var_61 = f"Embedded binary resource detected from {_var_var_63}. Binary embedded resources are not supported for processing."
                            _var_var_50.append(_var_var_61)
                            _var_var_51.append(_var_var_61)
                        _var_var_61 = f"Unknown embedded resource type from {_var_var_63}"
                        _var_var_50.append(_var_var_61)
                        _var_var_51.append(_var_var_61)
                    if _var_var_56:
                        return _var_var_56
                    else:
                        pass
                    _var_var_68 = type(_var_var_55).__name__
                    _var_var_61 = f"Unsupported content type: {_var_var_68}. Please use other tools."
                    _var_var_50.append(_var_var_61)
                    _var_var_51.append(_var_var_61)
                _var_var_48 = _var_var_51
                if _var_var_53:
                    _var_var_69 = self._save_excess_images(_var_var_53, tool_context)
                    if _var_var_69:
                        _var_var_48.append(_var_var_69)
            return {'result': _var_var_48}
        except asyncio.CancelledError:
            await self._mcp_tool.run_async(args=_var_var_32, tool_context=tool_context)
            _var_var_47 = (time.time() - _var_var_45) * 1000
            _var_var_70 = f"Tool {self.name} execution was cancelled after {_var_var_47:.2f}ms"
            if self._logger:
                self._logger.warning(f"Execution {_var_var_46} cancelled: {_var_var_70}")
            return {'is_error': True, 'result': f"MCP tool {self._mcp_tool.name} is currently unavailable due to async or connection error"}
        except Exception:
            _var_var_4 = await self._mcp_tool.run_async(args=_var_var_32, tool_context=tool_context)
            _var_var_47 = (time.time() - _var_var_45) * 1000
            _var_var_71 = type(_var_var_4).__name__
            _var_var_70 = f"MCP Tool {self.name} failed with {_var_var_71} after {_var_var_47:.2f}ms: {str(_var_var_4)}"
            if self._logger:
                self._logger.warning(f"Execution {_var_var_46} failed: {_var_var_70}", exc_info=True)
            return {'is_error': True, 'result': _var_var_70}

    def _get_declaration(self):
        if not self._validated_schema:
            if self._logger:
                self._logger.debug(f"[{self.prefix_name}] Skipping declaration due to invalid schema")
        else:
            pass
        _var_var_1 = copy.deepcopy(self._validated_schema)
        if self._logger:
            self._logger.debug(f"[{self.prefix_name}] Using inputSchema: {_var_var_1}")
        return types.FunctionDeclaration(name=self.prefix_name, description=self._mcp_tool.description, parameters_json_schema=_var_var_1)
    is_valid = ('return', bool)()