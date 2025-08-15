"""
記事要約エージェント
"""
from agents import Agent


class SummaryAgent(Agent):
    def __init__(self):
        super().__init__(
            name="ArticleSummarizer",
            instructions="""
あなたは記事を要約する専門エージェントです。
与えられたWikipedia記事のタイトルと内容から、以下の要約を作成してください：

1. 記事の主要なポイントを3-5文で簡潔にまとめる
2. なぜこの記事が興味深いのかを説明する
3. 日本語で分かりやすく説明する
4. 要約は200文字以内に収める

要約は読みやすく、魅力的である必要があります。
"""
        )
    
    def summarize_article(self, title, content, url=None):
        """
        記事を要約する
        
        Args:
            title: 記事のタイトル
            content: 記事の内容
            url: 記事のURL（オプション）
        
        Returns:
            dict: 要約結果
        """
        try:
            # エージェントに要約を依頼
            prompt = f"""
以下のWikipedia記事を要約してください：

タイトル: {title}
内容: {content}

以下の形式で要約を作成してください：
- 主要ポイント: （記事の核心を3-5文で）
- 興味深い理由: （なぜ面白いのか）
- 要約全体は200文字以内

要約は読者が興味を持つような魅力的な内容にしてください。
"""
            
            # OpenAI Agent SDKを使用して要約を生成
            from agents import Runner
            result = Runner.run_sync(self, prompt)
            
            return {
                "title": title,
                "url": url,
                "original_content": content[:300] + "..." if len(content) > 300 else content,
                "summary": result.final_output,
                "error": None
            }
            
        except Exception as e:
            return {
                "title": title,
                "url": url,
                "original_content": content[:300] + "..." if len(content) > 300 else content,
                "summary": None,
                "error": f"要約生成エラー: {str(e)}"
            }


def create_summary_agent():
    """要約エージェントのインスタンスを作成"""
    return SummaryAgent()


if __name__ == "__main__":
    # テスト実行
    agent = SummaryAgent()
    
    test_title = "人工知能"
    test_content = """
    人工知能（じんこうちのう、英: artificial intelligence、AI）とは、
    人間の知的能力をコンピュータ上で実現する技術の総称である。
    機械学習、深層学習、自然言語処理などの分野が含まれる。
    近年、ChatGPTなどの大規模言語モデルの登場により、
    AIの実用化が急速に進んでいる。
    """
    
    result = agent.summarize_article(test_title, test_content)
    print("要約結果:")
    print(f"タイトル: {result['title']}")
    print(f"要約: {result['summary']}")
    if result['error']:
        print(f"エラー: {result['error']}")