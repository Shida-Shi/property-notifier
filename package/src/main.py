import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scraper import get_properties
from src.filter import filter_properties, filter_by_score
from src.ai_judge import judge_property
from src.notifier import send_line_message, format_property_message
from src.db import is_already_sent, mark_as_sent

def lambda_handler(event, context):
    """Lambdaのエントリーポイント"""
    main()
    return {"statusCode": 200, "body": "完了"}

def main():
    """メイン処理"""
    
    print("=== 物件通知システム 開始 ===")
    
    # 1. 物件取得
    print("1. 物件情報を取得中...")
    properties = get_properties()
    print(f"取得件数: {len(properties)}件")
    
    # 2. 条件フィルタリング
    print("2. 条件でフィルタリング中...")
    filtered = filter_properties(properties)
    print(f"フィルタ後: {len(filtered)}件")
    
    # 3. AI判定
    print("3. AI判定中...")
    scored_props = []
    for prop in filtered:
        # 重複チェック
        if is_already_sent(prop):
            print(f"スキップ（通知済み）: {prop['name']}")
            continue
        
        # AI判定
        judge_result = judge_property(prop)
        
        # 503エラーの場合はスキップ
        if judge_result["comment"] == "判定エラー":
            print(f"スキップ（判定エラー）: {prop['name']}")
            continue
        
        scored_props.append({
            "prop": prop,
            "judge": judge_result
        })
    
    # 4. スコアで絞り込み
    print("4. スコアで絞り込み中...")
    good_props = filter_by_score(scored_props)
    print(f"スコア絞り込み後: {len(good_props)}件")
    
    # 5. LINE通知
    print("5. LINE通知中...")
    sent_count = 0
    for item in good_props:
        prop = item["prop"]
        judge_result = item["judge"]
        
        message = format_property_message(prop, judge_result)
        success = send_line_message(message)
        
        if success:
            mark_as_sent(prop)
            sent_count += 1
    
    print(f"=== 完了 通知件数: {sent_count}件 ===")

if __name__ == "__main__":
    main()