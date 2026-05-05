from google import genai
from google.genai import types
import requests
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

def fetch_image_as_bytes(image_url):
    """画像URLをバイトデータとして取得する"""
    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        return response.content
    except Exception as e:
        print(f"画像取得エラー: {e}")
        return None

def judge_property(prop):
    """物件写真をGemini APIで判定する"""
    
    image_urls = prop.get("image_urls", [])
    if not image_urls:
        return {
            "water_score": 5,
            "room_score": 5,
            "nature_score": 5,
            "comment": "写真なし",
            "recommend": 1
        }
    
    # 最大3枚まで送信
    contents = []
    for url in image_urls[:3]:
        img_bytes = fetch_image_as_bytes(url)
        if img_bytes:
            contents.append(
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg")
            )
    
    prompt = """この賃貸物件の写真を見て以下を判定してください。

1. 水回りスコア（キッチン・風呂・トイレの状態）: 1〜10点
2. 部屋スコア（全体の清潔感・状態）: 1〜10点
3. 自然度スコア（自然・田舎・郊外感）: 1〜10点
4. 一言コメント（50文字以内）

必ず以下の形式で返してください：
水回り:8
部屋:7
自然度:9
コメント:水回りは綺麗で自然豊か"""

    contents.append(prompt)
    
    import time
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=contents
            )
            return parse_judge_result(response.text)
        except Exception as e:
            print(f"AI判定エラー（試行{attempt+1}/3）: {e}")
            if attempt < 2:
                time.sleep(10)
        return {
            "water_score": 5,
            "room_score": 5,
            "nature_score": 5,
            "comment": "判定エラー",
            "recommend": 1
        }

def parse_judge_result(text):
    """Gemini APIの返答をパースする"""
    result = {
        "water_score": 5,
        "room_score": 5,
        "nature_score": 5,
        "comment": "",
        "recommend": 1
    }
    
    for line in text.strip().split("\n"):
        if line.startswith("水回り:"):
            result["water_score"] = int(line.split(":")[1].strip())
        elif line.startswith("部屋:"):
            result["room_score"] = int(line.split(":")[1].strip())
        elif line.startswith("自然度:"):
            result["nature_score"] = int(line.split(":")[1].strip())
        elif line.startswith("コメント:"):
            result["comment"] = line.split(":")[1].strip()
    
    # おすすめ度を計算（水回りを最優先）
    total = (result["water_score"] * 3 +
             result["room_score"] * 2 +
             result["nature_score"] * 1) / 6
    result["recommend"] = round(total / 2)
    
    return result


if __name__ == "__main__":
    # テスト用（画像なしで動作確認）
    test_prop = {
        "name": "テスト物件",
        "image_urls": []
    }
    result = judge_property(test_prop)
    print(result)