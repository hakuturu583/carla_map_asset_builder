"""バージョン非依存の Ingestor インターフェース。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ..models import BuildRequest


class Ingestor(ABC):
    """CARLAのバージョンごとに異なる取り込み手順を抽象化する。

    役割は3つ:
      1. build_metadata: 引数から CARLA の JSON メタデータ(dict)を組み立てる
      2. stage: コンテナに渡す Import/ レイアウトをローカルに用意する
      3. container_command: コンテナ内で実行する取り込み+パッケージ化コマンド列
    """

    #: このIngestorが対象とするCARLAバージョン
    carla_version: str

    @abstractmethod
    def build_metadata(self, request: BuildRequest) -> dict:
        """CARLAが読む JSON メタデータ相当の dict を返す。"""

    @abstractmethod
    def stage(self, request: BuildRequest, staging_dir: Path) -> Path:
        """staging_dir 配下にコンテナへ渡す Import/ 一式を作り、そのパスを返す。"""

    @abstractmethod
    def container_command(self, request: BuildRequest) -> list[str]:
        """コンテナ内で実行するシェルコマンド(/bin/bash -c の引数)を返す。"""
