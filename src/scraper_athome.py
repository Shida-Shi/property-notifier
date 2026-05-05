import requests
import time
from bs4 import BeautifulSoup
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import REQUEST_INTERVAL_SEC, USER_AGENT

def get_properties_athome():
    """アットホームから物件情報を取得する"""
    
    # 関西エリア・ペット可・家賃8万以下
    url = "https://www.athome.co.jp/chintai/shiga/list/?PRC_H=8&pet=1"
    
    headers = {
        "User-Agent": USER_AGENT
    }
    
    properties = []
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "lxml")
        
        # アットホームの物件カードを取得
        items = soup.select(".property-list-item")
        
        if not items:
            items = soup.select("[class*='property']")
        
        print(f"アットホーム取得数: {len(items)}件")
        
        for item in items:
            try:
                name = item.select_one("[class*='name'], [class*='title']")
                address = item.select_one("[class*='address'], [class*='location']")
                rent = item.select_one("[class*='price'], [class*='rent']")
                url_tag = item.select_one("a")
                
                image_urls = []
                img_tags = item.select("img")
                for img in img_tags:
                    src = img.get("src") or img.get("data-src", "")
                    if src and "http" in src:
                        image_urls.append(src)
                
                if rent and url_tag:
                    href = url_tag.get("href", "")
                    if not href.startswith("http"):
                        href = "https://www.athome.co.jp" + href
                    
                    properties.append({
                        "name": name.text.strip() if name else "物件名不明",
                        "address": address.text.strip() if address else "",
                        "age": "",
                        "rent": rent.text.strip(),
                        "madori": "",
                        "menseki": "",
                        "url": href,
                        "image_urls": image_urls,
                        "tags": [],
                        "source": "athome"
                    })
            except Exception as e:
                print(f"アットホーム物件パースエラー: {e}")
                continue
        
        time.sleep(REQUEST_INTERVAL_SEC)
        
    except Exception as e:
        print(f"アットホームスクレイピングエラー: {e}")
    
    return properties


if __name__ == "__main__":
    props = get_properties_athome()
    print(f"取得件数: {len(props)}件")
    for p in props[:3]:
        print(f"物件名: {p['name']}")
        print(f"家賃: {p['rent']}")
        print(f"URL: {p['url']}")
        print("---")