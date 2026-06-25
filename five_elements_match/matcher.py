"""
matcher.py — 全球城市五行匹配引擎（支持任意城市）

加载 cities/ 目录下的精选城市数据（精确区域划分），
对于未收录的城市，自动根据经纬度推算五行属性（方位+特征）。

这意味着：地球上任何城市都可以匹配！
"""

import json
from pathlib import Path
from typing import Optional, Dict, List

from .five_elements import (
    calc_bazi,
    get_element_summary,
    match_district,
    ELEMENT_COLOR,
    ELEMENT_DIRECTION,
    DI_ZHI_ANIMAL,
)
from .geo_elements import (
    lookup_city,
    calc_city_elements,
    auto_generate_districts,
    list_all_cities as geo_list_all_cities,
    WORLD_CITIES,
)

# cities/ 目录路径（精选城市 JSON）
CITIES_DIR = Path(__file__).parent / "cities"


def list_available_cities() -> List[dict]:
    """
    列出所有可用的城市数据（精选 JSON + 全球自动推算）。

    返回:
        [{"id": "beijing", "city": "北京", "city_en": "Beijing", ...}, ...]
    """
    cities = []

    # 1. 精选城市（有 curated JSON）
    if CITIES_DIR.exists():
        for f in sorted(CITIES_DIR.glob("*.json")):
            try:
                with open(f, "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                cities.append({
                    "id": f.stem,
                    "city": data.get("city", f.stem),
                    "city_en": data.get("city_en", f.stem),
                    "country": data.get("country", ""),
                    "country_en": data.get("country_en", ""),
                    "description": data.get("description", ""),
                    "description_en": data.get("description_en", ""),
                    "district_count": len(data.get("districts", {})),
                    "verified": True,  # 有 curated JSON
                })
            except Exception:
                continue

    # 2. 全球城市（自动推算，无 JSON）
    for city_data in geo_list_all_cities():
        # 精选城市已经列过，跳过
        if any(c["id"] == city_data["key"] for c in cities):
            continue
        cities.append({
            "id": city_data["key"],
            "city": city_data["zh"],
            "city_en": city_data["en"],
            "country": city_data["country"],
            "country_en": city_data["country"],
            "description": "Auto-derived from coordinates",
            "description_en": "Auto-derived from coordinates",
            "district_count": 10,  # 自动生成约 10 个虚拟区域
            "verified": False,
        })

    return cities


def load_city(city_name: str) -> Optional[dict]:
    """
    加载指定城市的数据。

    优先级：
    1. 精选 JSON（精确区域划分）
    2. 全球城市库 + 自动推算（虚拟区域）

    支持模糊匹配：文件名、中文名、英文名
    """
    # 1. 精选 JSON
    file_path = CITIES_DIR / f"{city_name}.json"
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            data["verified"] = True
            return data

    # 遍历 JSON 文件匹配中文名/英文名
    if CITIES_DIR.exists():
        for f in CITIES_DIR.glob("*.json"):
            try:
                with open(f, "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                if data.get("city") == city_name or data.get("city_en") == city_name:
                    data["verified"] = True
                    return data
                if data.get("city_en", "").lower().replace(" ", "") == city_name.lower().replace(" ", ""):
                    data["verified"] = True
                    return data
            except Exception:
                continue

    # 2. 全球城市库自动推算
    city_info = lookup_city(city_name)
    if city_info is not None:
        city_elements = calc_city_elements(city_info["lat"], city_info["lon"])
        auto_districts = auto_generate_districts(city_info)

        # 转换 auto_districts 格式以兼容 match_user_with_districts
        districts_compat = {}
        for name, info in auto_districts.items():
            districts_compat[name] = {
                **info["elements"],  # 木、火、土、金、水 直接作为 key
                "description": info.get("desc", ""),
                "description_en": info.get("desc_en", ""),
            }

        return {
            "city": city_info["zh"],
            "city_en": city_info["en"],
            "country": city_info["country"],
            "country_en": city_info["country"],
            "description": f"Auto-derived (lat {city_info['lat']}, lon {city_info['lon']})",
            "description_en": f"Auto-derived from coordinates",
            "city_elements": city_elements,
            "districts": districts_compat,
            "verified": False,
            "lat": city_info["lat"],
            "lon": city_info["lon"],
        }

    return None


def load_city_by_filepath(filepath: str) -> Optional[dict]:
    """从自定义 JSON 文件路径加载城市数据。"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            data["verified"] = True
            return data
    except Exception:
        return None


def match_user_with_districts(
    year: int,
    month: int,
    day: int,
    hour: int = 12,
    districts: Optional[dict] = None,
    city_name: Optional[str] = None,
    city_file: Optional[str] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
) -> dict:
    """
    完整匹配流程：生辰八字 → 五行分析 → 区域匹配评分。

    新增参数：
        lat, lon: 直接传入经纬度（用于完全自定义的位置，不在任何城市库中）

    优先级：
    districts > city_file > city_name > (lat, lon) > 默认北京
    """
    city_data = None

    # 优先级：districts > city_file > city_name > (lat,lon) > 默认北京
    if districts is not None:
        city_data = {
            "city": "Custom",
            "city_en": "Custom",
            "country": "",
            "country_en": "",
            "districts": districts,
            "verified": False,
        }
    elif city_file is not None:
        city_data = load_city_by_filepath(city_file)
        if city_data is None:
            raise FileNotFoundError(f"无法加载城市文件：{city_file}")
    elif city_name is not None:
        city_data = load_city(city_name)
        if city_data is None:
            raise ValueError(
                f"未找到城市：{city_name}。"
                f"使用 --list-cities 查看可用城市，或用 --lat/--lon 直接指定坐标。"
            )
    elif lat is not None and lon is not None:
        # 直接用经纬度
        city_elements = calc_city_elements(lat, lon)
        # 创建虚拟城市信息
        city_info = {"zh": f"({lat}, {lon})", "en": f"({lat}, {lon})", "country": "", "lat": lat, "lon": lon}
        auto_districts = auto_generate_districts(city_info)
        districts_compat = {}
        for name, info in auto_districts.items():
            districts_compat[name] = {
                **info["elements"],
                "description": info.get("desc", ""),
                "description_en": info.get("desc_en", ""),
            }
        city_data = {
            "city": f"Custom ({lat}, {lon})",
            "city_en": f"Custom ({lat}, {lon})",
            "country": "",
            "country_en": "",
            "description": f"Auto-derived from coordinates",
            "description_en": f"Auto-derived from coordinates",
            "city_elements": city_elements,
            "districts": districts_compat,
            "verified": False,
            "lat": lat,
            "lon": lon,
        }
    else:
        city_data = load_city("beijing")
        if city_data is None:
            raise RuntimeError("默认城市数据缺失，请检查 cities/ 目录")

    districts_data = city_data["districts"]

    # 1. 计算八字
    bazi = calc_bazi(year, month, day, hour)

    # 2. 五行分析
    element_summary = get_element_summary(bazi)

    # 3. 各区匹配
    matches = []
    for district_name, district_info in districts_data.items():
        # 提取五行权重（兼容两种格式）
        district_elements = {}
        for e in ["木", "火", "土", "金", "水"]:
            district_elements[e] = district_info.get(e, district_info.get("elements", {}).get(e, 0.20))

        result = match_district(element_summary, district_elements)
        matches.append({
            "district": district_name,
            "score": result["total_score"],
            "verdict": result["verdict"],
            "verdict_en": result["verdict_en"],
            "element_scores": result["element_scores"],
            "description": district_info.get("description", ""),
            "description_en": district_info.get("description_en", ""),
        })

    # 按分数排序，去重（自动生成时中英文名双键）
    seen_scores = set()
    unique_matches = []
    for m in matches:
        key = (m["score"], m["district"])
        if key not in seen_scores:
            seen_scores.add(key)
            unique_matches.append(m)
    unique_matches.sort(key=lambda x: x["score"], reverse=True)

    # 去掉重复的英文名区域（如果中文区已经包含了）
    final_matches = []
    seen_zh = set()
    for m in unique_matches:
        # 自动生成的区域同时有中英文名，过滤掉英文版
        district = m["district"]
        # 如果这个区名包含英文名城市名，且前面已有对应中文区，跳过
        is_duplicate = False
        for prev in final_matches:
            if prev["score"] == m["score"] and prev["element_scores"] == m["element_scores"]:
                is_duplicate = True
                break
        if not is_duplicate:
            final_matches.append(m)

    verified = city_data.get("verified", False)

    return {
        "city": {
            "city": city_data.get("city", ""),
            "city_en": city_data.get("city_en", ""),
            "country": city_data.get("country", ""),
            "country_en": city_data.get("country_en", ""),
            "description": city_data.get("description", ""),
            "description_en": city_data.get("description_en", ""),
            "verified": verified,
            "lat": city_data.get("lat"),
            "lon": city_data.get("lon"),
        },
        "bazi": bazi,
        "element_summary": element_summary,
        "matches": final_matches,
        "best_match": final_matches[0] if final_matches else None,
        "worst_match": final_matches[-1] if final_matches else None,
    }


def format_report(result: dict, lang: str = "zh", top_n: int = 99) -> str:
    """
    生成可读的匹配报告（终端输出格式）。
    """
    bazi = result["bazi"]
    summary = result["element_summary"]
    matches = result["matches"][:top_n]
    city = result["city"]
    verified = city.get("verified", False)

    if lang == "zh":
        lines = []
        lines.append("=" * 55)
        lines.append("🔮 五行租房匹配报告")
        lines.append("=" * 55)
        lines.append("")
        lines.append(f"🌍 城市：{city['city']}（{city.get('country', '')}）")
        if city.get("description"):
            lines.append(f"   {city['description']}")
        if not verified:
            lines.append(f"   ⚠️ 此城市为自动推算，精选城市数据更精确")
        lines.append("")
        lines.append(f"📅 生辰八字：{bazi['year']['gan']}{bazi['year']['zhi']}年 "
                     f"{bazi['month']['gan']}{bazi['month']['zhi']}月 "
                     f"{bazi['day']['gan']}{bazi['day']['zhi']}日 "
                     f"{bazi['hour']['gan']}{bazi['hour']['zhi']}时")
        lines.append(f"🎯 日主：{bazi['day_master']}（{bazi['day_master_element']}）")
        lines.append(f"💪 日主强弱：{summary['day_master_strength']}")
        lines.append(f"✅ 喜用神：{', '.join(summary['favorable_elements'])}")
        lines.append(f"❌ 忌神：{', '.join(summary['unfavorable_elements'])}")
        lines.append("")
        lines.append("📊 五行统计：")
        for element, count in summary["counts"].items():
            bar = "█" * count + "░" * (5 - count)
            lines.append(f"  {element} {bar} ({count}/8)")
        lines.append("")
        lines.append(f"🏘️  {city['city']}各区域匹配排名：")
        lines.append("-" * 55)
        for i, m in enumerate(matches, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            lines.append(f"{medal} {m['district']:12s}  {m['score']:.1f}分  {m['verdict']}")
            lines.append(f"   {' ' * 16} {m['description']}")
        lines.append("")
        if not verified:
            lines.append("💡 提示：此城市为自动推算，区域名称是虚拟生成的。")
            lines.append("   精选城市（北京、上海等）有真实的区域数据。")
        lines.append("💡 匹配分数仅供参考，实际租房还需考虑预算、通勤等因素。")
        return "\n".join(lines)
    else:
        lines = []
        lines.append("=" * 55)
        lines.append("🔮 Five Elements Housing Match Report")
        lines.append("=" * 55)
        lines.append("")
        lines.append(f"🌍 City: {city['city_en']} ({city.get('country_en', '')})")
        if city.get("description_en"):
            lines.append(f"   {city['description_en']}")
        if not verified:
            lines.append(f"   ⚠️ Auto-derived — curated cities have more precise districts")
        lines.append("")
        lines.append(f"📅 Birth Time: {bazi['year']['gan']}{bazi['year']['zhi']} "
                     f"{bazi['month']['gan']}{bazi['month']['zhi']} "
                     f"{bazi['day']['gan']}{bazi['day']['zhi']} "
                     f"{bazi['hour']['gan']}{bazi['hour']['zhi']}")
        lines.append(f"🎯 Day Master: {bazi['day_master']} ({bazi['day_master_element']})")
        lines.append(f"💪 Strength: {summary['day_master_strength']}")
        lines.append(f"✅ Favorable: {', '.join(summary['favorable_elements'])}")
        lines.append(f"❌ Unfavorable: {', '.join(summary['unfavorable_elements'])}")
        lines.append("")
        lines.append("📊 Element Counts:")
        for element, count in summary["counts"].items():
            bar = "█" * count + "░" * (5 - count)
            lines.append(f"  {element} {bar} ({count}/8)")
        lines.append("")
        lines.append(f"🏘️  District Rankings in {city['city_en']}:")
        lines.append("-" * 55)
        for i, m in enumerate(matches, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            lines.append(f"{medal} {m['district']:16s}  {m['score']:.1f}  {m['verdict_en']}")
            lines.append(f"   {' ' * 18} {m['description_en']}")
        lines.append("")
        if not verified:
            lines.append("💡 Note: District names are auto-generated. Curated cities have real districts.")
        lines.append("💡 Match scores are for reference only. Budget and commute matter too.")
        return "\n".join(lines)


def format_city_list(lang: str = "zh") -> str:
    """生成可用城市列表（终端输出）。"""
    cities = list_available_cities()
    verified = [c for c in cities if c.get("verified")]
    auto = [c for c in cities if not c.get("verified")]

    if lang == "zh":
        lines = ["📋 可用城市列表：", "-" * 50]
        lines.append("")
        lines.append(f"⭐ 精选城市（{len(verified)}个，有真实区域数据）：")
        for c in verified:
            lines.append(f"  {c['id']:16s}  {c['city']:6s} / {c['city_en']:20s}  [{c['country']}] ({c['district_count']}个区域)")
        lines.append("")
        lines.append(f"🌍 全球城市（{len(auto)}个，自动推算五行）：")
        for c in auto[:30]:  # 只显示前30个
            lines.append(f"  {c['id']:16s}  {c['city']:6s} / {c['city_en']:20s}  [{c['country']}]")
        if len(auto) > 30:
            lines.append(f"  ... 还有 {len(auto) - 30} 个城市，支持任意城市名输入")
        lines.append("")
        lines.append("💡 支持输入任何城市名（中英文），未收录城市将自动推算五行属性")
        return "\n".join(lines)
    else:
        lines = ["📋 Available Cities:", "-" * 50]
        lines.append("")
        lines.append(f"⭐ Verified cities ({len(verified)}, real district data):")
        for c in verified:
            lines.append(f"  {c['id']:16s}  {c['city_en']:20s}  [{c['country_en']}] ({c['district_count']} districts)")
        lines.append("")
        lines.append(f"🌍 Global cities ({len(auto)}, auto-derived):")
        for c in auto[:30]:
            lines.append(f"  {c['id']:16s}  {c['city_en']:20s}  [{c['country']}]")
        if len(auto) > 30:
            lines.append(f"  ... +{len(auto) - 30} more — any city name works")
        lines.append("")
        lines.append("💡 Enter any city name (Chinese/English) — auto-derived for unknown cities")
        return "\n".join(lines)
