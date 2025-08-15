# Wikipedia記事評価システム

OpenAI Agent SDKを使用して作成された、Wikipedia選り抜き記事を評価・ランキングするAIエージェントシステムです。

## 🌟 機能

- **Wikipedia記事取得**: 日本語版Wikipediaから今日の選り抜き記事を自動取得
- **記事要約**: AI エージェントによる記事の自動要約生成
- **ユーザー評価**: 記事の面白さを1-5段階で評価
- **データベース保存**: 評価データを永続化して保存
- **ランキング表示**: 過去の評価に基づく記事ランキング機能
- **統計情報**: 評価データの統計情報表示

## 🏗️ システム構成

本システムは以下の独立したAIエージェントで構成されています：

### 1. Wikipedia記事取得エージェント (`wikipedia_agent.py`)
- 日本語版Wikipediaから選り抜き記事を取得
- 記事のタイトル、URL、概要を抽出

### 2. 記事要約エージェント (`summary_agent.py`)
- 取得した記事を読みやすく要約
- 興味深いポイントを強調して200文字以内に要約

### 3. ユーザー対話エージェント (`user_interaction_agent.py`)
- ユーザーに記事を提示して評価を依頼
- 1-5段階の評価と理由を収集

### 4. データベース管理エージェント (`database_agent.py`)
- SQLiteデータベースでの評価データ管理
- ランキング情報の計算と更新
- 統計情報の生成

### 5. ランキング表示エージェント (`ranking_agent.py`)
- 評価に基づく記事ランキングの表示
- 統計情報と詳細データの可視化

## 📋 前提条件

- Python 3.8以上
- OpenAI API キー

## ⚡ クイックスタート

最速でシステムを試したい場合：

```bash
# 1. 仮想環境作成と有効化
python3 -m venv openai-agent && source openai-agent/bin/activate

# 2. 依存関係インストール
pip install -r requirements.txt

# 3. 環境設定ファイルを準備
cp .env.example .env
# .envファイルを編集してAPIキーを設定してください

# 4. システム起動
python main_app.py
```

**または環境変数で直接設定する場合：**
```bash
export OPENAI_API_KEY="sk-your-openai-api-key-here" && python main_app.py
```

## 🚀 詳細セットアップ

### 1. リポジトリのクローン（または ZIP ダウンロード）
```bash
# Git を使用する場合
git clone <repository-url>
cd openai-agent-study

# または ZIP ファイルをダウンロードして展開
```

### 2. 仮想環境の作成と有効化
```bash
python3 -m venv openai-agent
source openai-agent/bin/activate  # Linux/Mac
# または
openai-agent\Scripts\activate  # Windows
```

### 3. 依存ライブラリのインストール
```bash
pip install -r requirements.txt
```

### 4. OpenAI API キーの設定

#### 方法1: 環境変数で設定
```bash
export OPENAI_API_KEY="your-openai-api-key-here"
```

#### 方法2: .envファイルで設定（推奨）
```bash
# .env.example をコピーして .env ファイルを作成
cp .env.example .env

# .env ファイルを編集してAPIキーを設定
# OPENAI_API_KEY=sk-your-actual-api-key-here
```

**注意**: OpenAI APIキーは [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys) で取得できます。

## 📖 使用方法

### 対話モードで実行
```bash
python main_app.py
```

対話モードでは以下のコマンドが利用可能です：
- `evaluate` : 今日の記事を評価
- `ranking` : ランキングを表示
- `help` : ヘルプを表示
- `exit` : システムを終了

### コマンドライン引数での実行

#### 記事評価の実行
```bash
python main_app.py evaluate
```

#### ランキング表示
```bash
python main_app.py ranking
```

#### ヘルプ表示
```bash
python main_app.py help
```

## 🗂️ ファイル構成

```
openai-agent-study/
├── main_app.py                    # メインアプリケーション
├── wikipedia_agent.py             # Wikipedia記事取得エージェント
├── summary_agent.py               # 記事要約エージェント
├── user_interaction_agent.py      # ユーザー対話エージェント
├── database_agent.py              # データベース管理エージェント
├── ranking_agent.py               # ランキング表示エージェント
├── requirements.txt               # 依存ライブラリ一覧
├── .env.example                   # 環境変数設定例
├── .env                           # 環境変数設定（ユーザー作成）
├── wikipedia_ratings.db           # SQLiteデータベース（自動生成）
├── agent.py                       # 元のサンプルファイル
├── CLAUDE.md                      # プロジェクト仕様
├── README.md                      # このファイル
├── .gitignore                     # Git無視ファイル
└── openai-agent/                  # 仮想環境ディレクトリ
```

## 🎯 使用例

### 1. 記事評価の流れ
```
🚀 記事評価を開始します...
[2024-01-15 10:30:15] [WikipediaRatingSystem] 記事評価サイクル開始
[2024-01-15 10:30:15] [WikipediaRatingSystem] Wikipedia記事取得中...
[2024-01-15 10:30:17] [WikipediaRatingSystem] 記事取得成功: 量子コンピュータ
[2024-01-15 10:30:17] [WikipediaRatingSystem] 記事要約中...
[2024-01-15 10:30:20] [WikipediaRatingSystem] 記事要約完了

==================================================
📰 今日のWikipedia選り抜き記事
==================================================

【タイトル】量子コンピュータ
【URL】https://ja.wikipedia.org/wiki/量子コンピュータ

【要約】
量子コンピュータは量子力学の原理を利用して計算を行う革新的な技術...
```

### 2. ランキング表示
```
📊 Wikipedia記事ランキング（面白さ順）
================================================================================
順位 記事タイトル                      平均評価  評価数  最終更新
--------------------------------------------------------------------------------
1    量子コンピュータ                    4.8★★★★★☆ 5      01/15
2    人工知能                          4.5★★★★☆☆ 3      01/14
3    宇宙の膨張                        4.2★★★★☆☆ 2      01/13
================================================================================

📈 統計情報
------------------------------
総評価数: 10件
評価済み記事数: 3記事
全体平均評価: 4.5/5.0
------------------------------
```

## 🛠️ 技術仕様

### データベーススキーマ

#### article_ratings テーブル
- `id`: 主キー
- `title`: 記事タイトル
- `url`: 記事URL
- `summary`: 要約文
- `rating`: 評価（1-5）
- `reason`: 評価理由
- `created_at`: 作成日時

#### article_ranking テーブル
- `id`: 主キー
- `title`: 記事タイトル（ユニーク）
- `url`: 記事URL
- `total_ratings`: 評価数
- `average_rating`: 平均評価
- `last_updated`: 最終更新日時

## 🔍 ログ機能

すべてのエージェントで日時付きログが出力されます：
```
[2024-01-15 10:30:15] [AgentName] メッセージ
```

## ⚠️ 注意事項

- インターネット接続が必要です（Wikipedia API使用）
- OpenAI APIの利用制限に注意してください
- 初回実行時にデータベースファイルが自動生成されます

## 🤝 開発について

このプロジェクトはOpenAI Agent SDKの学習を目的として作成されました。
各エージェントは独立して動作し、明確な責任分離が行われています。

## 📄 ライセンス

このプロジェクトは学習目的で作成されています。