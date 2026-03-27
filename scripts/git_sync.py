#!/usr/bin/env python3
"""git_sync — セッション開始時の pull と定期的な commit & push を行うCLIツール。

使い方:
    python git_sync.py init          # セッション開始: pull + status
    python git_sync.py save "メッセージ"  # 変更を commit & push
    python git_sync.py status        # 現在の状態を確認
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime


REPO_ROOT = None  # git rev-parse で自動検出


def _run(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        capture_output=capture,
        text=True,
        cwd=REPO_ROOT,
    )


def _detect_repo_root() -> str:
    result = _run(["git", "rev-parse", "--show-toplevel"])
    if result.returncode != 0:
        print("エラー: gitリポジトリ内で実行してください。", file=sys.stderr)
        sys.exit(1)
    return result.stdout.strip()


# ─── サブコマンド ─────────────────────────────────

def cmd_init():
    """セッション開始: リモートから最新を取得し、状態を表示する。"""
    print("📥 最新を取得中...")
    result = _run(["git", "pull", "--rebase"])
    if result.returncode != 0:
        print(f"⚠️  pull 失敗:\n{result.stderr}")
    else:
        print(result.stdout.strip() or "Already up to date.")

    print("\n📋 現在の状態:")
    cmd_status()


def cmd_save(message: str | None = None):
    """変更を commit & push する。"""
    # ステージング
    result = _run(["git", "add", "-A"])
    if result.returncode != 0:
        print(f"エラー: staging 失敗:\n{result.stderr}", file=sys.stderr)
        sys.exit(1)

    # 差分チェック
    diff = _run(["git", "diff", "--cached", "--stat"])
    if not diff.stdout.strip():
        print("✅ コミットする変更がありません。")
        return

    print(f"📝 変更ファイル:\n{diff.stdout.strip()}\n")

    # コミット
    if not message:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        message = f"[hakase-x-ai] auto-save {timestamp}"

    result = _run(["git", "commit", "-m", message])
    if result.returncode != 0:
        print(f"エラー: commit 失敗:\n{result.stderr}", file=sys.stderr)
        sys.exit(1)
    print(f"✅ コミット完了: {message}")

    # プッシュ
    print("📤 プッシュ中...")
    result = _run(["git", "push"])
    if result.returncode != 0:
        print(f"⚠️  push 失敗:\n{result.stderr}")
        print("手動で `git push` してください。")
        sys.exit(1)
    print("✅ プッシュ完了")


def cmd_status():
    """現在の git 状態を表示する。"""
    # ブランチ
    branch = _run(["git", "branch", "--show-current"])
    print(f"ブランチ: {branch.stdout.strip()}")

    # 未コミットの変更
    status = _run(["git", "status", "--short"])
    if status.stdout.strip():
        print(f"未コミットの変更:\n{status.stdout.strip()}")
    else:
        print("未コミットの変更: なし")

    # リモートとの差分
    _run(["git", "fetch", "--quiet"])
    ahead_behind = _run(["git", "rev-list", "--left-right", "--count", "HEAD...@{upstream}"])
    if ahead_behind.returncode == 0:
        parts = ahead_behind.stdout.strip().split()
        if len(parts) == 2:
            ahead, behind = parts
            if ahead != "0":
                print(f"📤 {ahead} コミット未プッシュ")
            if behind != "0":
                print(f"📥 {behind} コミット未取得")
            if ahead == "0" and behind == "0":
                print("リモートと同期済み")


# ─── CLI ───────────────────────────────────────────

def main():
    global REPO_ROOT

    parser = argparse.ArgumentParser(description="hakase-x-ai git sync tool")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="セッション開始: pull + status")

    save_parser = sub.add_parser("save", help="変更を commit & push")
    save_parser.add_argument("message", nargs="?", default=None, help="コミットメッセージ（省略時は自動生成）")

    sub.add_parser("status", help="現在の状態を確認")

    args = parser.parse_args()
    REPO_ROOT = _detect_repo_root()

    if args.command == "init":
        cmd_init()
    elif args.command == "save":
        cmd_save(args.message)
    elif args.command == "status":
        cmd_status()


if __name__ == "__main__":
    main()
