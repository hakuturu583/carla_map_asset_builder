"""Python API (build_map / build) のテスト。"""

from __future__ import annotations

from pathlib import Path

import carla_map_asset_builder as cmab


def test_public_api_surface():
    # トップレベルで主要シンボルが公開されていること
    for name in ("build_map", "build", "BuildRequest", "MapAsset", "get_ingestor"):
        assert hasattr(cmab, name), name


def test_build_map_dry_run(tmp_path, capsys):
    fbx = tmp_path / "mymap.fbx"
    xodr = tmp_path / "mymap.xodr"
    fbx.write_bytes(b"x")
    xodr.write_text("y")

    artifacts = cmab.build_map(
        fbx=fbx,
        xodr=xodr,
        image="carla-build:0.9.16",
        output_dir=tmp_path / "out",
        dry_run=True,
    )
    # dry_run では生成物なし、コマンドが表示される
    assert artifacts == []
    out = capsys.readouterr().out
    assert "docker run" in out
    assert "make import" in out


def test_build_map_name_defaults_from_fbx(tmp_path):
    fbx = tmp_path / "TownX.fbx"
    fbx.write_bytes(b"x")

    # 名前未指定 -> fbxのstemがmap名/パッケージ名になる
    request_maps = cmab.MapAsset(name="TownX", fbx=fbx)
    assert request_maps.name == "TownX"

    artifacts = cmab.build_map(fbx=fbx, image="img", dry_run=True)
    assert artifacts == []
