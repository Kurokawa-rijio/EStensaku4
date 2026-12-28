"""ES本文の字数を計測し、上限の90〜100%に入るか判定する。"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys


@dataclass(frozen=True)
class CheckResult:
    count: int
    limit: int
    minimum: int

    @property
    def ok(self) -> bool:
        return self.minimum <= self.count <= self.limit


def count_chars(text: str) -> int:
    """改行（CR/LF）を除くUnicodeコードポイントを数える。空白は数える。"""
    return len(text.replace("\r", "").replace("\n", ""))


def check(text: str, limit: int) -> CheckResult:
    if type(limit) is not int or limit <= 0:
        raise ValueError("文字数上限は正の整数で指定してください。")
    # 整数演算で90%の切り上げを厳密に求める。
    minimum = (9 * limit + 9) // 10
    return CheckResult(count_chars(text), limit, minimum)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("limit", type=int, help="文字数上限（正の整数）")
    parser.add_argument("file", nargs="?", help="UTF-8の本文ファイル。省略時は標準入力")
    args = parser.parse_args(argv)
    if args.limit <= 0:
        parser.error("文字数上限は正の整数で指定してください。")
    try:
        text = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
        result = check(text, args.limit)
    except (OSError, UnicodeError) as exc:
        print(f"本文を読み込めません: {exc}", file=sys.stderr)
        return 2
    label = "合格" if result.ok else ("超過" if result.count > result.limit else "不足")
    print(f"{result.count}/{result.limit}字 {label}（許容範囲: {result.minimum}〜{result.limit}字）")
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
