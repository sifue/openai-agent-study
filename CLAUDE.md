# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 言語設定 (Language Configuration)

このプロジェクトは日本語環境での動作を前提としています。

- **コミュニケーション**: 日本語で対応してください
- **コメント**: コードコメントは日本語で記述
- **ドキュメント**: 技術文書は日本語で作成
- **エラーメッセージ**: 可能な限り日本語で表示
- **変数名・関数名**: 英語を使用（国際的な慣例に従う）

## プロジェクト状況

このプロジェクトでは、[OpenAI Agent SDK](https://openai.github.io/openai-agents-python/)を私用してAIエージェントを開発しています。

以下のことをするAIエージェントを開発してください。

- Wikipediaのトップに表示されている選り抜き記事を取得
- 以上の記事を要約
- それが面白いかどうか判断をユーザーに求める
- 過去のユーザーの判断の結果をデータベースに保存し
- 過去の選り抜き記事のランキングを保持する
- ユーザーから求められるとそのランキングを表示する

 Wikipediaの選り抜き記事を取得するAIエージェントとそれを要約するエージェント、またユーザーに判断をあおぐエージェントとユーザーからの評価を採点してデータベースに保存するエージェントをOpenAI Agent SDKに沿って別々に用意してください。

## ライブラリ

APIの利用やライブラリの利用は必要に応じて行ってください。

## 環境構築

すでに、

```bash
python3 -m venv openai-agent
source openai-agent/bin/activate
export export OPENAI_API_KEY=....
```

は実施済みです。

## 非機能要件
- 使い方のREADME.mdを作成すること
- Gitでの管理をするために、.gitignoreを作成すること
- ログを日時付きで表示すること