"""CARLA 0.9.16 用の取り込み(map ingestion)実装。

参考: CARLA公式の "Map ingestion" / Util/Docker/docker_tools.py の流れを
コンテナ内コマンドとして再現する。cook可能なソースビルド済みイメージが前提。
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from ..models import BuildRequest
from .base import Ingestor


class Ingestor_0_9_16(Ingestor):
    carla_version = "0.9.16"

    # コンテナ内マウント先
    INPUT_MOUNT = "/input"
    OUTPUT_MOUNT = "/output"

    def build_metadata(self, request: BuildRequest) -> dict:
        """引数から CARLA の map_package JSON 相当の dict を生成する (方式B)。"""
        maps = []
        for m in request.maps:
            entry: dict = {
                "name": m.name,
                "source": f"./{m.fbx.name}",
                "use_carla_materials": m.use_carla_materials,
            }
            if m.xodr is not None:
                entry["xodr"] = f"./{m.xodr.name}"
            maps.append(entry)
        return {"maps": maps, "props": []}

    def stage(self, request: BuildRequest, staging_dir: Path) -> Path:
        """staging_dir/Import/ に fbx・xodr・<package>.json を配置する。"""
        import_dir = staging_dir / "Import"
        import_dir.mkdir(parents=True, exist_ok=True)

        for m in request.maps:
            shutil.copy2(m.fbx, import_dir / m.fbx.name)
            if m.xodr is not None:
                shutil.copy2(m.xodr, import_dir / m.xodr.name)

        # JSONファイル名がパッケージ名になる
        metadata = self.build_metadata(request)
        json_path = import_dir / f"{request.package_name}.json"
        json_path.write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return import_dir

    def container_command(self, request: BuildRequest) -> list[str]:
        """コンテナ内での取り込み+パッケージ化を行うシェルコマンドを返す。"""
        root = request.carla_root
        pkg = request.package_name
        script = "\n".join(
            [
                "set -euo pipefail",
                # 既存のImportを掃除して、渡された入力を配置
                f'rm -rf "{root}/Import"/* || true',
                f'mkdir -p "{root}/Import"',
                f'cp -a "{self.INPUT_MOUNT}/Import/." "{root}/Import/"',
                f'cd "{root}"',
                # fbx+xodr を UE アセットとして取り込む
                "make import",
                # 配布可能な .tar.gz パッケージを生成
                f'make package ARGS="--packages={pkg}"',
                # 生成物(Dist/)をホスト側へ回収
                f'mkdir -p "{self.OUTPUT_MOUNT}"',
                f'cp -a "{root}/Dist/." "{self.OUTPUT_MOUNT}/" 2>/dev/null || true',
            ]
        )
        return ["/bin/bash", "-c", script]
