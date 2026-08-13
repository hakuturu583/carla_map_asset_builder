"""CLIレベルのテスト（dry-runでdockerを実行しない）。"""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from carla_map_asset_builder.cli import app

runner = CliRunner()


def _make_files(tmp_path: Path) -> tuple[Path, Path]:
    fbx = tmp_path / "town.fbx"
    xodr = tmp_path / "town.xodr"
    fbx.write_bytes(b"x")
    xodr.write_text("y")
    return fbx, xodr


def test_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "carla-map-asset-builder" in result.stdout


def test_build_dry_run(tmp_path):
    fbx, xodr = _make_files(tmp_path)
    result = runner.invoke(
        app,
        [
            "build",
            "--fbx", str(fbx),
            "--xodr", str(xodr),
            "--image", "carla-build:0.9.16",
            "--output", str(tmp_path / "out"),
            "--dry-run",
        ],
    )
    assert result.exit_code == 0, result.stdout
    assert "docker" in result.stdout
    assert "make import" in result.stdout


def test_build_missing_fbx(tmp_path):
    result = runner.invoke(
        app,
        [
            "build",
            "--fbx", str(tmp_path / "missing.fbx"),
            "--image", "carla-build:0.9.16",
            "--dry-run",
        ],
    )
    assert result.exit_code == 2
    assert "入力エラー" in result.stderr


def test_build_unsupported_version(tmp_path):
    fbx, _ = _make_files(tmp_path)
    result = runner.invoke(
        app,
        [
            "build",
            "--fbx", str(fbx),
            "--image", "carla-build:0.9.16",
            "--carla-version", "0.9.99",
            "--dry-run",
        ],
    )
    assert result.exit_code == 2
    assert "未対応" in result.stderr
