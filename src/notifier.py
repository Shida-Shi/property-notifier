import requests
import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import SLACK_WEBHOOK_URL

def send_slack_message(message):
    """Slackにメッセージを送信する"""
    
    data = {
        "text": message
    }
    
    try:
        response = requests.post(SLACK_WEBHOOK_URL, json=data)
        response.raise_for_status()
        print("Slack通知送信成功")
        return True
    except Exception as e:
        print(f"Slack通知エラー: {e}")
        return False

def send_slack_summary(props_with_scores):
    """複数物件をまとめて送信する"""
    
    if not props_with_scores:
        return False
    
    lines = [f"*【新着物件 {len(props_with_scores)}件】*\n"]
    
    for i, item in enumerate(props_with_scores, 1):
        prop = item["prop"]
        judge = item["judge"]
        recommend_stars = "★" * judge["recommend"] + "☆" * (5 - judge["recommend"])
        large_dog = "✓" if judge.get("large_dog_ok") else "⚠️要確認"
        parking = "✓" if judge.get("parking_ok") else "✗"
        
        lines.append(f"─── {i}件目 ───")
        lines.append(f"*{prop['name']}*")
        import re
        rent_match = re.search(r'([\d.]+)万円', prop['rent'])
        rent_clean = f"{rent_match.group(1)}万円" if rent_match else prop['rent']
        lines.append(f"家賃：{rent_clean}")
        lines.append(f"住所：{prop['address']}")
        lines.append(f"大型犬：{large_dog} 駐車場：{parking}")
        lines.append(f"おすすめ：{recommend_stars}")
        lines.append(f"コメント：{judge['comment']}")
        lines.append(f"{prop['url']}\n")
    
    message = "\n".join(lines)
    
    # 長すぎる場合は分割
    if len(message) > 3000:
        mid = len(props_with_scores) // 2
        send_slack_summary(props_with_scores[:mid])
        send_slack_summary(props_with_scores[mid:])
        return True
    
    return send_slack_message(message)

def format_property_message(prop, judge_result):
    """物件情報をフォーマットする"""
    
    recommend_stars = "★" * judge_result["recommend"] + "☆" * (5 - judge_result["recommend"])
    large_dog = "✓" if judge_result.get("large_dog_ok") else "⚠️ 要確認"
    parking = "✓" if judge_result.get("parking_ok") else "✗"
    
    message = f"""
*【新着物件】*
*{prop['name']}*

家賃：{prop['rent']}
住所：{prop['address']}
築年数：{prop['age']}
間取り：{prop['madori']}

--- AI判定 ---
水回り：{judge_result['water_score']}/10
部屋：{judge_result['room_score']}/10
自然度：{judge_result['nature_score']}/10
大型犬OK：{large_dog}
駐車場：{parking}
コメント：{judge_result['comment']}
おすすめ度：{recommend_stars}

{prop['url']}
""".strip()
    
    return message


if __name__ == "__main__":
    result = send_slack_message("テスト送信！物件通知システムが動いています")
    print(result)