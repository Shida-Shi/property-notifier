import requests
import time
from bs4 import BeautifulSoup
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import REQUEST_INTERVAL_SEC

PETHOME_URLS = [
    "https://www.pethomeweb.com/large-dog/chintai/shiga/list/?PE=4&CH=1-38&ME=1-18&EW=0&CN=1",
    "https://www.pethomeweb.com/large-dog/chintai/osaka/list/?PE=4&CH=1-38&ME=1-18&EW=0&CN=1",
    "https://www.pethomeweb.com/large-dog/chintai/kyoto/list/?PE=4&CH=1-38&ME=1-18&EW=0&CN=1",
    "https://www.pethomeweb.com/large-dog/chintai/hyogo/list/?PE=4&CH=1-38&ME=1-18&EW=0&CN=1",
    "https://www.pethomeweb.com/large-dog/chintai/ishikawa/list/?PE=4&CH=1-38&ME=1-18&EW=0&CN=1",
    "https://www.pethomeweb.com/large-dog/chintai/toyama/list/?PE=4&CH=1-38&ME=1-18&EW=0&CN=1",
]

def get_properties_pethome():
    """ペットホームウェブから物件情報を取得する"""
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ja,en-US;q=0.7,en;q=0.3",
    }
    
    all_properties = []
    
    for url in PETHOME_URLS:
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")
            items = soup.select(".result-item__content")
            print(f"ペットホーム取得: {url.split('/')[5]}県 {len(items)}件")
            for item in items:
                try:
                    name = item.select_one("[class*='name'], [class*='title'], h2, h3")
                    address = item.select_one("[class*='address'], [class*='location']")
                    rent = item.select_one("[class*='price'], [class*='rent'], [class*='chinryo']")
                    url_tag = item.select_one("a")
                    image_urls = []
                    for img in item.select("img"):
                        src = img.get("src") or img.get("data-src", "")
                        if src and "http" in src:
                            image_urls.append(src)
                    if url_tag:
                        href = url_tag.get("href", "")
                        if not href.startswith("http"):
                            href = "https://www.pethomeweb.com" + href
                        all_properties.append({
                            "name": name.text.strip() if name else "物件名不明",
                            "address": address.text.strip() if address else "",
                            "age": "",
                            "rent": rent.text.strip() if rent else "不明",
                            "madori": "",
                            "menseki": "",
                            "url": href,
                            "image_urls": image_urls,
                            "tags": ["大型犬OK"],
                            "source": "pethomeweb"
                        })
                except Exception as e:
                    print(f"ペットホーム物件パースエラー: {e}")
                    continue
            time.sleep(REQUEST_INTERVAL_SEC)
        except Exception as e:
            print(f"ペットホームスクレイピングエラー ({url}): {e}")
    
    # URL重複除去
    seen_urls = set()
    unique_properties = []
    for prop in all_properties:
        if prop["url"] not in seen_urls:
            seen_urls.add(prop["url"])
            unique_properties.append(prop)
    
    return unique_properties


if __name__ == "__main__":
    props = get_properties_pethome()
    print(f"合計取得件数: {len(props)}件")
    for p in props[:3]:
        print(f"物件名: {p['name']}")
        print(f"家賃: {p['rent']}")
        print(f"URL: {p['url']}")
        print("---")