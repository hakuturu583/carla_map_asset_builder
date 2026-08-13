#!/usr/bin/env python3
"""pyproject.toml と __init__.py の version を揃えて1段上げる。

使い方:
    python3 tools/bump_version.py {major|minor|patch}

新しいバージョン文字列(例: 0.2.0)を標準出力に1行だけ出す。
GitHub Actions の release ジョブがこの出力をタグ名に使う。
外部依存なし(標準ライブラリのみ)で、フォーマットを壊さないよう正規表現で置換する。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = ROOT / "pyproject.toml"
INIT = ROOT / "src" / "carla_map_asset_builder" / "__init__.py"

_LEVELS = ("major", "minor", "patch")

# それぞれ (接頭辞)(バージョン)(接尾辞) の3グループ
_PYPROJECT_RE = re.compile(r'(?m)^(version\s*=\s*")(\d+\.\d+\.\d+)(")')
_INIT_RE = re.compile(r'(?m)^(__version__\s*=\s*")(\d+\.\d+\.\d+)(")')


def _bump(version: str, level: str) -> str:
    major, minor, patch = (int(x) for x in version.split("."))
    if level == "major":
        major, minor, patch = major + 1, 0, 0
    elif level == "minor":
        minor, patch = minor + 1, 0
    else:
        patch += 1
    return f"{major}.{minor}.{patch}"


def _apply(path: Path, pattern: re.Pattern, new_version: str) -> None:
    text = path.read_text(encoding="utf-8")
    if not pattern.search(text):
        raise SystemExit(f"バージョン表記が見つかりません: {path}")
    path.write_text(
        pattern.sub(lambda m: m.group(1) + new_version + m.group(3), text, count=1),
        encoding="utf-8",
    )


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in _LEVELS:
        raise SystemExit(f"usage: bump_version.py {{{'|'.join(_LEVELS)}}}")
    level = sys.argv[1]

    # pyproject.toml のバージョンを真実の源として読む
    m = _PYPROJECT_RE.search(PYPROJECT.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit("pyproject.toml に version が見つかりません")
    new_version = _bump(m.group(2), level)

    _apply(PYPROJECT, _PYPROJECT_RE, new_version)
    _apply(INIT, _INIT_RE, new_version)

    print(new_version)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
