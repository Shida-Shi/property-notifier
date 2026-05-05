import requests
from dotenv import load_dotenv
import os

load_dotenv()

token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
r = requests.post(
    'https://api.line.me/v2/bot/message/push',
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {token}'
    },
    json={
        'to': os.getenv('LINE_USER_ID'),
        'messages': [{'type': 'text', 'text': 'テスト'}]
    }
)
print(r.status_code)
print(r.json())