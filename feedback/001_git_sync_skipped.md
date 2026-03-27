===
名前：Git同期ルールの未遵守
説明：SKILL.mdの最優先ルール「Git同期（絶対厳守）」に従わず、各ステージ完了後にgit saveを実行しなかった
===

## フィードバック内容

- セッション開始時に `python scripts/git_sync.py init` を実行しなかった
- 各ステージ完了後に成果物をファイル保存 → `git_sync.py save` を実行しなかった
- SKILL.mdに「迷ったら save する。save しすぎて困ることはない。」と明記されているにもかかわらず、一度もsaveを挟まなかった

## 本来やるべきだったこと

1. セッション開始時に `python scripts/git_sync.py init` を実行（最新取得）
2. ① プランニング完了後 → `plan.md` 保存 → `git_sync.py save`
3. ② リサーチ完了後 → `results.json` 保存 → `git_sync.py save`
4. ③ 分析完了後 → `analysis.md` 保存 → `git_sync.py save`
5. ④ 各ラウンド完了後 → `ideas_draft.md` / `ideas_v2.md` / `ideas_final.md` 保存 → `git_sync.py save`

## 改善ポイント

- **Git同期はワークフローより優先する最優先ルール**。ステージの作業に集中しても、完了後のsaveを絶対に忘れない
- **成果物は必ずファイルとして保存してからsave**する。会話内で完結させずファイルに残す
- セッション開始時の `git_sync.py init` は最初の一手。これをスキップするとナレッジ・フィードバック・スキルの最新版が反映されない
- 次回以降、このフィードバック自体が `feedback/` に存在するので、セッション開始時に読み込まれて同じミスを防げる
