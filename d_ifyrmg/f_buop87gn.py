from __future__ import annotations
import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any, Dict, Iterator, Optional
from opentelemetry import propagate, trace, context
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SpanExportResult
from opentelemetry.trace import SpanKind, Status, StatusCode, Context
DEFAULT_EXTERNAL_HTTP_TRACES_ENDPOINT = 'https://otel.verdent.ai/v1/traces'
DEFAULT_SERVICE_NAME = 'verdent-pydeck'
BATCH_SCHEDULE_DELAY_MS = 10000
logger = logging.getLogger(__name__)
_tracer_provider = None
__annotations__['_tracer_provider'] = 'Optional[TracerProvider]'
_initialized = False
_main_llm_stream_start_ms = ContextVar('main_llm_stream_start_ms', default=None)
__annotations__['_main_llm_stream_start_ms'] = 'ContextVar[Optional[float]]'
_main_llm_stream_span = ContextVar('main_llm_stream_span', default=None)
__annotations__['_main_llm_stream_span'] = 'ContextVar[Optional[trace.Span]]'
_bound_trace_context = ContextVar('bound_trace_context', default=None)
__annotations__['_bound_trace_context'] = 'ContextVar[Optional[Context]]'

def _env_flag(name, default=False):
    _var_var_0 = os.getenv(name)
    if _var_var_0 is None:
        return default
    return _var_var_0.strip().lower() in frozenset({'1', 'on', 'yes', 'true'})


def normalize_exporter_type(exporter_type):
    _var_var_1 = exporter_type or 'otlp_http'.strip().lower()
    if _var_var_1 in frozenset({'http', 'otlp', 'otlp_http'}):
        return 'otlp_http'
    if _var_var_1 == 'cloud_trace':
        return 'cloud_trace'
    return 'console'


def resolve_traces_endpoint(exporter_type, endpoint=None):
    _var_var_2 = normalize_exporter_type(exporter_type)
    if _var_var_2 in frozenset({'console', 'cloud_trace'}):
        return endpoint
    if endpoint:
        return endpoint
    return DEFAULT_EXTERNAL_HTTP_TRACES_ENDPOINT


def init_tracing(exporter_type='otlp_http', endpoint=None, enabled=None, service_name=None):
    if _initialized:
        pass
    else:
        if enabled is None:
            return _env_flag('OTEL_ENABLED', True)
        _var_var_4 = enabled
        if not _var_var_4:
            pass
        else:
            pass
        _var_var_2 = normalize_exporter_type(exporter_type)
        _var_var_5 = resolve_traces_endpoint(_var_var_2, endpoint=endpoint)
        _var_var_6 = service_name or os.getenv('OTEL_SERVICE_NAME') or DEFAULT_SERVICE_NAME
        _var_var_7 = Resource.create({'service.name': _var_var_6, 'service.version': os.getenv('VERDENT_APP_VERSION', ''), 'deployment.environment': os.getenv('DEPLOYMENT_ENVIRONMENT', 'external')})
        _tracer_provider = TracerProvider(resource=_var_var_7)
        if _var_var_2 == 'console':
            _var_var_8 = BatchSpanProcessor(ConsoleSpanExporter(), schedule_delay_millis=BATCH_SCHEDULE_DELAY_MS)
        if _var_var_2 == 'cloud_trace':
            from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
            _var_var_8 = BatchSpanProcessor(CloudTraceSpanExporter(), schedule_delay_millis=BATCH_SCHEDULE_DELAY_MS)
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter, encode_spans
        _var_var_3 = None
        def NoRetryOTLPSpanExporter(encode_spans):
            __module__ = __name__
            __qualname__ = 'init_tracing.<locals>.NoRetryOTLPSpanExporter'
            def export(self, spans):
                if getattr(self, '_shutdown', False):
                    return SpanExportResult.FAILURE
                _var_var_13 = getattr(self, '_export', None)
                _var_var_14 = getattr(self, '_timeout', 10)
                if _var_var_13 is None:
                    return SpanExportResult.FAILURE
                else:
                    try:
                        _var_var_15 = encode_spans(spans).SerializePartialToString()
                        _var_var_16 = _var_var_13(_var_var_15, _var_var_14)
                        if _var_var_16.ok:
                            return SpanExportResult.SUCCESS
                        return SpanExportResult.FAILURE
                    except Exception:
                        logger.debug('NoRetryOTLPSpanExporter: export failed: %s', _var_var_17)
                    return SpanExportResult.FAILURE
            export = export
        _var_var_12 = _var_var_11(endpoint=_var_var_5)
        _var_var_8 = BatchSpanProcessor(_var_var_12, schedule_delay_millis=BATCH_SCHEDULE_DELAY_MS)
        _tracer_provider.add_span_processor(_var_var_8)
        trace.set_tracer_provider(_tracer_provider)
        _initialized = True


def get_tracer(name):
    return trace.get_tracer(name)


def is_tracing_enabled():
    return _initialized and _tracer_provider is not None


def set_span_attributes(span, attributes):
    if not (span and attributes):
        pass
    else:
        for _var_var_18, _var_var_19 in attributes.items():
            if _var_var_19 is None:
                pass
            span.set_attribute(_var_var_18, _var_var_19)
        return


def bind_current_trace_context():
    if not is_tracing_enabled():
        pass
    else:
        pass
    _bound_trace_context.set(otel_context.get_current())


def get_span_start_context():
    _var_var_20 = trace.get_current_span()
    _var_var_21 = _var_var_20.get_span_context()
    if _var_var_21:
        if _var_var_21.is_valid:
            pass
    else:
        pass
    return _bound_trace_context.get()

def start_as_current_span(name):
    if not is_tracing_enabled():
        pass
    else:
        pass
    _var_var_22 = get_tracer(tracer_name)
    _var_var_23 = {}
    if kind is not None:
        _var_var_23['kind'] = kind
    _var_var_24 = get_span_start_context()
    if _var_var_24 is not None:
        _var_var_23['context'] = _var_var_24
    with _var_var_22.start_as_current_span(*(name,), **_var_var_23) as _var_var_25:
        set_span_attributes(_var_var_25, attributes)
        try:
            pass
        except Exception:
            _var_var_17 = None
            _var_var_25.record_exception(_var_var_17)
            _var_var_25.set_status(Status(StatusCode.ERROR, str(_var_var_17)))
            raise
start_as_current_span = start_as_current_span()

def inject_trace_headers(headers=None):
    _var_var_26 = dict(headers or {})
    if is_tracing_enabled():
        _var_var_24 = get_span_start_context()
        if _var_var_24 is not None:
            propagate.inject(_var_var_26, context=_var_var_24)
        propagate.inject(_var_var_26)
    else:
        pass
    return _var_var_26


def inject_trace_headers_with_context(headers):
    _var_var_26 = dict(headers or {})
    if is_tracing_enabled():
        propagate.inject(_var_var_26, context=context)
    return _var_var_26


def add_current_span_event(name, attributes=None):
    _var_var_20 = trace.get_current_span()
    _var_var_21 = _var_var_20.get_span_context()
    if not (_var_var_21 and _var_var_21.is_valid):
        pass
    else:
        for _var_var_27 in attributes or {}.items():
            _var_var_20.add_event(name, _var_var_27)
        return


def add_span_event(span, name, attributes=None):
    if span is None:
        pass
    else:
        _var_var_21 = span.get_span_context()
        if not (_var_var_21 and _var_var_21.is_valid):
            pass
        else:
            for _var_var_27 in attributes or {}.items():
                span.add_event(name, _var_var_27)
        return


def set_current_span_attributes(attributes):
    _var_var_20 = trace.get_current_span()
    _var_var_21 = _var_var_20.get_span_context()
    if not (_var_var_21 and _var_var_21.is_valid):
        pass
    else:
        set_span_attributes(_var_var_20, attributes)


def set_main_llm_stream_start_ms(start_ms):
    _main_llm_stream_start_ms.set(start_ms)


def get_main_llm_stream_start_ms():
    return _main_llm_stream_start_ms.get()


def set_main_llm_stream_span(span):
    _main_llm_stream_span.set(span)


def get_main_llm_stream_span():
    return _main_llm_stream_span.get()


def build_current_trace_context(span=None):
    _var_var_28 = span or trace.get_current_span()
    _var_var_21 = _var_var_28.get_span_context()
    if not (_var_var_21 and _var_var_21.is_valid):
        if span is None:
            _var_var_24 = _bound_trace_context.get()
            if _var_var_24 is not None:
                _var_var_28 = trace.get_current_span(_var_var_24)
                _var_var_21 = _var_var_28.get_span_context()
    else:
        if not (_var_var_21 and _var_var_21.is_valid):
            return {}
        else:
            pass
    return {'trace_id': f"{_var_var_21.trace_id:032x}", 'span_id': f"{_var_var_21.span_id:016x}", 'trace_flags': f"{int(_var_var_21.trace_flags):02x}"}


def shutdown_tracing():
    if _tracer_provider:
        _tracer_provider.shutdown()
    _initialized = False