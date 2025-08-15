"""
評価採点・データベース保存エージェント
"""
import sqlite3
import datetime
from agents import Agent
import os


class DatabaseAgent(Agent):
    def __init__(self, db_path="wikipedia_ratings.db"):
        super().__init__(
            name="DatabaseManager",
            instructions="""
あなたはデータベース管理を担当する専門エージェントです。
ユーザーの評価データを適切に保存し、ランキング情報を管理します。

役割：
1. 評価データをデータベースに保存
2. ランキング情報の計算と更新
3. データの整合性確保
4. ログ出力（日時付き）
"""
        )
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """データベースを初期化"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 記事評価テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS article_ratings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT,
                    summary TEXT,
                    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                    reason TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # ランキングテーブル（集計データ）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS article_ranking (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT UNIQUE NOT NULL,
                    url TEXT,
                    total_ratings INTEGER DEFAULT 0,
                    average_rating REAL DEFAULT 0.0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            
            self._log("データベース初期化完了")
            
        except Exception as e:
            self._log(f"データベース初期化エラー: {str(e)}")
            raise
    
    def _log(self, message):
        """日時付きログを出力"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [DatabaseAgent] {message}")
    
    def save_rating(self, rating_data):
        """
        評価データを保存
        
        Args:
            rating_data: 評価データ辞書
        
        Returns:
            dict: 保存結果
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 評価データを保存
            cursor.execute('''
                INSERT INTO article_ratings 
                (title, url, summary, rating, reason, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                rating_data['article_title'],
                rating_data['article_url'],
                rating_data['article_summary'],
                rating_data['user_rating'],
                rating_data['user_reason'],
                datetime.datetime.now()
            ))
            
            # ランキングデータを更新
            self._update_ranking(cursor, rating_data['article_title'], rating_data['article_url'])
            
            conn.commit()
            conn.close()
            
            self._log(f"評価保存完了: {rating_data['article_title']} (評価: {rating_data['user_rating']}/5)")
            
            return {
                "success": True,
                "message": "評価データが正常に保存されました",
                "error": None
            }
            
        except Exception as e:
            self._log(f"評価保存エラー: {str(e)}")
            return {
                "success": False,
                "message": None,
                "error": f"データベース保存エラー: {str(e)}"
            }
    
    def _update_ranking(self, cursor, title, url):
        """ランキングデータを更新"""
        # 平均評価と評価数を計算
        cursor.execute('''
            SELECT COUNT(*), AVG(rating) 
            FROM article_ratings 
            WHERE title = ?
        ''', (title,))
        
        count, avg_rating = cursor.fetchone()
        
        # ランキングテーブルを更新（UPSERT）
        cursor.execute('''
            INSERT OR REPLACE INTO article_ranking 
            (title, url, total_ratings, average_rating, last_updated)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, url, count, round(avg_rating, 2), datetime.datetime.now()))
    
    def get_ranking(self, limit=10):
        """
        ランキングを取得
        
        Args:
            limit: 取得件数
        
        Returns:
            dict: ランキングデータ
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT title, url, total_ratings, average_rating, last_updated
                FROM article_ranking
                ORDER BY average_rating DESC, total_ratings DESC
                LIMIT ?
            ''', (limit,))
            
            rankings = cursor.fetchall()
            conn.close()
            
            ranking_list = []
            for i, (title, url, total_ratings, avg_rating, last_updated) in enumerate(rankings, 1):
                ranking_list.append({
                    "rank": i,
                    "title": title,
                    "url": url,
                    "total_ratings": total_ratings,
                    "average_rating": avg_rating,
                    "last_updated": last_updated
                })
            
            self._log(f"ランキング取得完了: {len(ranking_list)}件")
            
            return {
                "success": True,
                "rankings": ranking_list,
                "error": None
            }
            
        except Exception as e:
            self._log(f"ランキング取得エラー: {str(e)}")
            return {
                "success": False,
                "rankings": [],
                "error": f"ランキング取得エラー: {str(e)}"
            }
    
    def get_statistics(self):
        """統計情報を取得"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 総評価数
            cursor.execute('SELECT COUNT(*) FROM article_ratings')
            total_ratings = cursor.fetchone()[0]
            
            # 評価済み記事数
            cursor.execute('SELECT COUNT(DISTINCT title) FROM article_ratings')
            unique_articles = cursor.fetchone()[0]
            
            # 平均評価
            cursor.execute('SELECT AVG(rating) FROM article_ratings')
            overall_average = cursor.fetchone()[0]
            
            conn.close()
            
            stats = {
                "total_ratings": total_ratings,
                "unique_articles": unique_articles,
                "overall_average": round(overall_average, 2) if overall_average else 0,
                "database_file": self.db_path
            }
            
            self._log(f"統計情報取得: {stats}")
            
            return {
                "success": True,
                "statistics": stats,
                "error": None
            }
            
        except Exception as e:
            self._log(f"統計情報取得エラー: {str(e)}")
            return {
                "success": False,
                "statistics": None,
                "error": f"統計情報取得エラー: {str(e)}"
            }


def create_database_agent(db_path="wikipedia_ratings.db"):
    """データベースエージェントのインスタンスを作成"""
    return DatabaseAgent(db_path)


if __name__ == "__main__":
    # テスト実行
    agent = DatabaseAgent("test_ratings.db")
    
    # テストデータ
    test_rating = {
        "article_title": "人工知能",
        "article_url": "https://ja.wikipedia.org/wiki/人工知能",
        "article_summary": "AIについての記事",
        "user_rating": 4,
        "user_reason": "とても興味深い内容でした"
    }
    
    # 保存テスト
    result = agent.save_rating(test_rating)
    print(f"保存結果: {result}")
    
    # ランキング取得テスト
    ranking = agent.get_ranking(5)
    print(f"ランキング: {ranking}")
    
    # 統計情報取得テスト
    stats = agent.get_statistics()
    print(f"統計情報: {stats}")
    
    # テストファイル削除
    if os.path.exists("test_ratings.db"):
        os.remove("test_ratings.db")