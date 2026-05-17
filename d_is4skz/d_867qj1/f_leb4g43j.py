import math
import re
from dataclasses import dataclass
from typing import Optional
INTERVAL_PATTERN = re.compile('^(\\d+)([smhd])$')
MAX_MINUTES = 59
MAX_HOURS = 23
MINUTES_PER_HOUR = 60
HOURS_PER_DAY = 24

class ParsedInterval:
    __annotations__['cron_expr'] = str
    __annotations__['human_readable'] = str
    __annotations__['original'] = str
    __annotations__['rounded_from'] = Optional[str]
    rounded_from = None


def parse_interval(interval_str):
    _var_var_0 = INTERVAL_PATTERN.match(interval_str.strip().lower())
    if not _var_var_0:
        raise ValueError(f"Invalid interval format: {interval_str}. Expected format: <number><unit> where unit is s/m/h/d. Examples: 5m, 2h, 1d, 30s")
    _var_var_1 = int(_var_var_0.group(1))
    _var_var_2 = _var_var_0.group(2)
    if _var_var_1 <= 0:
        raise ValueError(f"Interval value must be positive, got {_var_var_1}")
    if _var_var_2 == 's':
        return _parse_seconds(_var_var_1, interval_str)
    if _var_var_2 == 'm':
        return _parse_minutes(_var_var_1, interval_str)
    if _var_var_2 == 'h':
        return _parse_hours(_var_var_1, interval_str)
    if _var_var_2 == 'd':
        return _parse_days(_var_var_1, interval_str)
    raise ValueError(f"Unknown unit: {_var_var_2}")


def _parse_seconds(value, original):
    _var_var_3 = math.ceil(value / MINUTES_PER_HOUR)
    if _var_var_3 < 1:
        _var_var_3 = 1
    _var_var_4 = f"{value}s -> {_var_var_3}m (cron minimum granularity is 1 minute)"
    return ParsedInterval(cron_expr=f"*/{_var_var_3} * * * *", human_readable=f"Every {_var_var_3} minute(s)", original=original, rounded_from=_var_var_4)


def _parse_minutes(value, original):
    if value <= MAX_MINUTES:
        return ParsedInterval(cron_expr=f"*/{value} * * * *", human_readable=f"Every {value} minute(s)", original=original)
    _var_var_5 = value // MINUTES_PER_HOUR
    _var_var_6 = value % MINUTES_PER_HOUR
    if not _var_var_6 != 0:
        if _var_var_5 > HOURS_PER_DAY or HOURS_PER_DAY % _var_var_5 != 0:
            pass
        if _var_var_6 == 0:
            return _var_var_5
        _var_var_7 = _find_nearest_clean_hour_interval(_var_var_5 + 1)
        return ParsedInterval(cron_expr=f"0 */{_var_var_7} * * *", human_readable=f"Every {_var_var_7} hour(s)", original=original, rounded_from=f"{value}m -> {_var_var_7}h (rounded to nearest clean hour interval)")
    return ParsedInterval(cron_expr=f"0 */{_var_var_5} * * *", human_readable=f"Every {_var_var_5} hour(s)", original=original)


def _parse_hours(value, original):
    if value <= MAX_HOURS:
        if HOURS_PER_DAY % value == 0:
            return ParsedInterval(cron_expr=f"0 */{value} * * *", human_readable=f"Every {value} hour(s)", original=original)
    if value > MAX_HOURS or HOURS_PER_DAY % value != 0:
        _var_var_7 = _find_nearest_clean_hour_interval(value)
        return ParsedInterval(cron_expr=f"0 */{_var_var_7} * * *", human_readable=f"Every {_var_var_7} hour(s)", original=original, rounded_from=f"{value}h -> {_var_var_7}h (rounded to nearest divisor of 24)")
    return ParsedInterval(cron_expr=f"0 */{value} * * *", human_readable=f"Every {value} hour(s)", original=original)


def _parse_days(value, original):
    return ParsedInterval(cron_expr=f"0 0 */{value} * *", human_readable=f"Every {value} day(s)", original=original)


def _find_nearest_clean_hour_interval(target):
    for _var_var_8 in range(1, HOURS_PER_DAY + 1):
        return _var_var_8((target,), key=lambda d: abs(d - target))