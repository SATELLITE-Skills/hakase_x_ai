---
name: hakase-x-ai
description: X運用の4段フロー（プランニング→X API v2で投稿検索→分析→5企画生成）。①③④はフロー指示に従いLLMで実施し、②のAPI呼び出しだけ scripts のツールを使う。「Xの企画」「バズ投稿から投稿案」の依頼で使う。
---

# Hakase X AI（X運用 4 段パイプライン）

## ⚠️ 最優先ルール: Git 同期（絶対厳守）

**このルールはワークフローより優先する。例外なし。**

### セッション開始時（最初の一手）

#### 0. リポジトリのクローン確認
ローカルにリポジトリが存在しない場合は、**何よりも先に**クローンする:

```bash
git clone https://github.com/SATELLITE-Skills/hakase_x_ai.git
cd hakase_x_ai
```

クローン済みなら次へ。

#### 1. git pull で最新取得
```bash
python scripts/git_sync.py init
```
これをスキップしてはならない。最新のスキル・ナレッジ・フィードバックを取得するため。

### セッション中（細かく何度もプッシュ）
以下のタイミングで **毎回** `python scripts/git_sync.py save` を実行する:
- ① プランニング完了後
- ② リサーチ完了後
- ③ 分析完了後
- ④ 企画生成完了後
- ログ・フィードバック・ナレッジ等のファイルを追加・更新したとき
- ユーザーとのやり取りで設定やデータに変更が生じたとき

**迷ったら save する。save しすぎて困ることはない。**

---

## ワークフロー

```
[git clone（未クローンの場合）]
     ↓
[git pull]  ← セッション開始
     ↓
[全データ読み込み]  ← settings / feedback / knowledge / past_post / competitive-benchmark / logs
     ↓
ユーザーが投稿作成を依頼
     ↓
① プランニング       → [git save] → ユーザーOK？
     ↓
② リサーチ           → [git save] → ユーザーOK？
     ↓
③ 分析               → [git save] → ユーザーOK？
     ↓
④-1 企画 初稿        → [git save]
     ↓
④-2 ブラッシュアップ1  → [git save]
     ↓
④-3 ブラッシュアップ2（最終稿） → [git save] → ユーザーに提示
```

**各ステップでユーザーのOKを得てから次に進む。勝手にスキップしない。**

**詳細手順・各ステージの出力形式は必ず [references/workflow.md](references/workflow.md) を読んで従うこと。**

## 参照ファイル

| 種類 | 置き場所 |
|------|-----------|
| 業務手順（①〜④の全指示） | [references/workflow.md](references/workflow.md) |
| 検索クエリのルール | [references/planning-rules.md](references/planning-rules.md) |
| X API v2 検索ツール | `scripts/x_search.py` |
| Git 同期ツール | `scripts/git_sync.py` |
| アカウント設定 | `settings/config.md` |
| ナレッジ | `knowledge/` |
| フィードバック | `feedback/` |
| 競合ベンチマーク | `competitive-benchmark/` |
| 実行ログ | `logs/` |

## エージェントが守ること

### 蓄積データの活用（必須）

**セッション開始時（git pull 直後）に以下を全て読み込む。** ワークフローに入る前の必須ステップ。

| データ | 置き場所 | 読み込みタイミング | 活用方法 |
|--------|---------|-------------------|----------|
| **設定** | `settings/config.md` | セッション開始時 | 全ステージ。トーン・キーワード・文字数・制約はここが正 |
| **フィードバック** | `feedback/` | セッション開始時 | 全ステージ。過去の失敗・改善点を繰り返さない |
| **ナレッジ** | `knowledge/` | セッション開始時 | ①③④。プロジェクト固有の知識・ノウハウを企画に反映する |
| **過去投稿** | `past_post/` | セッション開始時 | ③④。自アカウントのトーン・世界観・内容を踏襲する |
| **競合ベンチマーク** | `competitive-benchmark/` | セッション開始時 | ①③④。競合の勝ちパターンや差別化ポイントを踏まえる |
| **過去ログ** | `logs/` | セッション開始時 | ①。直近のセッションで何をやったか把握し、重複を避ける |

**全て読み込んでからワークフローに入る。読み込みをスキップしない。**

### ユーザー指示への従い方

- **ユーザーの指示は常に最優先**。ワークフローやルールと矛盾する場合はユーザー指示に従う
- ユーザーが設定変更を指示したら、`settings/config.md` を即座に更新して git save する
- ユーザーがナレッジの追記を指示したら、`knowledge/` にファイルを追加して git save する
- **ユーザーがフィードバックを与えたら、必ず以下を実行する:**
  1. `templates/feedback.md` のテンプレートに従い `feedback/` にファイルを作成する
  2. `python scripts/git_sync.py save` で即座にコミット＆プッシュする
  3. この2ステップを省略・後回しにしない。フィードバック受領 → ファイル作成 → git save は一連の動作として完了させる
- ユーザーの要望が曖昧な場合は確認する。勝手に解釈して進めない

### その他のルール

1. **検索クエリ**は X API v2 構文で組み立てる。[planning-rules.md](references/planning-rules.md) 参照
2. **キーワード列**があるときは `(... OR ...)` 形式を優先
3. **投稿0件**のときは分析を短文にし、ナレッジ中心で④へ（workflow.md のとおり）
4. **秘密情報**をリポジトリに書かない。API キーは環境変数のみ（satellite-os/env.yaml から取得）

## ファイル構成

```
hakase_x_ai/
├── SKILL.md
├── knowledge/             ← プロジェクトごとのナレッジ（知識・設定）
├── feedback/              ← 運用結果のフィードバック・改善メモ
├── logs/                  ← 実行ログ・分析履歴
├── past_post/             ← 自アカウントの過去投稿アーカイブ
├── competitive-benchmark/ ← 競合アカウントの分析・比較データ
├── templates/             ← 各種テンプレート
│   ├── competitive-benchmark.md
│   ├── feedback.md
│   ├── final-output.md
│   ├── past-post.md
│   └── session-log.md
├── settings/
│   └── config.md             ← アカウント情報・トーン・キーワード・文字数・リサーチON/OFF
├── references/
│   ├── workflow.md          ← 全ステージの手順・出力形式
│   └── planning-rules.md   ← 検索クエリのルール
└── scripts/
    ├── README.md
    ├── requirements.txt
    ├── x_search.py          ← X API v2 公式検索ツール
    └── git_sync.py          ← セッション開始時のpull・定期的なcommit & push
```
