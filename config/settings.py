import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

# AWS
AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "ap-northeast-1")
DYNAMODB_TABLE_NAME = "property-notifier-sent"

# 検索条件
MAX_RENT = int(os.getenv("MAX_RENT", 80000))
TARGET_AREAS = os.getenv("TARGET_AREAS", "滋賀,大阪,京都,兵庫,石川,富山").split(",")

# スクレイピング設定
REQUEST_INTERVAL_SEC = 3
USER_AGENT = "PropertyNotifierBot/1.0 (portfolio project; non-commercial)"