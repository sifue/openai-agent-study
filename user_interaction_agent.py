"""
ユーザー判断要求エージェント
"""
from agents import Agent


class UserInteractionAgent(Agent):
    def __init__(self):
        super().__init__(
            name="UserInteractionHandler",
            instructions="""
あなたはユーザーとの対話を担当する専門エージェントです。
記事の要約を提示し、ユーザーに面白さの判断を求めます。

以下の役割を果たしてください：
1. 要約を魅力的に提示する
2. ユーザーに1-5の評価を求める（5が最も面白い）
3. 評価の理由も聞く
4. 丁寧で親しみやすい日本語で対応する
"""
        )
    
    def present_article_and_get_rating(self, article_data):
        """
        記事を提示してユーザーの評価を取得
        
        Args:
            article_data: 記事データ（タイトル、要約、URL等）
        
        Returns:
            dict: ユーザーの評価結果
        """
        try:
            print("\n" + "="*50)
            print("📰 今日のWikipedia選り抜き記事")
            print("="*50)
            print(f"\n【タイトル】{article_data['title']}")
            
            if article_data.get('url'):
                print(f"【URL】{article_data['url']}")
            
            print(f"\n【要約】\n{article_data['summary']}")
            
            print("\n" + "-"*50)
            print("この記事はどれくらい面白いと思いますか？")
            print("評価: 1（つまらない）〜 5（とても面白い）")
            print("-"*50)
            
            # ユーザーからの評価を取得
            while True:
                try:
                    rating = input("\n評価を入力してください (1-5): ").strip()
                    rating = int(rating)
                    if 1 <= rating <= 5:
                        break
                    else:
                        print("1から5の数値を入力してください。")
                except ValueError:
                    print("数値を入力してください。")
            
            # 評価の理由を取得
            reason = input("評価の理由があれば教えてください（省略可）: ").strip()
            
            print(f"\n✅ 評価を受け付けました: {rating}/5")
            if reason:
                print(f"理由: {reason}")
            
            return {
                "article_title": article_data['title'],
                "article_url": article_data.get('url'),
                "article_summary": article_data['summary'],
                "user_rating": rating,
                "user_reason": reason if reason else None,
                "error": None
            }
            
        except KeyboardInterrupt:
            return {
                "article_title": article_data.get('title'),
                "article_url": article_data.get('url'),
                "article_summary": article_data.get('summary'),
                "user_rating": None,
                "user_reason": None,
                "error": "ユーザーによる中断"
            }
        except Exception as e:
            return {
                "article_title": article_data.get('title'),
                "article_url": article_data.get('url'),
                "article_summary": article_data.get('summary'),
                "user_rating": None,
                "user_reason": None,
                "error": f"ユーザー入力エラー: {str(e)}"
            }
    
    def show_rating_confirmation(self, rating_data):
        """評価確認を表示"""
        print("\n" + "="*30)
        print("📊 評価結果")
        print("="*30)
        print(f"記事: {rating_data['article_title']}")
        print(f"評価: {rating_data['user_rating']}/5")
        if rating_data['user_reason']:
            print(f"理由: {rating_data['user_reason']}")
        print("データベースに保存しました！")
        print("="*30)


def create_user_interaction_agent():
    """ユーザー対話エージェントのインスタンスを作成"""
    return UserInteractionAgent()


if __name__ == "__main__":
    # テスト実行
    agent = UserInteractionAgent()
    
    test_article = {
        "title": "人工知能",
        "url": "https://ja.wikipedia.org/wiki/人工知能",
        "summary": "人工知能（AI）は人間の知的能力をコンピュータで実現する技術。機械学習や深層学習が含まれ、近年ChatGPTなどの大規模言語モデルの登場により実用化が急速に進んでいる。"
    }
    
    result = agent.present_article_and_get_rating(test_article)
    if not result['error']:
        agent.show_rating_confirmation(result)
    else:
        print(f"エラー: {result['error']}")