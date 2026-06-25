"""
geo_elements.py — 根据地理坐标自动推算五行属性

核心原理：
  五行方位 — 木东、火南、土中、金西、水北
  纬度 → 南北 → 火/水
  经度 → 东西 → 木/金
  地形特征 → 土（山地）、水（海滨、河流）

  不需要任何城市数据文件，输入经纬度即可得出五行权重。
  精选城市的 JSON 数据提供更精确的区域划分，但全球任意位置
  都可以自动推算。
"""

# ============================================================
# 全球主要城市坐标库（内置，无需外部依赖）
# ============================================================
# 格式: { "英文键": (中文名, 英文名, 国家, 纬度, 经度) }
WORLD_CITIES = {
    # === 中国 ===
    "beijing":     ("北京",     "Beijing",       "中国",   39.9042, 116.4074),
    "shanghai":    ("上海",     "Shanghai",      "中国",   31.2304, 121.4737),
    "shenzhen":    ("深圳",     "Shenzhen",      "中国",   22.5431, 114.0579),
    "guangzhou":   ("广州",     "Guangzhou",     "中国",   23.1291, 113.2644),
    "chengdu":     ("成都",     "Chengdu",       "中国",   30.5728, 104.0668),
    "hangzhou":    ("杭州",     "Hangzhou",      "中国",   30.2741, 120.1551),
    "nanjing":     ("南京",     "Nanjing",       "中国",   32.0603, 118.7969),
    "xian":        ("西安",     "Xi'an",         "中国",   34.3416, 108.9398),
    "wuhan":       ("武汉",     "Wuhan",         "中国",   30.5928, 114.3055),
    "chongqing":   ("重庆",     "Chongqing",     "中国",   29.4316, 106.9123),
    "tianjin":     ("天津",     "Tianjin",       "中国",   39.3434, 117.3616),
    "suzhou":      ("苏州",     "Suzhou",        "中国",   31.2990, 120.5853),
    "dongguan":    ("东莞",     "Dongguan",      "中国",   23.0489, 113.7446),
    "foshan":      ("佛山",     "Foshan",        "中国",   23.0218, 113.1218),
    "zhengzhou":   ("郑州",     "Zhengzhou",     "中国",   34.7466, 113.6254),
    "changsha":    ("长沙",     "Changsha",      "中国",   28.2282, 112.9388),
    "qingdao":     ("青岛",     "Qingdao",       "中国",   36.0671, 120.3826),
    "harbin":      ("哈尔滨",   "Harbin",        "中国",   45.8038, 126.5350),
    "dalian":      ("大连",     "Dalian",        "中国",   38.9140, 121.6147),
    "kunming":     ("昆明",     "Kunming",       "中国",   25.0389, 102.7183),
    "hongkong":    ("香港",     "Hong Kong",     "中国",   22.3193, 114.1694),
    "macau":       ("澳门",     "Macau",         "中国",   22.1987, 113.5439),
    "taipei":      ("台北",     "Taipei",        "中国台湾", 25.0330, 121.5654),
    # === 日本 ===
    "tokyo":       ("东京",     "Tokyo",         "日本",   35.6762, 139.6503),
    "osaka":       ("大阪",     "Osaka",         "日本",   34.6937, 135.5023),
    "yokohama":    ("横滨",     "Yokohama",      "日本",   35.4442, 139.6381),
    "nagoya":      ("名古屋",   "Nagoya",        "日本",   35.1815, 136.9069),
    "kyoto":       ("京都",     "Kyoto",         "日本",   35.0116, 135.7677),
    "sapporo":     ("札幌",     "Sapporo",       "日本",   43.0621, 141.3544),
    "fukuoka":     ("福冈",     "Fukuoka",       "日本",   33.5904, 130.4017),
    # === 韩国 ===
    "seoul":       ("首尔",     "Seoul",         "韩国",   37.5665, 126.9780),
    "busan":       ("釜山",     "Busan",         "韩国",   35.1796, 129.0756),
    # === 东南亚 ===
    "singapore":   ("新加坡",   "Singapore",     "新加坡", 1.3521,  103.8198),
    "bangkok":     ("曼谷",     "Bangkok",       "泰国",   13.7563, 100.5018),
    "ho_chi_minh": ("胡志明",   "Ho Chi Minh",   "越南",   10.8231, 106.6297),
    "jakarta":     ("雅加达",   "Jakarta",       "印尼",   -6.2088, 106.8456),
    "manila":      ("马尼拉",   "Manila",        "菲律宾", 14.5995, 120.9842),
    "kuala_lumpur":("吉隆坡",   "Kuala Lumpur",  "马来西亚", 3.1390, 101.6869),
    # === 中东/印度 ===
    "dubai":       ("迪拜",     "Dubai",         "阿联酋", 25.2048, 55.2708),
    "abu_dhabi":   ("阿布扎比", "Abu Dhabi",     "阿联酋", 24.4539, 54.3773),
    "mumbai":      ("孟买",     "Mumbai",        "印度",   19.0760, 72.8777),
    "delhi":       ("德里",     "Delhi",         "印度",   28.7041, 77.1025),
    "bangalore":   ("班加罗尔", "Bangalore",     "印度",   12.9716, 77.5946),
    "istanbul":    ("伊斯坦布尔","Istanbul",      "土耳其", 41.0082, 28.9784),
    # === 欧洲 ===
    "london":      ("伦敦",     "London",        "英国",   51.5074, -0.1278),
    "paris":       ("巴黎",     "Paris",         "法国",   48.8566,  2.3522),
    "berlin":      ("柏林",     "Berlin",        "德国",   52.5200, 13.4050),
    "madrid":      ("马德里",   "Madrid",        "西班牙", 40.4168, -3.7038),
    "rome":        ("罗马",     "Rome",          "意大利", 41.9028, 12.4964),
    "amsterdam":   ("阿姆斯特丹","Amsterdam",     "荷兰",   52.3676,  4.9041),
    "moscow":      ("莫斯科",   "Moscow",        "俄罗斯", 55.7558, 37.6173),
    "vienna":      ("维也纳",   "Vienna",        "奥地利", 48.2082, 16.3738),
    "prague":      ("布拉格",   "Prague",        "捷克",   50.0755, 14.4378),
    "zurich":      ("苏黎世",   "Zurich",        "瑞士",   47.3769,  8.5417),
    "stockholm":   ("斯德哥尔摩","Stockholm",     "瑞典",   59.3293, 18.0686),
    "lisbon":      ("里斯本",   "Lisbon",        "葡萄牙", 38.7223, -9.1393),
    "dublin":      ("都柏林",   "Dublin",        "爱尔兰", 53.3498, -6.2603),
    "brussels":    ("布鲁塞尔", "Brussels",      "比利时", 50.8503,  4.3517),
    "helsinki":    ("赫尔辛基", "Helsinki",      "芬兰",   60.1699, 24.9384),
    "barcelona":   ("巴塞罗那", "Barcelona",     "西班牙", 41.3874,  2.1686),
    "milan":       ("米兰",     "Milan",         "意大利", 45.4642,  9.1900),
    "munich":      ("慕尼黑",   "Munich",        "德国",   48.1351, 11.5820),
    "copenhagen":  ("哥本哈根", "Copenhagen",    "丹麦",   55.6761, 12.5683),
    "oslo":        ("奥斯陆",   "Oslo",          "挪威",   59.9139, 10.7522),
    "warsaw":      ("华沙",     "Warsaw",        "波兰",   52.2297, 21.0122),
    "bucharest":   ("布加勒斯特","Bucharest",     "罗马尼亚", 44.4268, 26.1025),
    "athens":      ("雅典",     "Athens",        "希腊",   37.9838, 23.7275),
    "edinburgh":   ("爱丁堡",   "Edinburgh",     "英国",   55.9533, -3.1883),
    # === 北美 ===
    "newyork":     ("纽约",     "New York City", "美国",   40.7128, -74.0060),
    "los_angeles": ("洛杉矶",   "Los Angeles",   "美国",   34.0522, -118.2437),
    "san_francisco":("旧金山",  "San Francisco", "美国",   37.7749, -122.4194),
    "chicago":     ("芝加哥",   "Chicago",       "美国",   41.8781, -87.6298),
    "boston":      ("波士顿",   "Boston",        "美国",   42.3601, -71.0589),
    "seattle":     ("西雅图",   "Seattle",       "美国",   47.6062, -122.3321),
    "miami":       ("迈阿密",   "Miami",         "美国",   25.7617, -80.1918),
    "toronto":     ("多伦多",   "Toronto",       "加拿大", 43.6532, -79.3832),
    "vancouver":   ("温哥华",   "Vancouver",     "加拿大", 49.2827, -123.1207),
    "montreal":    ("蒙特利尔", "Montreal",      "加拿大", 45.5017, -73.5673),
    "washington_dc":("华盛顿", "Washington DC",  "美国",   38.9072, -77.0369),
    "houston":     ("休斯顿",   "Houston",       "美国",   29.7604, -95.3698),
    "austin":      ("奥斯汀",   "Austin",        "美国",   30.2672, -97.7431),
    "portland":    ("波特兰",   "Portland",      "美国",   45.5055, -122.6750),
    "denver":      ("丹佛",     "Denver",        "美国",   39.7392, -104.9903),
    "atlanta":     ("亚特兰大", "Atlanta",       "美国",   33.7490, -84.3880),
    "dallas":      ("达拉斯",   "Dallas",        "美国",   32.7767, -96.7970),
    "san_diego":   ("圣地亚哥", "San Diego",     "美国",   32.7157, -117.1611),
    "phoenix":     ("凤凰城",   "Phoenix",       "美国",   33.4484, -112.0740),
    "mexico_city": ("墨西哥城", "Mexico City",   "墨西哥", 19.4326, -99.1332),
    # === 南美 ===
    "sao_paulo":   ("圣保罗",   "São Paulo",     "巴西",  -23.5505, -46.6333),
    "rio":         ("里约",     "Rio de Janeiro","巴西",  -22.9068, -43.1729),
    "bogota":      ("波哥大",   "Bogotá",        "哥伦比亚", 4.7110, -74.0721),
    "lima":        ("利马",     "Lima",          "秘鲁",  -12.0464, -77.0428),
    "buenos_aires":("布宜诺斯艾利斯","Buenos Aires","阿根廷",-34.6037, -58.3816),
    "santiago":    ("圣地亚哥", "Santiago",      "智利",  -33.4489, -70.6693),
    # === 大洋洲 ===
    "sydney":      ("悉尼",     "Sydney",        "澳大利亚",-33.8688, 151.2093),
    "melbourne":   ("墨尔本",   "Melbourne",     "澳大利亚",-37.8136, 144.9631),
    "brisbane":    ("布里斯班", "Brisbane",      "澳大利亚",-27.4698, 153.0251),
    "perth":       ("珀斯",     "Perth",         "澳大利亚",-31.9505, 115.8605),
    "auckland":    ("奥克兰",   "Auckland",      "新西兰", -36.8485, 174.7633),
    # === 非洲 ===
    "cape_town":   ("开普敦",   "Cape Town",     "南非",  -33.9249, 18.4241),
    "johannesburg":("约翰内斯堡","Johannesburg",  "南非",  -26.2041, 28.0473),
    "nairobi":     ("内罗毕",   "Nairobi",       "肯尼亚", -1.2921, 36.8219),
    "cairo":       ("开罗",     "Cairo",         "埃及",   30.0444, 31.2357),
    "lagos":       ("拉各斯",   "Lagos",         "尼日利亚", 6.5244, 3.3792),
    "casablanca":  ("卡萨布兰卡","Casablanca",    "摩洛哥", 33.5731, -7.5898),
}


def lookup_city(name: str) -> dict:
    """
    从内置城市库中查找城市坐标。
    支持模糊匹配：英文键名、中文名、英文名（忽略大小写和空格）。

    返回:
        {"key": "...", "zh": "...", "en": "...", "country": "...", "lat": ..., "lon": ...}
        如果找不到返回 None
    """
    name_lower = name.lower().replace(" ", "").replace("-", "").replace("'", "").replace(".", "")

    # 1. 精确匹配键名
    for key, (zh, en, country, lat, lon) in WORLD_CITIES.items():
        key_clean = key.lower().replace("_", "")
        if key_clean == name_lower:
            return {"key": key, "zh": zh, "en": en, "country": country, "lat": lat, "lon": lon}

    # 2. 匹配中文名
    for key, (zh, en, country, lat, lon) in WORLD_CITIES.items():
        if zh == name:
            return {"key": key, "zh": zh, "en": en, "country": country, "lat": lat, "lon": lon}

    # 3. 匹配英文名（模糊）
    for key, (zh, en, country, lat, lon) in WORLD_CITIES.items():
        en_clean = en.lower().replace(" ", "").replace("-", "").replace("'", "")
        if en_clean == name_lower:
            return {"key": key, "zh": zh, "en": en, "country": country, "lat": lat, "lon": lon}

    return None


def calc_city_elements(lat: float, lon: float) -> dict:
    """
    根据经纬度自动推算城市五行权重。

    算法原理：
      五行方位对应 — 木东、火南、土中、金西、水北

      1. 纬度因子 → 南北属性
         - 北半球北方（纬度 > 45°）→ 水气偏旺
         - 北半球南方（纬度 < 23°）→ 火气偏旺
         - 中间地带 → 土气偏旺

      2. 经度因子 → 东西属性
         - 东经（相对本区域中心偏东）→ 木气偏旺
         - 西经 / 本区域偏西 → 金气偏旺

      3. 赤道附近 → 火气强（太阳直射）
      4. 极地附近 → 水气强（寒冷）
      5. 大陆中心 → 土气强（陆地稳定）

    返回:
        {"木": float, "火": float, "土": float, "金": float, "水": float}
        各值在 0.10 ~ 0.40 之间，总和 = 1.0
    """
    # --- 基础权重（每个城市都有一个基准五行）---
    base = {"木": 0.20, "火": 0.20, "土": 0.20, "金": 0.20, "水": 0.20}

    # --- 纬度调整：南北属性 ---
    abs_lat = abs(lat)
    if abs_lat >= 50:
        # 高纬度 → 寒冷 → 水+0.10, 火-0.05, 土+0.05（冰雪覆盖=水+土）
        base["水"] += 0.10
        base["火"] -= 0.05
        base["土"] += 0.05
    elif abs_lat >= 35:
        # 中纬度 → 平衡 → 土+0.05（大陆中心感）
        base["土"] += 0.05
    elif abs_lat >= 23:
        # 亚热带 → 略偏火
        base["火"] += 0.05
        base["水"] -= 0.05
    else:
        # 赤道附近 → 火气旺
        base["火"] += 0.10
        base["水"] -= 0.05

    # --- 经度调整：东西属性 ---
    # 经度本身没有五行意义，但相对区域中心有：
    # 用经度 % 360 映射到方位圆（东=木、南=火、西=金、北=水）
    # 将经度映射到方位角：0°=东(木)，90°=南(火)，180°=西(金)，270°=北(水)
    # 但这太机械了，改为：根据经度所在的"文化区域"微调

    # 东亚（100-145°E）→ 木气偏旺（东方文化、自然景观丰富）
    if 100 <= lon <= 145:
        base["木"] += 0.05
        base["金"] -= 0.05
    # 欧洲（-10 ~ 40°E）→ 金气偏旺（西方、金融中心）
    elif -10 <= lon <= 40:
        base["金"] += 0.05
        base["木"] -= 0.05
    # 北美（-130 ~ -60°E）→ 金气偏旺 + 火气（创新）
    elif -130 <= lon <= -60:
        base["金"] += 0.05
        base["火"] += 0.05
        base["木"] -= 0.05
        base["水"] -= 0.05
    # 中东（40 ~ 65°E）→ 火气偏旺（沙漠、高温）
    elif 40 <= lon <= 65:
        base["火"] += 0.10
        base["水"] -= 0.05
        base["金"] += 0.05
    # 南美/非洲（-80 ~ -35°W 或  -20 ~ 50°E 南半球）→ 木气（热带雨林）
    elif lon <= -35 or (lon >= 20 and lat < 0):
        base["木"] += 0.05
        base["火"] += 0.05
        base["金"] -= 0.05

    # --- 海岸线调整 ---
    # 这需要更精细的数据，简化处理：根据经纬度判断是否是典型海滨城市
    # 暂时不加，让 curated JSON 处理细节

    # --- 归一化 ---
    # 确保所有值在 0.10 ~ 0.40 之间
    for e in base:
        base[e] = max(0.10, min(0.40, base[e]))

    # 总和归一化到 1.0
    total = sum(base.values())
    if total != 1.0:
        for e in base:
            base[e] = round(base[e] / total, 4)

    # 最终确保总和 = 1.0（微调最大值）
    total = sum(base.values())
    diff = 1.0 - total
    max_el = max(base, key=base.get)
    base[max_el] = round(base[max_el] + diff, 4)

    return base


def calc_district_elements(
    city_elements: dict,
    direction: str = "",
    feature: str = "",
) -> dict:
    """
    根据方位和地理特征推算城区五行权重。

    参数:
        city_elements: 城市基础五行权重（来自 calc_city_elements）
        direction: 相对城市中心的方位 — "东"/"南"/"西"/"北"/"中"/"东北"/"东南"/"西南"/"西北"
                   或英文 "east"/"south"/"west"/"north"/"center"/"NE"/"SE"/"SW"/"NW"
        feature: 地理特征 — "海滨"/"山地"/"商业"/"高校"/"老城"/"新城"/"工业区"
                 或英文 "waterfront"/"mountain"/"commercial"/"university"/"old_city"/"new_dev"/"industrial"

    返回:
        {"木": float, "火": float, "土": float, "金": float, "水": float}
    """
    # 从城市基础五行出发
    el = dict(city_elements)

    # 方位微调
    DIRECTION_BOOST = {
        "东": {"木": 0.08}, "east": {"木": 0.08},
        "南": {"火": 0.08}, "south": {"火": 0.08},
        "西": {"金": 0.08}, "west": {"金": 0.08},
        "北": {"水": 0.08}, "north": {"水": 0.08},
        "中": {"土": 0.08}, "center": {"土": 0.08},
        "东北": {"木": 0.05, "水": 0.03}, "NE": {"木": 0.05, "水": 0.03},
        "东南": {"木": 0.05, "火": 0.03}, "SE": {"木": 0.05, "火": 0.03},
        "西南": {"金": 0.03, "火": 0.05}, "SW": {"金": 0.03, "火": 0.05},
        "西北": {"金": 0.05, "水": 0.03}, "NW": {"金": 0.05, "水": 0.03},
    }

    dir_lower = direction.lower() if direction else ""
    dir_key = direction if direction in DIRECTION_BOOST else dir_lower
    if dir_key in DIRECTION_BOOST:
        for e, boost in DIRECTION_BOOST[dir_key].items():
            el[e] += boost
        # 从其他元素中减去保持总和
        others = [x for x in el if x not in DIRECTION_BOOST[dir_key]]
        per_other = sum(DIRECTION_BOOST[dir_key].values()) / len(others)
        for e in others:
            el[e] -= per_other

    # 地理特征微调
    FEATURE_BOOST = {
        "海滨": {"水": 0.15, "火": -0.05}, "waterfront": {"水": 0.15, "火": -0.05},
        "山地": {"木": 0.10, "土": 0.05}, "mountain": {"木": 0.10, "土": 0.05},
        "商业": {"金": 0.10, "火": 0.05}, "commercial": {"金": 0.10, "火": 0.05},
        "高校": {"木": 0.10, "水": 0.05}, "university": {"木": 0.10, "水": 0.05},
        "老城": {"土": 0.08, "金": 0.05}, "old_city": {"土": 0.08, "金": 0.05},
        "新城": {"火": 0.08, "金": 0.05}, "new_dev": {"火": 0.08, "金": 0.05},
        "工业区": {"金": 0.12, "土": 0.03}, "industrial": {"金": 0.12, "土": 0.03},
        "河流": {"水": 0.10, "木": 0.03}, "river": {"水": 0.10, "木": 0.03},
        "公园": {"木": 0.12, "水": 0.03}, "park": {"木": 0.12, "水": 0.03},
    }

    feat_lower = feature.lower() if feature else ""
    feat_key = feature if feature in FEATURE_BOOST else feat_lower
    if feat_key in FEATURE_BOOST:
        for e, boost in FEATURE_BOOST[feat_key].items():
            el[e] += boost
        # 归一化：从涨幅最大的非影响元素中减
        neutral = [x for x in el if x not in FEATURE_BOOST[feat_key] or FEATURE_BOOST[feat_key][x] <= 0]
        if neutral:
            per = sum(abs(v) for v in FEATURE_BOOST[feat_key].values()) / len(neutral)
            for e in neutral:
                el[e] -= per

    # 归一化到 [0.10, 0.40] 并总和=1.0
    for e in el:
        el[e] = max(0.10, min(0.40, el[e]))

    total = sum(el.values())
    for e in el:
        el[e] = round(el[e] / total, 4)

    # 微调确保总和=1.0
    total = sum(el.values())
    diff = 1.0 - total
    max_el = max(el, key=el.get)
    el[max_el] = round(el[max_el] + diff, 4)

    return el


def auto_generate_districts(city_info: dict) -> dict:
    """
    为没有 curated JSON 的城市自动生成虚拟区域。

    策略：生成 5 个方位区 + 3-5 个特征区 = 8-10 个区域
    每个区域 = 城市基础五行 + 方位微调 + 特征微调

    参数:
        city_info: lookup_city() 返回的城市信息 dict

    返回:
        {区域名: {"elements": {...}, "desc": "...", "desc_en": "..."}}
    """
    city_elements = calc_city_elements(city_info["lat"], city_info["lon"])
    zh = city_info["zh"]
    en = city_info["en"]

    districts = {}

    # === 5 个方位区 ===
    DIR_ZH_EN = [
        ("东", "east", "Eastern", "东"),
        ("南", "south", "Southern", "南"),
        ("西", "west", "Western", "西"),
        ("北", "north", "Northern", "北"),
        ("中", "center", "Central", "中"),
    ]
    for d_zh, d_en_key, d_en_name, d_dir in DIR_ZH_EN:
        name_zh = f"{zh}{d_zh}部"
        name_en = f"{d_en_name} {en}"
        elements = calc_district_elements(city_elements, direction=d_dir)
        desc_zh = f"{zh}的{d_zh}部区域，{d_dir}方五行属性"
        desc_en = f"The {d_en_name.lower()} part of {en}"
        districts[name_zh] = {
            "elements": elements,
            "desc": desc_zh,
            "desc_en": desc_en,
        }
        # 同时存英文名作为备用键
        districts[name_en] = {
            "elements": elements,
            "desc": desc_zh,
            "desc_en": desc_en,
        }

    # === 5 个特征区 ===
    FEATURE_ZH_EN = [
        ("海滨区", f"{en} Seaside", "海滨", "waterfront", f"{zh}的海滨区域", f"Seaside area of {en}"),
        ("山区", f"{en} Hills", "山地", "mountain", f"{zh}的山地区域", f"Hill/mountain area of {en}"),
        ("商业中心", f"{en} Downtown", "商业", "commercial", f"{zh}的繁华商业中心", f"Downtown commercial hub of {en}"),
        ("大学区", f"{en} University Area", "高校", "university", f"{zh}的学术研究区域", f"University district of {en}"),
        ("老城区", f"{en} Old Town", "老城", "old_city", f"{zh}的历史文化区域", f"Historic old town of {en}"),
    ]
    for name_zh, name_en, feat_zh, feat_en, desc_zh, desc_en in FEATURE_ZH_EN:
        elements = calc_district_elements(city_elements, feature=feat_en)
        districts[name_zh] = {
            "elements": elements,
            "desc": desc_zh,
            "desc_en": desc_en,
        }
        districts[name_en] = {
            "elements": elements,
            "desc": desc_zh,
            "desc_en": desc_en,
        }

    return districts


def list_all_cities() -> list:
    """列出内置城市库中所有城市（用于 CLI / API）。"""
    result = []
    for key, (zh, en, country, lat, lon) in WORLD_CITIES.items():
        elements = calc_city_elements(lat, lon)
        result.append({
            "key": key,
            "zh": zh,
            "en": en,
            "country": country,
            "lat": lat,
            "lon": lon,
            "elements": elements,
        })
    return result
