"""
five_elements.py — 五行计算核心模块

根据生辰八字计算五行属性，以及五行匹配评分。
"""

# 天干
TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]

# 地支
DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# 天干对应五行
# 甲(阳木) 乙(阴木) 丙(阳火) 丁(阴火) 戊(阳土) 己(阴土) 庚(阳金) 辛(阴金) 壬(阳水) 癸(阴水)
TIAN_GAN_ELEMENT = {
    "甲": "木", "乙": "木",
    "丙": "火", "丁": "火",
    "戊": "土", "己": "土",
    "庚": "金", "辛": "金",
    "壬": "水", "癸": "水",
}

# 地支对应五行
# 寅卯属木，巳午属火，辰戌丑未属土，申酉属金，亥子属水
DI_ZHI_ELEMENT = {
    "寅": "木", "卯": "木",
    "巳": "火", "午": "火",
    "辰": "土", "戌": "土", "丑": "土", "未": "土",
    "申": "金", "酉": "金",
    "亥": "水", "子": "水",
}

# 地支对应生肖（用于显示）
DI_ZHI_ANIMAL = {
    "子": "鼠", "丑": "牛", "寅": "虎", "卯": "兔",
    "辰": "龙", "巳": "蛇", "午": "马", "未": "羊",
    "申": "猴", "酉": "鸡", "戌": "狗", "亥": "猪",
}

# 五行相生：木生火、火生土、土生金、金生水、水生木
ELEMENT_BIRTH = {
    "木": "火",
    "火": "土",
    "土": "金",
    "金": "水",
    "水": "木",
}

# 五行相克：木克土、土克水、水克火、火克金、金克木
ELEMENT_RESTRAIN = {
    "木": "土",
    "土": "水",
    "水": "火",
    "火": "金",
    "金": "木",
}

# 五行对应颜色（用于展示）
ELEMENT_COLOR = {
    "木": "#2ECC71",  # 绿
    "火": "#E74C3C",  # 红
    "土": "#F39C12",  # 黄
    "金": "#ECF0F1",  # 白/银
    "水": "#3498DB",  # 蓝
}

# 五行对应方位（用于展示）
ELEMENT_DIRECTION = {
    "木": "东",
    "火": "南",
    "土": "中",
    "金": "西",
    "水": "北",
}


def get_year_gan_zhi(year: int) -> tuple:
    """
    计算某年的天干地支。
    天干 = (year - 4) % 10
    地支 = (year - 4) % 12
    """
    gan_index = (year - 4) % 10
    zhi_index = (year - 4) % 12
    return TIAN_GAN[gan_index], DI_ZHI[zhi_index]


def get_month_gan_zhi(year: int, month: int) -> tuple:
    """
    计算某年某月的地支（简化版，用月支）。
    正月=寅，二月=卯，...，十二月=丑
    """
    # 月支：正月寅，依次类推
    zhi_index = (month + 1) % 12  # 1月→寅(2)，调整
    # 正确算法：月支固定，月干需根据年干推算
    # 简化：只用地支
    month_zhi = DI_ZHI[(month + 1) % 12]
    return None, month_zhi


def get_day_gan_zhi(year: int, month: int, day: int) -> tuple:
    """
    计算某日的天干地支（简化算法）。
    使用基姆拉尔森计算公式计算日干支索引。
    """
    # 简化：用已知基准日推算
    # 已知 1900年1月1日 为 甲戌日（甲为天干第1，戌为地支第11）
    # 每天干支进1位
    from datetime import date
    base_date = date(1900, 1, 1)
    target_date = date(year, month, day)
    days_diff = (target_date - base_date).days

    gan_index = (days_diff + 6) % 10  # 甲戌日的天干是甲(索引0)，调整
    zhi_index = (days_diff + 10) % 12  # 甲戌日的地支是戌(索引10)，调整

    gan_index = gan_index % 10
    zhi_index = zhi_index % 12

    return TIAN_GAN[gan_index], DI_ZHI[zhi_index]


def calc_bazi_year_month(year: int, month: int) -> tuple:
    """
    计算年月柱的天干地支（更精确的版本）。
    返回 (year_gan, year_zhi, month_gan, month_zhi)
    """
    # 年柱
    year_gan, year_zhi = get_year_gan_zhi(year)

    # 月柱地支：正月=寅，固定
    # 月柱天干：根据年干推算（五虎遁）
    month_zhi_index = (month + 1) % 12  # 调整
    month_zhi = DI_ZHI[month_zhi_index]

    # 五虎遁：根据年干确定正月天干
    year_gan_index = TIAN_GAN.index(year_gan)
    # 五虎遁口诀：甲己之年丙作首，乙庚之岁戊为头，丙辛必定寻庚起，丁壬壬位顺行流，若问戊癸何方发，甲寅之上好追求
    wu_hu_dun = {
        0: 2,   # 甲年 → 丙(2)
        1: 4,   # 乙年 → 戊(4)
        2: 6,   # 丙年 → 庚(6)
        3: 8,   # 丁年 → 壬(8)
        4: 0,   # 戊年 → 甲(0)
        5: 2,   # 己年 → 丙(2)
        6: 4,   # 庚年 → 戊(4)
        7: 6,   # 辛年 → 庚(6)
        8: 8,   # 壬年 → 壬(8)
        9: 0,   # 癸年 → 甲(0)
    }
    first_month_gan_index = wu_hu_dun[year_gan_index]
    month_gan_index = (first_month_gan_index + (month - 1)) % 10
    month_gan = TIAN_GAN[month_gan_index]

    return year_gan, year_zhi, month_gan, month_zhi


def calc_bazi(year: int, month: int, day: int, hour: int = 12) -> dict:
    """
    计算完整的生辰八字。

    参数：
        year: 出生年
        month: 出生月
        day: 出生日
        hour: 出生时辰（0-23，会转换为12时辰）

    返回：
        包含四柱（年柱、月柱、日柱、时柱）的字典
    """
    # 时辰对应表（24小时 → 12地支）
    hour_zhi_index = min(hour // 2, 11)
    if hour == 23:  # 子时特殊：23:00-00:00 为夜子时
        hour_zhi_index = 0
    hour_zhi = DI_ZHI[hour_zhi_index]

    # 年柱
    year_gan, year_zhi = get_year_gan_zhi(year)

    # 月柱（使用五虎遁）
    year_gan_index = TIAN_GAN.index(year_gan)
    wu_hu_dun = {
        0: 2, 1: 4, 2: 6, 3: 8, 4: 0,
        5: 2, 6: 4, 7: 6, 8: 8, 9: 0,
    }
    first_month_gan_index = wu_hu_dun[year_gan_index]
    month_zhi_index = (month + 1) % 12
    month_zhi = DI_ZHI[month_zhi_index]
    month_gan_index = (first_month_gan_index + (month - 1)) % 10
    month_gan = TIAN_GAN[month_gan_index]

    # 日柱
    day_gan, day_zhi = get_day_gan_zhi(year, month, day)

    # 时柱（使用五鼠遁）
    day_gan_index = TIAN_GAN.index(day_gan)
    # 五鼠遁：甲己还加甲，乙庚丙作初，丙辛从戊起，丁壬庚子居，戊癸何方发，壬子是真途
    wu_shu_dun = {
        0: 0, 1: 2, 2: 4, 3: 6, 4: 8,
        5: 0, 6: 2, 7: 4, 8: 6, 9: 8,
    }
    first_hour_gan_index = wu_shu_dun[day_gan_index]
    hour_gan_index = (first_hour_gan_index + hour_zhi_index) % 10
    hour_gan = TIAN_GAN[hour_gan_index]

    return {
        "year": {"gan": year_gan, "zhi": year_zhi},
        "month": {"gan": month_gan, "zhi": month_zhi},
        "day": {"gan": day_gan, "zhi": day_zhi},
        "hour": {"gan": hour_gan, "zhi": hour_zhi},
        "day_master": day_gan,  # 日主 = 日干
        "day_master_element": TIAN_GAN_ELEMENT[day_gan],
    }


def count_elements_in_bazi(bazi: dict) -> dict:
    """
    统计八字中五行的数量。
    统计四柱的天干+地支的五行属性。
    """
    counts = {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0}

    for pillar in ["year", "month", "day", "hour"]:
        gan = bazi[pillar]["gan"]
        zhi = bazi[pillar]["zhi"]
        counts[TIAN_GAN_ELEMENT[gan]] += 1
        counts[DI_ZHI_ELEMENT[zhi]] += 1

    return counts


def get_element_summary(bazi: dict) -> dict:
    """
    生成五行分析报告。
    """
    counts = count_elements_in_bazi(bazi)
    day_master_element = bazi["day_master_element"]

    # 分析喜用神（简化版）
    # 规则：日主弱需要生扶（同类+生我），日主强需要克泄（异类+我克）
    day_master_count = counts[day_master_element]

    # 找同类（同元素 + 生我元素）
    birth_element = None
    for k, v in ELEMENT_BIRTH.items():
        if v == day_master_element:
            birth_element = k
            break

    same_type_count = day_master_count + counts.get(birth_element, 0)

    # 判断日主强弱
    if same_type_count >= 3:
        strength = "强"
        # 喜克泄耗（异类、我克、克我）
        favorable = [ELEMENT_RESTRAIN.get(day_master_element), ELEMENT_BIRTH.get(day_master_element)]
        unfavorable = [day_master_element, birth_element]
    else:
        strength = "弱"
        # 喜生扶（同类、生我）
        favorable = [day_master_element, birth_element]
        unfavorable = [ELEMENT_RESTRAIN.get(day_master_element), ELEMENT_BIRTH.get(day_master_element)]

    # 找最缺的五行
    min_element = min(counts, key=counts.get)
    max_element = max(counts, key=counts.get)

    return {
        "counts": counts,
        "day_master": bazi["day_master"],
        "day_master_element": day_master_element,
        "day_master_strength": strength,
        "favorable_elements": [e for e in favorable if e],
        "unfavorable_elements": [e for e in unfavorable if e],
        "most_lacking": min_element if counts[min_element] == 0 else None,
        "most_excess": max_element if counts[max_element] >= 3 else None,
    }


def match_district(element_summary: dict, district_elements: dict) -> dict:
    """
    计算用户五行与城区的匹配度。

    评分逻辑：
    - 基础分 50
    - 喜用神区 → 加分（权重越高分越高）
    - 忌神区 → 减分
    - 缺的五行 → 区里有则加分（补缺）
    - 最终归一化到 0-100
    """
    counts = element_summary["counts"]
    favorable = set(element_summary["favorable_elements"])
    unfavorable = set(element_summary["unfavorable_elements"])

    # 计算喜用神总权重、忌神总权重
    favorable_weight = sum(district_elements.get(e, 0) for e in favorable)
    unfavorable_weight = sum(district_elements.get(e, 0) for e in unfavorable)

    # 基础分 50
    # 喜用神权重高 → 加分，忌神权重高 → 减分
    score = 50
    score += favorable_weight * 50   # 喜用神最多 +50
    score -= unfavorable_weight * 40  # 忌神最多 -40

    # 补缺加分：用户缺的五行，区里有 → 每个 +10
    for element in ["木", "火", "土", "金", "水"]:
        if counts.get(element, 0) == 0 and district_elements.get(element, 0) >= 0.15:
            score += 10

    # 日主过强/过弱的特殊调整
    day_master_element = element_summary["day_master_element"]
    day_master_count = counts[day_master_element]
    if element_summary["day_master_strength"] == "强" and district_elements.get(day_master_element, 0) >= 0.25:
        score -= 10  # 日主已强，区里还很多同元素 → 减分
    if element_summary["day_master_strength"] == "弱" and district_elements.get(day_master_element, 0) >= 0.25:
        score += 10  # 日主弱，区里多同元素 → 加分（补身）

    score = max(0, min(100, score))

    # 生成评价
    if score >= 80:
        verdict = "大吉 ⭐⭐⭐⭐⭐"
        verdict_en = "Excellent Match"
    elif score >= 65:
        verdict = "吉 ⭐⭐⭐⭐"
        verdict_en = "Good Match"
    elif score >= 50:
        verdict = "中吉 ⭐⭐⭐"
        verdict_en = "Moderate Match"
    elif score >= 35:
        verdict = "平 ⭐⭐"
        verdict_en = "Fair Match"
    else:
        verdict = "忌 ⭐"
        verdict_en = "Poor Match"

    # 各元素细分（用于展示）
    element_scores = {}
    for element in ["木", "火", "土", "金", "水"]:
        w = district_elements.get(element, 0)
        if element in favorable:
            element_scores[element] = min(100, 50 + w * 50)
        elif element in unfavorable:
            element_scores[element] = max(0, 50 - w * 40)
        else:
            element_scores[element] = 50

    return {
        "total_score": round(score, 1),
        "verdict": verdict,
        "verdict_en": verdict_en,
        "element_scores": element_scores,
        "favorable_weight": round(favorable_weight, 3),
        "unfavorable_weight": round(unfavorable_weight, 3),
    }
