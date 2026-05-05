import requests
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import LINE_CHANNEL_ACCESS_TOKEN, LINE_USER_ID

def send_line_message(message):
    """LINEにメッセージを送信する"""
    
    url = "https://api.line.me/v2/bot/message/push"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}"
    }
    
    data = {
        "to": LINE_USER_ID,
        "messages": [
            {
                "type": "text",
                "text": message
            }
        ]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        print("LINE通知送信成功")
        return True
    except Exception as e:
        print(f"LINE通知エラー: {e}")
        return False

def format_property_message(prop, judge_result):
    """物件情報をLINE通知用にフォーマットする"""
    
    recommend_stars = "★" * judge_result["recommend"] + "☆" * (5 - judge_result["recommend"])
    
    message = f"""
【新着物件】
{prop['name']}

家賃：{prop['rent']}
住所：{prop['address']}
築年数：{prop['age']}
間取り：{prop['madori']}

--- AI判定 ---
水回り：{judge_result['water_score']}/10
部屋：{judge_result['room_score']}/10
自然度：{judge_result['nature_score']}/10
コメント：{judge_result['comment']}
おすすめ度：{recommend_stars}

{prop['url']}
""".strip()
    
    return message


if __name__ == "__main__":
    # テスト用（送信はしない）
    test_prop = {
        "name": "甲津畑邸",
        "rent": "4.9万円",
        "address": "滋賀県東近江市甲津畑町",
        "age": "築23年",
        "madori": "7DK",
        "url": "https://suumo.jp/chintai/jnc_000099613474/"
    }
    test_judge = {
        "water_score": 8,
        "room_score": 7,
        "nature_score": 9,
        "comment": "水回り綺麗で自然豊か",
        "recommend": 4
    }
    message = format_property_message(test_prop, test_judge)
    print(message)
    print("\n--- 上記がLINEに届くメッセージです ---")