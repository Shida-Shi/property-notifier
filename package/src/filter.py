import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import MAX_RENT

def filter_properties(properties):
    """条件に合う物件だけ絞り込む"""
    
    filtered = []
    
    for prop in properties:
        # 家賃を数字に変換
        rent_str = prop["rent"].replace("万円", "").strip()
        try:
            rent = float(rent_str) * 10000
        except ValueError:
            continue
        
        # 家賃フィルター
        if rent > MAX_RENT:
            continue
        
        filtered.append(prop)
    
    return filtered

def filter_by_score(props_with_scores):
    """AIスコアが低い物件を除外する"""
    
    filtered = []
    
    for item in props_with_scores:
        judge = item["judge"]
        
        # 水回りスコアが5以下は除外
        if judge["water_score"] <= 5:
            continue
        
        # おすすめ度が2以下は除外
        if judge["recommend"] <= 2:
            continue
        
        filtered.append(item)
    
    return filtered


if __name__ == "__main__":
    test_props = [
        {"name": "テスト物件A", "rent": "5万円", "address": "滋賀県"},
        {"name": "テスト物件B", "rent": "9万円", "address": "大阪府"},
        {"name": "テスト物件C", "rent": "3万円", "address": "京都府"},
    ]
    result = filter_properties(test_props)
    print(f"絞り込み後: {len(result)}件")
    for p in result:
        print(p)