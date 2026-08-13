"""Docker内のCARLAでマップ/アセットをビルドするためのライブラリ。

Python APIとしての使い方:

    from carla_map_asset_builder import build_map

    artifacts = build_map(
        fbx="path/to/mymap.fbx",
        xodr="path/to/mymap.xodr",
        image="carla-build:0.9.16",
        output_dir="./dist",
    )

より細かく制御したい場合:

    from carla_map_asset_builder import BuildRequest, MapAsset, build

    request = BuildRequest(
        package_name="mymap",
        maps=[MapAsset(name="mymap", fbx=Path("mymap.fbx"), xodr=Path("mymap.xodr"))],
        output_dir=Path("./dist"),
        image="carla-build:0.9.16",
        carla_version="0.9.16",
    )
    artifacts = build(request)
"""

from __future__ import annotations

__version__ = "0.1.0"

# サポートするCARLAバージョン（増える場合は versions/ 配下に実装を追加する）
SUPPORTED_CARLA_VERSIONS = ("0.9.16",)
DEFAULT_CARLA_VERSION = "0.9.16"

from .ingest import build, build_map  # noqa: E402  (定数定義後にimportする必要がある)
from .models import BuildRequest, MapAsset  # noqa: E402
from .versions import Ingestor, get_ingestor  # noqa: E402

__all__ = [
    "__version__",
    "SUPPORTED_CARLA_VERSIONS",
    "DEFAULT_CARLA_VERSION",
    "build",
    "build_map",
    "BuildRequest",
    "MapAsset",
    "Ingestor",
    "get_ingestor",
]
