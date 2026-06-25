"""
__init__.py — five-elements-match 包入口
"""

from .matcher import match_user_with_districts, format_report, format_city_list
from .five_elements import calc_bazi, get_element_summary
from .geo_elements import lookup_city, calc_city_elements, list_all_cities

__version__ = "2.0.0"
__all__ = [
    "match_user_with_districts",
    "format_report",
    "format_city_list",
    "calc_bazi",
    "get_element_summary",
    "lookup_city",
    "calc_city_elements",
    "list_all_cities",
]
