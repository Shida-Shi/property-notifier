import requests
import time
from bs4 import BeautifulSoup
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import REQUEST_INTERVAL_SEC, USER_AGENT

def get_properties():
    """SUUMOから物件情報を取得する"""
    
    url = "https://suumo.jp/jj/chintai/ichiran/FR301FC001/?ar=060&bs=040&ta=25&ta=26&ta=27&ta=28&ta=17&ta=16&cb=0.0&ct=8.0&et=9999999&cn=9999999&mb=0&mt=9999999&shkr1=03&shkr2=03&shkr3=03&shkr4=03&pc=10&fw2="
    
    headers = {
        "User-Agent": USER_AGENT
    }
    
    properties = []
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "lxml")
        items = soup.select(".cassetteitem")
        
        for item in items:
            try:
                name = item.select_one(".cassetteitem_content-title")
                address = item.select_one(".cassetteitem_detail-col1")
                age = item.select_one(".cassetteitem_detail-col3")
                
                # 画像URLを取得
                image_urls = []
                img_tag = item.select_one("[data-imgs]")
                if img_tag:
                    imgs_str = img_tag.get("data-imgs", "")
                    image_urls = [url for url in imgs_str.split(",") if url.strip()]
                
                # タグ情報を取得（ペット可・駐車場など）
                tags = item.select(".cassetteitem-taglist li")
                tag_texts = [tag.text.strip() for tag in tags]
                
                rooms = item.select("tr.js-cassette_link")
                for room in rooms:
                    rent = room.select_one(".cassetteitem_other-emphasis")
                    url_tag = room.select_one("a.js-cassette_link_href")
                    madori = room.select_one(".cassetteitem_madori")
                    menseki = room.select_one(".cassetteitem_menseki")
                    
                    if name and rent and url_tag:
                        properties.append({
                            "name": name.text.strip(),
                            "address": address.text.strip() if address else "",
                            "age": age.text.strip() if age else "",
                            "rent": rent.text.strip(),
                            "madori": madori.text.strip() if madori else "",
                            "menseki": menseki.text.strip() if menseki else "",
                            "url": "https://suumo.jp" + url_tag.get("href", ""),
                            "image_urls": image_urls,
                            "tags": tag_texts
                        })
            except Exception as e:
                print(f"物件パースエラー: {e}")
                continue
        
        time.sleep(REQUEST_INTERVAL_SEC)
        
    except Exception as e:
        print(f"スクレイピングエラー: {e}")
    
    return properties


if __name__ == "__main__":
    props = get_properties()
    print(f"取得件数: {len(props)}件")
    for p in props[:3]:
        print(f"物件名: {p['name']}")
        print(f"家賃: {p['rent']}")
        print(f"画像URL数: {len(p['image_urls'])}枚")
        print(f"タグ: {p['tags']}")
        print("---")