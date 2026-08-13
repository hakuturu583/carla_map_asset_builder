"""CARLAバージョンごとの取り込み(ingest)手順の実装をまとめる。

新しいバージョンをサポートするときは、Ingestor を継承したクラスを追加し、
`get_ingestor()` に登録する。
"""

from __future__ import annotations

from .base import Ingestor
from .v0_9_16 import Ingestor_0_9_16

# CARLAバージョン文字列 -> Ingestor実装 の対応表
_REGISTRY: dict[str, type[Ingestor]] = {
    "0.9.16": Ingestor_0_9_16,
}


def get_ingestor(carla_version: str) -> Ingestor:
    """指定バージョン用の Ingestor を返す。未対応なら ValueError。"""
    try:
        cls = _REGISTRY[carla_version]
    except KeyError:
        supported = ", ".join(sorted(_REGISTRY))
        raise ValueError(
            f"未対応のCARLAバージョンです: {carla_version} (対応: {supported})"
        ) from None
    return cls()


__all__ = ["Ingestor", "get_ingestor"]
