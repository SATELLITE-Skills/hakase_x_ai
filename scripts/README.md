# hakase_x_ai — scripts（外部APIツールのみ）

このフォルダには **データ取得用の CLI ツール** だけを置く。

| スクリプト | 役割 |
|------------|------|
| `x_search.py` | X API v2 公式で直近ツイートを検索し、本文・指標を JSON で返す |

プランニング・分析・企画生成は **Python では行わない**。手順は上位の `references/workflow.md` と `SKILL.md` を参照。

## 環境変数（satellite-os/env.yaml から取得）

| 名前 | 用途 |
|------|------|
| `X_API_KEY` | OAuth 1.0a Consumer Key |
| `X_API_SECRET` | OAuth 1.0a Consumer Secret |
| `X_ACCESS_TOKEN` | OAuth 1.0a Access Token |
| `X_ACCESS_TOKEN_SECRET` | OAuth 1.0a Access Token Secret |

## インストール

```bash
pip install -r requirements.txt
```

## 使用例

```bash
python x_search.py -q '(スキンケア OR 美容液) lang:ja -is:retweet' -n 20 -o results.json
```
