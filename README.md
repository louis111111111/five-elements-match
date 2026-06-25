# 🔮 Five Elements Match — 用生辰八字找全球最适合你住的区域

> "I built this because every time I moved, I had no idea which district would feel right. Then I remembered: Chinese metaphysics has been answering this question for 2000 years."
>
> — Now it works for **any city on Earth**.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Live Demo](https://img.shields.io/badge/Live_Demo-blue)](https://yourusername.github.io/five-elements-match/demo/)

👉 **[Try the web demo NOW](https://yourusername.github.io/five-elements-match/demo/)** — zero install, type any city name, see your match + living info.

---

## ⚡ Quick Start (3 lines to run)

```bash
pip install five-elements-match

# Works for ANY city — curated or auto-derived
five-match 1990 6 15 --city Barcelona
five-match 1990 6 15 --city 开罗
five-match 1990 6 15 --lat 48.85 --lon 2.35   # even raw coordinates!
```

---

## 🌍 Works for Every City on Earth

| Type | How it works | Accuracy |
|------|-------------|----------|
| ⭐ **Curated** (5 cities) | Handcrafted district data with real neighborhood names + Element profiles + living info (transit, food, nightlife, schools, safety, cost, culture, nature) | High — real districts with practical info |
| 🌍 **Auto-derived** (105+ cities) | Algorithm calculates Elements from latitude, longitude, and geographic region + auto-generated living tags | Moderate — directional/feature zones |

**Curated cities**: Beijing, Shanghai, London, New York City, Tokyo — with real neighborhoods + 🚇 transit · 🍜 food · 🌙 nightlife · 📚 schools · 🛡️ safety · 💰 cost · 🎭 culture · 🌿 nature

**Auto-derived**: Barcelona, Moscow, Mumbai, Cairo, Lagos, Helsinki, Auckland, São Paulo... and 85 more. Type any name — the algorithm figures it out.

---

## Why This Exists

**3 problems → 1 solution:**

1. **Moving is overwhelming** — 15 districts in one city, which one has good transit? Safe? Affordable?
2. **Ancient wisdom, modern delivery** — Five Elements theory (五行) has guided decisions for 2000+ years. But nobody made it programmable and global.
3. **Not just metaphysics — practical living** — We show both your Five Elements match AND real-life info (transit lines, food scenes, nightlife, school quality, safety, rent level, cultural spots, green spaces).

**What makes this different from other Chinese astrology projects on GitHub:**

| Project | What it does | Stars |
|---------|-------------|-------|
| iztro | Chart calculation (library) | 3.9k |
| ziwei-doushu | Chart calculation (engine) | 2.6k |
| bazi-ziwei-skill | AI-generated readings | 495 |
| **five-elements-match** | **Chart → Geography matching** | 🆕 |

Others calculate your chart. **We connect your chart to physical locations.** That's the novel part.

---

## 📊 Example Output

```bash
$ five-match 1990 6 15 --city Barcelona --lang en --top 3
```

```
=======================================================
🔮 Five Elements Housing Match Report
=======================================================

🌍 City: Barcelona (Spain)
   Auto-derived from coordinates
   ⚠️ Auto-derived — curated cities have more precise districts

📅 Birth Time: 庚午 癸未 丁亥 丙午
🎯 Day Master: 丁 (火)
💪 Strength: 强
✅ Favorable: 金, 土
❌ Unfavorable: 火

📊 Element Counts:
  木 ░░░░░ (0/8)
  火 ████░ (4/8)
  土 █░░░░ (1/8)
  金 █░░░░ (1/8)
  水 ██░░░ (2/8)

🏘️  District Rankings in Barcelona: [🌍 Auto-derived]
🥇 Barcelona Old Town    70.4  Good
🥈 Barcelona Hills       68.5  Good
🥉 Eastern Barcelona     66.1  Good
```

For curated cities (Beijing, Tokyo, etc.), you get **real neighborhood names** instead of directional zones.

---

## 🧠 How It Works

### The Algorithm

```
Birth Date → 生辰八字 (4 pillars × 2 characters)
           → Count 木/火/土/金/水 in 8 characters
           → Day Master (日主) strength: strong vs weak
           → Favorable (喜用神) & Unfavorable (忌神) elements
           → Match against district Element profiles
           → Score 0-100 + verdict
```

### Auto-Derivation for Unknown Cities

When a city isn't in the curated JSON files, we derive its Elements from **geographic principles**:

```
Latitude → North/South axis:
  High latitude (>50°) → Water dominant (cold)
  Mid latitude (35-50°) → Earth dominant (continental)
  Low latitude (<23°) → Fire dominant (tropical)

Longitude → Cultural/Economic region:
  East Asia → Wood (nature, growth)
  Europe → Metal (finance, structure)
  Americas → Metal + Fire (innovation)
  Middle East → Fire (desert, energy)
```

Then we generate **directional zones** (North/South/East/West/Central) and **feature zones** (Seaside/Hills/Downtown/University/Old Town) with Element adjustments.

### Scoring Formula

```
Base: 50
+ Favorable × 50  (max +50)
- Unfavorable × 40 (max -40)
+ Missing Element Bonus +10
± Day Master Adjustment ±10
= 0-100
```

---

## 📁 Project Structure

```
five-elements-match/
├── five_elements_match/  # Python package (pip install this)
│   ├── __init__.py       # Package entry — exposes all APIs
│   ├── five_elements.py  # Core: birth chart + element analysis
│   ├── geo_elements.py   # Auto-derive Elements from coordinates (105+ cities)
│   ├── matcher.py        # Unified engine: curated OR auto-derived
│   ├── cli.py            # CLI (--city, --lat/--lon, --list-cities)
│   └── cities/           # Curated city data (5 detailed + 13 basic)
│       ├── beijing.json  # Real districts + living info 🚇🍜🌙📚🛡️💰🎭🌿
│       ├── shanghai.json
│       ├── london.json
│       ├── newyork.json
│       ├── tokyo.json
│       └── ...
├── demo/
│   └── index.html        # Web demo with bilingual toggle (中/EN) + living info
├── examples/
│   └ custom_city_template.json
├── setup.py
├── LICENSE               # MIT
└── README.md
```

---

## 🔧 Three Ways to Use

### 1. CLI

```bash
five-match 1990 6 15 --city Barcelona    # auto-derived
five-match 1990 6 15 --city beijing      # curated (⭐ real districts)
five-match 1990 6 15 --lat 35.68 --lon 139.65  # raw coordinates
five-match 1990 6 15 --city-file my_city.json   # custom data
five-match --list-cities                 # see all 105+ cities
five-match 1990 6 15 --json              # JSON output for programs
```

### 2. Python Library

```python
from five_elements_match.matcher import match_user_with_districts

# Any city on Earth
result = match_user_with_districts(1990, 6, 15, city_name="Barcelona")
print(result["best_match"]["district"])  # "老城区"
print(result["best_match"]["score"])     # 70.4

# Raw coordinates
result = match_user_with_districts(1990, 6, 15, lat=48.85, lon=2.35)
```

### 3. Web Demo

Open `demo/index.html` — zero dependencies, works offline. Type any city name.

---

## 🤝 Contributing — Add Your City!

The best way to contribute: **add a curated city JSON** so your hometown gets real districts instead of auto-derived zones.

```json
{
  "city": "你的城市名",
  "city_en": "Your City",
  "country": "国家",
  "districts": {
    "District A": {
      "木": 0.25, "火": 0.15, "土": 0.20, "金": 0.15, "水": 0.25,
      "description": "简短描述",
      "description_en": "Short description"
    }
  }
}
```

Drop it in `five_elements_match/cities/`, PR it, and your city goes from 🌍 auto-derived to ⭐ curated.

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=yourusername/five-elements-match&type=Date)](https://star-history.com/#yourusername/five-elements-match&Date)

---

## 🙏 References

- 《三命通会》— Ming dynasty classic on Bazi
- 《渊海子平》— Song dynasty foundation text
- 五行方位: 木东、火南、土中、金西、水北
- Day Master strength analysis: traditional 喜用神/忌神 methodology

---

## 📄 License

MIT — use it, share it, build on it.

---

**If this made you smile, please ⭐ the repo — it really helps!**
