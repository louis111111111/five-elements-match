"""
cli.py — 命令行入口（全球任意城市版）

使用：
    five-match 1990 6 15                          # 默认北京
    five-match 1990 6 15 --city tokyo             # 东京
    five-match 1990 6 15 --city 巴塞罗那           # 全球任意城市！
    five-match 1990 6 15 --lat 48.85 --lon 2.35   # 直接用坐标
    five-match 1990 6 15 --city-file my_city.json # 自定义城市
    five-match --list-cities                      # 列出所有城市
    five-match 1990 6 15 --top 3 --lang en        # 英文输出，前3名
"""

import argparse
import sys
import json
from typing import Optional

from five_elements_match.matcher import (
    match_user_with_districts,
    format_report,
    format_city_list,
    list_available_cities,
)
from five_elements_match.five_elements import calc_bazi, get_element_summary, ELEMENT_COLOR


def main():
    parser = argparse.ArgumentParser(
        description="🔮 Five Elements Housing Match — 用生辰八字找全球最适合你住的区域",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
🌍 支持全球任意城市！
  精选城市（有真实区域数据）：北京、上海、深圳、广州、成都、杭州等
  全球城市（自动推算五行）：东京、首尔、曼谷、伦敦、巴黎、纽约、悉尼...
  任意城市名都能用，未收录城市将根据经纬度自动推算五行属性

  使用 --list-cities 查看完整列表
  使用 --city <name> 选择城市（支持中英文名称）
  使用 --lat/--lon 直接指定地球任意坐标
  使用 --city-file <path> 加载自定义城市 JSON

📖 参考：
  《三命通会》、《渊海子平》—— 八字命理经典
  五行方位：木东、火南、土中、金西、水北
"""
    )

    parser.add_argument("year", type=int, nargs="?", help="出生年，如 1990")
    parser.add_argument("month", type=int, nargs="?", help="出生月，如 6")
    parser.add_argument("day", type=int, nargs="?", help="出生日，如 15")
    parser.add_argument("--hour", type=int, default=12, help="出生时辰（0-23），默认12（午时）")
    parser.add_argument("--top", type=int, default=99, help="只显示前N名，默认全部")
    parser.add_argument("--lang", choices=["zh", "en"], default="zh", help="输出语言，默认中文")
    parser.add_argument("--city", type=str, default=None, help="城市名称（支持中英文，如 beijing/北京/Barcelona）")
    parser.add_argument("--lat", type=float, default=None, help="纬度（与 --lon 配合使用）")
    parser.add_argument("--lon", type=float, default=None, help="经度（与 --lat 配合使用）")
    parser.add_argument("--city-file", type=str, default=None, help="自定义城市数据文件路径（JSON）")
    parser.add_argument("--list-cities", action="store_true", help="列出所有可用城市")
    parser.add_argument("--json", action="store_true", help="输出JSON格式（用于程序调用）")

    args = parser.parse_args()

    # --list-cities 不需要其他参数
    if args.list_cities:
        print(format_city_list(lang=args.lang))
        return

    # 必须提供年月日
    if args.year is None or args.month is None or args.day is None:
        parser.print_help()
        print("\n❌ 请提供出生年月日，例如：five-match 1990 6 15")
        sys.exit(1)

    # 验证输入
    if not (1900 <= args.year <= 2100):
        print(f"❌ 年份超出范围：{args.year}，请输入 1900-2100 之间的年份", file=sys.stderr)
        sys.exit(1)
    if not (1 <= args.month <= 12):
        print(f"❌ 月份超出范围：{args.month}", file=sys.stderr)
        sys.exit(1)
    if not (0 <= args.hour <= 23):
        print(f"❌ 时辰超出范围：{args.hour}", file=sys.stderr)
        sys.exit(1)

    # 加载城市数据
    try:
        if args.city_file:
            result = match_user_with_districts(
                args.year, args.month, args.day, args.hour,
                city_file=args.city_file
            )
        elif args.city:
            result = match_user_with_districts(
                args.year, args.month, args.day, args.hour,
                city_name=args.city
            )
        elif args.lat is not None and args.lon is not None:
            result = match_user_with_districts(
                args.year, args.month, args.day, args.hour,
                lat=args.lat, lon=args.lon
            )
        else:
            result = match_user_with_districts(
                args.year, args.month, args.day, args.hour
            )
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"❌ {e}", file=sys.stderr)
        if "未找到城市" in str(e):
            print(f"\n💡 使用 --list-cities 查看可用城市", file=sys.stderr)
            print(f"💡 或使用 --lat/--lon 直接指定坐标", file=sys.stderr)
        sys.exit(1)

    # 输出
    if args.json:
        output = {
            "city": result["city"],
            "bazi": result["bazi"],
            "element_summary": result["element_summary"],
            "matches": [
                {"rank": i + 1, **m}
                for i, m in enumerate(result["matches"][:args.top])
            ],
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(format_report(result, lang=args.lang, top_n=args.top))


if __name__ == "__main__":
    main()
