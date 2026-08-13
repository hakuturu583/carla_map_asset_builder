"""CLI引数からビルドまでを橋渡しするデータモデル。"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class MapAsset:
    """取り込む1つのマップの定義。

    CLI引数から組み立てられ、metadata.py がこれを CARLA の JSON へ変換する。
    """

    name: str
    fbx: Path
    xodr: Path | None = None
    use_carla_materials: bool = True

    def validate(self) -> None:
        """入力ファイルの存在チェック。問題があれば FileNotFoundError を送出。"""
        if not self.name:
            raise ValueError("マップ名(name)が空です")
        if not self.fbx.is_file():
            raise FileNotFoundError(f"fbxが見つかりません: {self.fbx}")
        if self.fbx.suffix.lower() != ".fbx":
            raise ValueError(f"fbxの拡張子が不正です: {self.fbx}")
        if self.xodr is not None:
            if not self.xodr.is_file():
                raise FileNotFoundError(f"xodrが見つかりません: {self.xodr}")
            if self.xodr.suffix.lower() != ".xodr":
                raise ValueError(f"xodrの拡張子が不正です: {self.xodr}")


@dataclass(frozen=True)
class BuildRequest:
    """1回のビルド実行に必要な情報一式。"""

    package_name: str
    maps: list[MapAsset]
    output_dir: Path
    image: str
    carla_version: str
    carla_root: str = "/home/carla/carla"
    extra_docker_args: list[str] = field(default_factory=list)
    dry_run: bool = False

    def validate(self) -> None:
        if not self.package_name:
            raise ValueError("パッケージ名(package_name)が空です")
        if not self.maps:
            raise ValueError("取り込むマップが1つも指定されていません")
        for m in self.maps:
            m.validate()
