"""
ランキング表示エージェント
"""
import datetime
from agents import Agent
from database_agent import DatabaseAgent


class RankingAgent(Agent):
    def __init__(self, db_path="wikipedia_ratings.db"):
        super().__init__(
            name="RankingDisplayer",
            instructions="""
あなたはランキング表示を担当する専門エージェントです。
データベースから記事の評価ランキングを取得し、
見やすい形式でユーザーに表示します。

役割：
1. ランキングデータの取得と整理
2. 美しく読みやすい表示形式の提供
3. 統計情報の提示
4. 日時付きログ出力
"""
        )
        self.db_agent = DatabaseAgent(db_path)
    
    def _log(self, message):
        """日時付きログを出力"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [RankingAgent] {message}")
    
    def display_ranking(self, limit=10):
        """
        ランキングを表示
        
        Args:
            limit: 表示件数
        
        Returns:
            dict: 表示結果
        """
        try:
            self._log(f"ランキング表示開始（上位{limit}件）")
            
            # ランキングデータを取得
            ranking_result = self.db_agent.get_ranking(limit)
            
            if not ranking_result['success']:
                self._log(f"ランキング取得失敗: {ranking_result['error']}")
                return ranking_result
            
            rankings = ranking_result['rankings']
            
            if not rankings:
                print("\n📊 Wikipedia記事ランキング")
                print("=" * 50)
                print("まだ評価された記事がありません。")
                print("記事を評価してランキングを作成しましょう！")
                print("=" * 50)
                
                self._log("ランキング表示完了（データなし）")
                return {
                    "success": True,
                    "displayed_count": 0,
                    "error": None
                }
            
            # ランキングを表示
            self._display_ranking_table(rankings)
            
            # 統計情報も表示
            self._display_statistics()
            
            self._log(f"ランキング表示完了（{len(rankings)}件表示）")
            
            return {
                "success": True,
                "displayed_count": len(rankings),
                "error": None
            }
            
        except Exception as e:
            error_msg = f"ランキング表示エラー: {str(e)}"
            self._log(error_msg)
            return {
                "success": False,
                "displayed_count": 0,
                "error": error_msg
            }
    
    def _display_ranking_table(self, rankings):
        """ランキングテーブルを表示"""
        print("\n📊 Wikipedia記事ランキング（面白さ順）")
        print("=" * 80)
        
        # ヘッダー
        print(f"{'順位':<4} {'記事タイトル':<30} {'平均評価':<8} {'評価数':<6} {'最終更新'}")
        print("-" * 80)
        
        # ランキングデータ
        for rank_data in rankings:
            title = rank_data['title']
            if len(title) > 28:
                title = title[:25] + "..."
            
            avg_rating = rank_data['average_rating']
            total_ratings = rank_data['total_ratings']
            
            # 星を使って評価を視覚化
            stars = "★" * int(avg_rating) + "☆" * (5 - int(avg_rating))
            
            # 最終更新日をフォーマット
            last_updated = rank_data['last_updated']
            if isinstance(last_updated, str):
                try:
                    dt = datetime.datetime.fromisoformat(last_updated.replace('Z', '+00:00'))
                    date_str = dt.strftime("%m/%d")
                except:
                    date_str = last_updated[:10] if len(last_updated) >= 10 else last_updated
            else:
                date_str = str(last_updated)[:10]
            
            print(f"{rank_data['rank']:<4} {title:<30} {avg_rating:<4.1f}{stars:<4} {total_ratings:<6} {date_str}")
        
        print("=" * 80)
    
    def _display_statistics(self):
        """統計情報を表示"""
        stats_result = self.db_agent.get_statistics()
        
        if stats_result['success']:
            stats = stats_result['statistics']
            print(f"\n📈 統計情報")
            print("-" * 30)
            print(f"総評価数: {stats['total_ratings']}件")
            print(f"評価済み記事数: {stats['unique_articles']}記事")
            print(f"全体平均評価: {stats['overall_average']}/5.0")
            print("-" * 30)
    
    def display_article_detail(self, article_title):
        """
        特定記事の詳細情報を表示
        
        Args:
            article_title: 記事タイトル
        """
        try:
            import sqlite3
            conn = sqlite3.connect(self.db_agent.db_path)
            cursor = conn.cursor()
            
            # 記事の全評価を取得
            cursor.execute('''
                SELECT rating, reason, created_at 
                FROM article_ratings 
                WHERE title = ? 
                ORDER BY created_at DESC
            ''', (article_title,))
            
            ratings = cursor.fetchall()
            conn.close()
            
            if not ratings:
                print(f"\n記事「{article_title}」の評価データが見つかりませんでした。")
                return
            
            print(f"\n📄 記事詳細: {article_title}")
            print("=" * 50)
            
            total_ratings = len(ratings)
            avg_rating = sum(rating[0] for rating in ratings) / total_ratings
            
            print(f"平均評価: {avg_rating:.1f}/5.0 (評価数: {total_ratings}件)")
            print("\n評価履歴:")
            print("-" * 50)
            
            for i, (rating, reason, created_at) in enumerate(ratings[:10], 1):  # 最新10件
                date_str = created_at[:19] if created_at else "不明"
                reason_text = reason if reason else "（理由なし）"
                if len(reason_text) > 40:
                    reason_text = reason_text[:37] + "..."
                
                print(f"{i:2}. {rating}/5 | {date_str} | {reason_text}")
            
            if len(ratings) > 10:
                print(f"... 他{len(ratings) - 10}件の評価")
            
            print("=" * 50)
            
            self._log(f"記事詳細表示完了: {article_title}")
            
        except Exception as e:
            error_msg = f"記事詳細表示エラー: {str(e)}"
            self._log(error_msg)
            print(f"エラー: {error_msg}")


def create_ranking_agent(db_path="wikipedia_ratings.db"):
    """ランキング表示エージェントのインスタンスを作成"""
    return RankingAgent(db_path)


if __name__ == "__main__":
    # テスト実行
    agent = RankingAgent("test_ratings.db")
    
    # テストデータ作成
    from database_agent import create_database_agent
    db_agent = create_database_agent("test_ratings.db")
    
    test_ratings = [
        {
            "article_title": "人工知能",
            "article_url": "https://ja.wikipedia.org/wiki/人工知能",
            "article_summary": "AIについての記事",
            "user_rating": 5,
            "user_reason": "非常に興味深い"
        },
        {
            "article_title": "量子コンピュータ",
            "article_url": "https://ja.wikipedia.org/wiki/量子コンピュータ",
            "article_summary": "量子コンピュータの記事",
            "user_rating": 4,
            "user_reason": "面白い技術"
        }
    ]
    
    for rating in test_ratings:
        db_agent.save_rating(rating)
    
    # ランキング表示テスト
    agent.display_ranking(10)
    
    # 記事詳細表示テスト
    agent.display_article_detail("人工知能")
    
    # テストファイル削除
    import os
    if os.path.exists("test_ratings.db"):
        os.remove("test_ratings.db")