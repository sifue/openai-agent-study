"""
Wikipedia選り抜き記事取得エージェント
"""
import requests
from bs4 import BeautifulSoup
from agents import Agent


class WikipediaAgent(Agent):
    def __init__(self):
        super().__init__(
            name="WikipediaFetcher",
            instructions="""
あなたはWikipediaから選り抜き記事を取得する専門エージェントです。
日本語版Wikipediaのトップページから「選り抜き記事」を取得し、
記事のタイトル、URL、概要を返してください。
"""
        )
    
    def get_featured_article(self):
        """日本語版Wikipediaから選り抜き記事を取得"""
        try:
            # 日本語版Wikipediaメインページにアクセス
            url = "https://ja.wikipedia.org/wiki/メインページ"
            response = requests.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 選り抜き記事セクションを探す
            featured_section = soup.find('div', id='fa_and_ga')
            if not featured_section:
                # 別の方法で「選り抜き記事」ヘッダーから探す
                heading = soup.find('span', string='選り抜き記事')
                if heading:
                    featured_section = heading.parent.parent  # h2 -> div (mainpage-content)
                
            if not featured_section:
                return {
                    "error": "選り抜き記事セクションが見つかりませんでした",
                    "title": None,
                    "url": None,
                    "content": None
                }
            
            # 記事タイトルとリンクを取得
            # まず記事へのリンクを探す（:が含まれないWikiリンク）
            all_links = featured_section.find_all('a', href=True)
            article_links = []
            
            for link in all_links:
                href = link.get('href', '')
                if '/wiki/' in href and ':' not in href:
                    # 特殊なページを除外（ファイル、画像、リダイレクト等）
                    if not any(exclude in href for exclude in ['File:', 'Category:', 'Template:', '#']):
                        article_links.append(link)
            
            if not article_links:
                # デバッグ情報出力
                all_hrefs = [link.get('href') for link in all_links]
                return {
                    "error": f"選り抜き記事のリンクが見つかりませんでした。見つかったリンク: {all_hrefs[:5]}",
                    "title": None,
                    "url": None,
                    "content": None
                }
            
            # 最初の記事リンクを使用
            title_link = article_links[0]
            article_title = title_link.get_text().strip()
            article_url = "https://ja.wikipedia.org" + title_link.get('href')
            
            # 概要テキストを取得（セクション全体のテキスト）
            content = featured_section.get_text().strip()
            # ヘッダー部分を除去
            if '選り抜き記事' in content:
                content = content.split('選り抜き記事', 1)[1].strip()
            
            # 不要な部分を除去
            content = content.replace('\n', ' ').replace('\t', ' ')
            while '  ' in content:  # 連続するスペースを単一に
                content = content.replace('  ', ' ')
            
            # 長すぎる場合は最初の500文字に制限
            if len(content) > 500:
                content = content[:500] + "..."
            
            return {
                "title": article_title,
                "url": article_url,
                "content": content,
                "error": None
            }
            
        except requests.RequestException as e:
            return {
                "error": f"ネットワークエラー: {str(e)}",
                "title": None,
                "url": None,
                "content": None
            }
        except Exception as e:
            return {
                "error": f"予期しないエラー: {str(e)}",
                "title": None,
                "url": None,
                "content": None
            }


def create_wikipedia_agent():
    """Wikipedia取得エージェントのインスタンスを作成"""
    return WikipediaAgent()


if __name__ == "__main__":
    # テスト実行
    agent = WikipediaAgent()
    result = agent.get_featured_article()
    print("取得結果:")
    print(f"タイトル: {result['title']}")
    print(f"URL: {result['url']}")
    print(f"内容: {result['content'][:200]}...")
    if result['error']:
        print(f"エラー: {result['error']}")