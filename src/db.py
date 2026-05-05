import boto3
import hashlib
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import AWS_REGION, DYNAMODB_TABLE_NAME

def get_dynamodb_table():
    """DynamoDBテーブルを取得する"""
    dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
    return dynamodb.Table(DYNAMODB_TABLE_NAME)

def make_property_id(prop):
    """物件の一意なIDを生成する"""
    unique_str = prop["url"]
    return hashlib.md5(unique_str.encode()).hexdigest()

def is_already_sent(prop):
    """すでに通知済みかチェックする"""
    try:
        table = get_dynamodb_table()
        property_id = make_property_id(prop)
        response = table.get_item(Key={"property_id": property_id})
        return "Item" in response
    except Exception as e:
        print(f"DB確認エラー: {e}")
        return False

def mark_as_sent(prop):
    """通知済みとして記録する"""
    try:
        table = get_dynamodb_table()
        property_id = make_property_id(prop)
        table.put_item(Item={
            "property_id": property_id,
            "name": prop["name"],
            "url": prop["url"],
            "rent": prop["rent"]
        })
        print(f"DB記録完了: {prop['name']}")
        return True
    except Exception as e:
        print(f"DB記録エラー: {e}")
        return False


if __name__ == "__main__":
    test_prop = {
        "name": "甲津畑邸",
        "url": "https://suumo.jp/chintai/jnc_000099613474/",
        "rent": "4.9万円"
    }
    property_id = make_property_id(test_prop)
    print(f"物件ID生成テスト: {property_id}")
    print("IDの生成は正常です！")