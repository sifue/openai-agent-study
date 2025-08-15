"""
Wikipedia記事評価システム - メインアプリケーション
"""
import datetime
import sys
import time
import os
from wikipedia_agent import create_wikipedia_agent
from summary_agent import create_summary_agent
from user_interaction_agent import create_user_interaction_agent
from database_agent import create_database_agent
from ranking_agent import create_ranking_agent


class WikipediaRatingSystem:
    def __init__(self):
        # .envファイルから環境変数を読み込み
        self._load_env_file()
        
        self.wikipedia_agent = create_wikipedia_agent()
        self.summary_agent = create_summary_agent()
        self.user_agent = create_user_interaction_agent()
        self.db_agent = create_database_agent()
        self.ranking_agent = create_ranking_agent()
        
        self._log("Wikipedia記事評価システム初期化完了")
    
    def _load_env_file(self):
        """.envファイルから環境変数を読み込み"""
        env_file = ".env"
        if os.path.exists(env_file):
            try:
                with open(env_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            key, value = line.split('=', 1)
                            os.environ[key] = value
                print(f"✅ .envファイルから環境変数を読み込みました")
            except Exception as e:
                print(f"⚠️  .envファイルの読み込みでエラー: {str(e)}")
        
        # OpenAI API キーの確認
        if not os.environ.get("OPENAI_API_KEY"):
            print("⚠️  警告: OPENAI_API_KEY が設定されていません")
            print("以下のいずれかの方法で設定してください:")
            print("1. export OPENAI_API_KEY='your-api-key'")
            print("2. .envファイルに OPENAI_API_KEY=your-api-key を記述")
    
    def _log(self, message):
        """日時付きログを出力"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [WikipediaRatingSystem] {message}")
    
    def run_evaluation_cycle(self):
        """記事評価サイクルを実行"""
        try:
            self._log("記事評価サイクル開始")
            
            # 1. Wikipedia選り抜き記事を取得
            self._log("Wikipedia記事取得中...")
            article_result = self.wikipedia_agent.get_featured_article()
            
            if article_result.get('error'):
                self._log(f"記事取得エラー: {article_result['error']}")
                print(f"❌ エラー: {article_result['error']}")
                return False
            
            self._log(f"記事取得成功: {article_result['title']}")
            
            # 2. 記事を要約
            self._log("記事要約中...")
            summary_result = self.summary_agent.summarize_article(
                article_result['title'],
                article_result['content'],
                article_result['url']
            )
            
            if summary_result.get('error'):
                self._log(f"要約エラー: {summary_result['error']}")
                print(f"❌ 要約エラー: {summary_result['error']}")
                return False
            
            self._log("記事要約完了")
            
            # 3. ユーザーに判断を求める
            self._log("ユーザー評価取得中...")
            rating_result = self.user_agent.present_article_and_get_rating(summary_result)
            
            if rating_result.get('error'):
                self._log(f"ユーザー評価エラー: {rating_result['error']}")
                print(f"❌ 評価取得エラー: {rating_result['error']}")
                return False
            
            if rating_result['user_rating'] is None:
                self._log("ユーザー評価がキャンセルされました")
                return False
            
            self._log(f"ユーザー評価取得: {rating_result['user_rating']}/5")
            
            # 4. データベースに保存
            self._log("評価データ保存中...")
            save_result = self.db_agent.save_rating(rating_result)
            
            if not save_result.get('success'):
                self._log(f"データベース保存エラー: {save_result['error']}")
                print(f"❌ 保存エラー: {save_result['error']}")
                return False
            
            # 5. 評価確認を表示
            self.user_agent.show_rating_confirmation(rating_result)
            
            self._log("記事評価サイクル完了")
            return True
            
        except KeyboardInterrupt:
            self._log("ユーザーによる中断")
            print("\n⚠️ 処理が中断されました")
            return False
        except Exception as e:
            error_msg = f"予期しないエラー: {str(e)}"
            self._log(error_msg)
            print(f"❌ {error_msg}")
            return False
    
    def show_ranking(self, limit=10):
        """ランキングを表示"""
        try:
            self._log(f"ランキング表示開始（上位{limit}件）")
            result = self.ranking_agent.display_ranking(limit)
            
            if not result.get('success'):
                print(f"❌ ランキング表示エラー: {result['error']}")
                return False
            
            return True
            
        except Exception as e:
            error_msg = f"ランキング表示エラー: {str(e)}"
            self._log(error_msg)
            print(f"❌ {error_msg}")
            return False
    
    def show_help(self):
        """ヘルプを表示"""
        help_text = """
🏷️  Wikipedia記事評価システム - ヘルプ

📋 利用可能なコマンド:
  1. evaluate  : 今日のWikipedia選り抜き記事を評価
  2. ranking   : 記事のランキングを表示
  3. help      : このヘルプを表示
  4. exit      : システムを終了

💡 使い方:
  - 'evaluate' で記事を取得し、要約を読んで評価してください
  - 評価は1（つまらない）から5（とても面白い）まで
  - 'ranking' で過去の評価に基づくランキングが見られます

⌨️  コマンド入力待ちで Ctrl+C を押すといつでも終了できます。
"""
        print(help_text)
    
    def run_interactive_mode(self):
        """対話モードで実行"""
        self._log("対話モード開始")
        
        print("\n🌟 Wikipedia記事評価システムへようこそ！")
        print("=" * 50)
        print("今日のWikipedia選り抜き記事を評価して、ランキングを作成しましょう。")
        self.show_help()
        
        while True:
            try:
                print("\n" + "-" * 30)
                command = input("コマンドを入力してください (help/evaluate/ranking/exit): ").strip().lower()
                
                if command in ['exit', 'quit', 'q']:
                    print("\n👋 システムを終了します。ありがとうございました！")
                    self._log("システム終了")
                    break
                
                elif command in ['evaluate', 'eval', 'e']:
                    print("\n🚀 記事評価を開始します...")
                    self.run_evaluation_cycle()
                
                elif command in ['ranking', 'rank', 'r']:
                    print("\n📊 ランキング表示...")
                    self.show_ranking()
                
                elif command in ['help', 'h', '?']:
                    self.show_help()
                
                else:
                    print(f"⚠️  不明なコマンド: '{command}'")
                    print("利用可能なコマンド: evaluate, ranking, help, exit")
            
            except KeyboardInterrupt:
                print("\n\n👋 システムを終了します。")
                self._log("Ctrl+C による終了")
                break
            except EOFError:
                print("\n\n👋 システムを終了します。")
                self._log("EOF による終了")
                break
            except Exception as e:
                error_msg = f"システムエラー: {str(e)}"
                self._log(error_msg)
                print(f"❌ {error_msg}")
                print("システムを継続します...")


def main():
    """メイン関数"""
    system = WikipediaRatingSystem()
    
    # コマンドライン引数の処理
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command in ['evaluate', 'eval']:
            print("🚀 記事評価を開始します...")
            success = system.run_evaluation_cycle()
            sys.exit(0 if success else 1)
        
        elif command in ['ranking', 'rank']:
            print("📊 ランキング表示...")
            success = system.show_ranking()
            sys.exit(0 if success else 1)
        
        elif command in ['help', '-h', '--help']:
            system.show_help()
            sys.exit(0)
        
        else:
            print(f"❌ 不明なコマンド: {command}")
            print("利用可能なコマンド: evaluate, ranking, help")
            sys.exit(1)
    
    else:
        # 対話モード
        system.run_interactive_mode()


if __name__ == "__main__":
    main()