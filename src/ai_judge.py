from google import genai
from google.genai import types
import requests
import time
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

def judge_by_text_only(prop):
    """写真なしの場合テキスト情報だけで判定する"""
    
    prop_info = f"""
物件名：{prop.get('name', '')}
住所：{prop.get('address', '')}
家賃：{prop.get('rent', '')}
築年数：{prop.get('age', '')}
間取り：{prop.get('madori', '')}
タグ：{prop.get('tags', [])}
"""
    
    prompt = f"""以下の賃貸物件情報を見て判定してください。写真はありません。

{prop_info}

物件名・住所・間取り・タグから推測して各項目を1〜10で採点してください。
戸建て・庭付き・駐車場・自然エリアはプラス評価してください。
大型犬OKのタグがある場合は大型犬:はいにしてください。

必ず以下の形式のみで返してください（他の文章は不要）：
水回り:7
部屋:7
自然度:7
大型犬:はい
駐車場:はい
コメント:戸建てで広い駐車場あり"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=[prompt]
            )
            return parse_judge_result(response.text)
        except KeyboardInterrupt:
            raise
        except Exception as e:
            print(f"テキスト判定エラー（試行{attempt+1}/3）: {e}")
            if attempt < 2:
                time.sleep(10)
    
    return {
        "water_score": 5,
        "room_score": 5,
        "nature_score": 5,
        "large_dog_ok": True,
        "parking_ok": True,
        "comment": "判定エラー",
        "recommend": 3
    }

def judge_property(prop):
    """物件写真をGemini APIで判定する"""
    
    image_urls = prop.get("image_urls", [])
    if not image_urls:
        return judge_by_text_only(prop)
    
    contents = []
    for url in image_urls[:3]:
        img_bytes = fetch_image_as_bytes(url)
        if img_bytes:
            contents.append(
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg")
            )
    
    prop_info = f"""
物件名：{prop.get('name', '')}
住所：{prop.get('address', '')}
家賃：{prop.get('rent', '')}
築年数：{prop.get('age', '')}
間取り：{prop.get('madori', '')}
"""

    prompt = f"""この賃貸物件の写真と以下の物件情報を見て判定してください。

{prop_info}

【判定項目】
1. 水回りスコア（キッチン・風呂・トイレの状態・清潔感）: 1〜10点
2. 部屋スコア（全体の清潔感・状態）: 1〜10点
3. 自然度スコア（自然・田舎・郊外感）: 1〜10点
4. 大型犬OK（写真や物件名から大型犬可能そうか）: はい/いいえ
5. 駐車場あり（写真から駐車スペースが見えるか）: はい/いいえ
6. 一言コメント（50文字以内）

【重視する条件】
- 風呂トイレ別であること（重要）
- 室内洗濯機置き場があること
- 駐車場があること
- 大型犬OKであること
- 一軒家・戸建てもOK
- 和室もOK
- 家賃が安すぎない（3万円以下は避ける）

必ず以下の形式で返してください：
水回り:8
部屋:7
自然度:9
大型犬:はい
駐車場:はい
コメント:風呂トイレ別で広い駐車場あり"""

    contents.append(prompt)
    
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
        "large_dog_ok": False,
        "parking_ok": False,
        "comment": "判定エラー",
        "recommend": 1
    }

def parse_judge_result(text):
    """Gemini APIの返答をパースする"""
    result = {
        "water_score": 5,
        "room_score": 5,
        "nature_score": 5,
        "large_dog_ok": False,
        "parking_ok": False,
        "comment": "",
        "recommend": 1
    }
    
    for line in text.strip().split("\n"):
        if line.startswith("水回り:"):
            try:
                result["water_score"] = int(line.split(":")[1].strip())
            except:
                pass
        elif line.startswith("部屋:"):
            try:
                result["room_score"] = int(line.split(":")[1].strip())
            except:
                pass
        elif line.startswith("自然度:"):
            try:
                result["nature_score"] = int(line.split(":")[1].strip())
            except:
                pass
        elif line.startswith("大型犬:"):
            result["large_dog_ok"] = "はい" in line
        elif line.startswith("駐車場:"):
            result["parking_ok"] = "はい" in line
        elif line.startswith("コメント:"):
            result["comment"] = line.split(":")[1].strip()
    
    total = (result["water_score"] * 3 +
             result["room_score"] * 2 +
             result["nature_score"] * 1) / 6
    result["recommend"] = round(total / 2)
    
    return result


if __name__ == "__main__":
    test_prop = {
        "name": "テスト物件",
        "image_urls": []
    }
    result = judge_property(test_prop)
    print(result)