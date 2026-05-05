# 🏠 関西賃貸物件自動仕分け・通知システム

## 概要
関西エリア（滋賀・大阪・京都・兵庫・石川・富山）の賃貸物件を自動収集し、AIが写真と物件情報を判定して条件に合う新着物件をSlackに通知するシステムです。

**大型犬と暮らせる戸建て物件**を効率よく探すために開発した個人利用システムです。

---

## 🎯 主な機能

- **自動物件収集**: SUUMO・ペットホームウェブから定期的に物件情報を取得
- **AI写真判定**: Google Gemini APIで物件写真を解析し、水回り・自然度・大型犬OKかどうかをスコアリング
- **条件フィルタリング**: 家賃・間取り・戸建て限定・大型犬OKなどの条件で自動絞り込み
- **Slack通知**: 条件に合う新着物件のみをSlackに自動通知
- **重複防止**: AWS DynamoDBで通知済み物件を管理し、同じ物件の再通知を防止

---

## 🛠 技術スタック

| 技術 | 用途 |
|------|------|
| Python 3.12 | メイン言語 |
| BeautifulSoup4 | HTMLスクレイピング |
| Google Gemini API | AI写真・テキスト判定 |
| AWS Lambda | サーバーレス定期実行 |
| AWS DynamoDB | 通知済み物件管理 |
| AWS EventBridge | 毎日自動実行スケジューラ |
| Slack Incoming Webhook | Slack通知 |

---

## 🏗 システム構成

EventBridge（毎朝9時）
　↓
Lambda（Python）
　↓
物件情報取得（SUUMO / ペットホームウェブ）
　↓
条件フィルタリング（家賃・間取り・戸建て）
　↓
Gemini APIでAI判定（水回り・自然度・大型犬OK）
　↓
DynamoDBで重複チェック
　↓
新着のみSlackに通知
　↓
DynamoDBに通知済みとして保存

---

## 📋 絞り込み条件

- **エリア**: 滋賀・大阪・京都・兵庫・石川・富山
- **家賃**: 4万円〜8万円
- **物件タイプ**: 戸建て・貸家・テラスハウス・平屋限定
- **間取り**: 1K・1R・1DK除外
- **大型犬OK**: AI判定
- **駐車場あり**: AI判定
- **おすすめ度**: ★4以上のみ通知

---

## 🤖 AI判定の仕組み

Google Gemini APIに物件写真（最大3枚）または物件情報テキストを送信し、以下を自動判定します。

| 判定項目 | 内容 |
|----------|------|
| 水回りスコア | キッチン・風呂・トイレの清潔感（1〜10点）|
| 部屋スコア | 全体の状態・清潔感（1〜10点）|
| 自然度スコア | 自然・田舎・郊外感（1〜10点）|
| 大型犬OK | 大型犬が飼育可能か（✓/⚠️要確認）|
| 駐車場あり | 駐車スペースがあるか（✓/✗）|
| おすすめ度 | 総合評価（★1〜★5）|

---

## 📱 通知サンプル

【新着物件 3件】
─── 1件目 ───
醒ケ井駅徒歩2分賃貸戸建
家賃：5.5万円
住所：滋賀県米原市醒井
大型犬：✓ 駐車場：✓
おすすめ：★★★★☆
コメント：自然豊かな環境の広々とした戸建て
https://www.pethomeweb.com/...

---

## ⚙️ セットアップ

### 必要なもの
- Python 3.12
- AWSアカウント
- Google AI Studio APIキー
- Slack Incoming Webhook URL

### 環境変数（.env）

GEMINI_API_KEY=your_key
SLACK_WEBHOOK_URL=your_webhook_url
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_DEFAULT_REGION=ap-northeast-1
MAX_RENT=80000
TARGET_AREAS=滋賀,大阪,京都,兵庫,石川,富山

### インストール
```bash
pip install -r requirements.txt
```

### ローカル実行
```bash
python src/main.py
```

---

## 📁 ディレクトリ構成

property-notifier/
├── src/
│   ├── main.py          # メイン処理・Lambdaエントリーポイント
│   ├── scraper.py       # SUUMOスクレイピング
│   ├── scraper_pethome.py # ペットホームウェブスクレイピング
│   ├── filter.py        # 条件フィルタリング
│   ├── ai_judge.py      # Gemini API AI判定
│   ├── notifier.py      # Slack通知
│   └── db.py            # DynamoDB操作
├── config/
│   └── settings.py      # 設定値管理
├── tests/
│   └── test_scraper.py  # テストコード
├── .env.example         # 環境変数サンプル
├── requirements.txt     # 依存ライブラリ
└── README.md

---

## 🔒 倫理・法的配慮

- robots.txtを確認・遵守
- アクセス間隔は最低3秒以上
- 取得するのは公開情報のみ
- 非商用・個人利用

---

## 👤 作者

個人ポートフォリオとして開発。社内SE・DX推進ポジションへの転職を目指し作成。