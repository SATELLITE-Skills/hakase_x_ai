#!/usr/bin/env python3
"""X API v2 公式 — ツイート検索CLIツール。

satellite-os の x_twitter_official_tool.py と同等のロジックをスタンドアロンで実行する。
OAuth 1.0a (User Context) で tweets/search/recent を叩き、整形済み JSON を返す。
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import hmac
import hashlib
import base64
import urllib.parse
import uuid
from typing import Any, Dict, List

from pathlib import Path

import httpx

X_API_BASE = "https://api.x.com/2"


def _load_env_file() -> None:
    """プロジェクトルートの .env を読み込み、未設定の環境変数をセットする。"""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


# ─── OAuth 1.0a 署名 ───────────────────────────────

def _percent_encode(s: str) -> str:
    return urllib.parse.quote(s, safe="")


def _build_oauth_header(
    method: str,
    url: str,
    params: Dict[str, str],
    consumer_key: str,
    consumer_secret: str,
    access_token: str,
    access_token_secret: str,
) -> str:
    oauth_params = {
        "oauth_consumer_key": consumer_key,
        "oauth_nonce": uuid.uuid4().hex,
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(int(time.time())),
        "oauth_token": access_token,
        "oauth_version": "1.0",
    }
    all_params = {**params, **oauth_params}
    sorted_params = "&".join(
        f"{_percent_encode(k)}={_percent_encode(v)}"
        for k, v in sorted(all_params.items())
    )
    base_string = f"{method.upper()}&{_percent_encode(url)}&{_percent_encode(sorted_params)}"
    signing_key = f"{_percent_encode(consumer_secret)}&{_percent_encode(access_token_secret)}"
    signature = base64.b64encode(
        hmac.new(signing_key.encode(), base_string.encode(), hashlib.sha1).digest()
    ).decode()
    oauth_params["oauth_signature"] = signature
    header_parts = ", ".join(
        f'{_percent_encode(k)}="{_percent_encode(v)}"'
        for k, v in sorted(oauth_params.items())
    )
    return f"OAuth {header_parts}"


# ─── 検索 ──────────────────────────────────────────

def search_recent_tweets(
    *,
    query: str,
    max_results: int = 10,
    consumer_key: str,
    consumer_secret: str,
    access_token: str,
    access_token_secret: str,
    timeout: float = 30.0,
) -> Dict[str, Any]:
    max_results = max(10, min(max_results, 100))
    url = f"{X_API_BASE}/tweets/search/recent"
    params = {
        "query": query,
        "max_results": str(max_results),
        "tweet.fields": "created_at,author_id,public_metrics,lang",
        "expansions": "author_id",
        "user.fields": "username,name,public_metrics",
    }

    auth_header = _build_oauth_header(
        "GET", url, params,
        consumer_key, consumer_secret,
        access_token, access_token_secret,
    )

    with httpx.Client(timeout=timeout) as client:
        r = client.get(url, params=params, headers={"Authorization": auth_header})
        if r.status_code != 200:
            return {
                "error": f"HTTP {r.status_code}",
                "detail": r.text[:2000],
                "query": query,
                "tweets": [],
            }
        data = r.json()

    # ユーザー情報マッピング
    users_map: Dict[str, Dict[str, Any]] = {}
    for user in data.get("includes", {}).get("users", []):
        users_map[user["id"]] = {
            "username": user.get("username", ""),
            "name": user.get("name", ""),
            "followers_count": user.get("public_metrics", {}).get("followers_count", 0),
        }

    # 整形
    tweets: List[Dict[str, Any]] = []
    for tweet in data.get("data", []):
        author = users_map.get(tweet.get("author_id", ""), {})
        metrics = tweet.get("public_metrics", {})
        tweets.append({
            "id": tweet.get("id", ""),
            "text": tweet.get("text", ""),
            "author_username": author.get("username", ""),
            "author_name": author.get("name", ""),
            "author_followers": author.get("followers_count", 0),
            "created_at": tweet.get("created_at", ""),
            "lang": tweet.get("lang", ""),
            "retweet_count": metrics.get("retweet_count", 0),
            "reply_count": metrics.get("reply_count", 0),
            "like_count": metrics.get("like_count", 0),
            "quote_count": metrics.get("quote_count", 0),
            "impression_count": metrics.get("impression_count", 0),
            "bookmark_count": metrics.get("bookmark_count", 0),
        })

    return {
        "query": query,
        "result_count": data.get("meta", {}).get("result_count", 0),
        "tweets": tweets,
    }


# ─── CLI ───────────────────────────────────────────

def main() -> None:
    p = argparse.ArgumentParser(description="X API v2 — Recent Tweet Search")
    p.add_argument("--query", "-q", required=True, help="検索クエリ（X API v2 構文）")
    p.add_argument("--max-results", "-n", type=int, default=10, help="取得件数 (10–100)")
    p.add_argument("-o", "--output", help="出力ファイル（省略時は標準出力）")
    args = p.parse_args()

    _load_env_file()

    consumer_key = os.environ.get("X_API_KEY", "").strip()
    consumer_secret = os.environ.get("X_API_SECRET", "").strip()
    access_token = os.environ.get("X_ACCESS_TOKEN", "").strip()
    access_token_secret = os.environ.get("X_ACCESS_TOKEN_SECRET", "").strip()

    if not all([consumer_key, consumer_secret, access_token, access_token_secret]):
        print(
            "環境変数 X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_TOKEN_SECRET を設定してください。",
            file=sys.stderr,
        )
        sys.exit(1)

    result = search_recent_tweets(
        query=args.query,
        max_results=args.max_results,
        consumer_key=consumer_key,
        consumer_secret=consumer_secret,
        access_token=access_token,
        access_token_secret=access_token_secret,
    )

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"✅ {len(result.get('tweets', []))} 件 → {args.output}")
    else:
        print(text)

    if "error" in result:
        sys.exit(1)


if __name__ == "__main__":
    main()
