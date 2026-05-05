import re
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import MAX_RENT

MIN_RENT = 40000

KODATE_KEYWORDS = ["戸建", "一戸建", "貸家", "テラスハウス", "平家", "平屋", "一軒家"]

# 狭すぎる間取りは除外
NG_MADORI = ["1K", "1R", "1DK", "ワンルーム"]

def filter_properties(properties):
    """条件に合う物件だけ絞り込む"""
    
    filtered = []
    
    for prop in properties:
        rent_clean = prop["rent"].replace('\xa0', ' ')
        rent_match = re.search(r'([\d.]+)万円', rent_clean)
        if not rent_match:
            continue
        try:
            rent = float(rent_match.group(1)) * 10000
        except ValueError:
            continue
        
        if rent > MAX_RENT:
            continue
        if rent < MIN_RENT:
            continue
        
        # 戸建てフィルター
        name = prop.get("name", "")
        is_kodate = any(kw in name for kw in KODATE_KEYWORDS)
        if not is_kodate:
            continue
        
        # 狭すぎる間取りを除外
        madori = prop.get("madori", "")
        rent_str = prop.get("rent", "")
        if any(ng in madori or ng in rent_str or ng in name for ng in NG_MADORI):
            continue
        
        filtered.append(prop)
    
    return filtered

def filter_by_score(props_with_scores):
    """AIスコアが低い物件を除外する"""
    
    filtered = []
    
    for item in props_with_scores:
        judge = item["judge"]
        prop = item["prop"]
        
        has_images = len(prop.get("image_urls", [])) > 0
        if has_images and judge["water_score"] <= 5:
            continue
        
        if judge["recommend"] < 4:
            continue
        
        filtered.append(item)
    
    return filtered