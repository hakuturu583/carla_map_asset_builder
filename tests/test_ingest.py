"""docker不要なユニットテスト（メタデータ生成・staging・argv組み立て）。"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from carla_map_asset_builder import docker_runner
from carla_map_asset_builder.models import BuildRequest, MapAsset
from carla_map_asset_builder.versions import get_ingestor


@pytest.fixture
def sample_files(tmp_path: Path) -> tuple[Path, Path]:
    fbx = tmp_path / "mymap.fbx"
    xodr = tmp_path / "mymap.xodr"
    fbx.write_bytes(b"fake-fbx")
    xodr.write_text("<OpenDRIVE></OpenDRIVE>")
    return fbx, xodr


def _make_request(tmp_path: Path, fbx: Path, xodr: Path | None) -> BuildRequest:
    return BuildRequest(
        package_name="mymap",
        maps=[MapAsset(name="mymap", fbx=fbx, xodr=xodr)],
        output_dir=tmp_path / "out",
        image="carla-build:0.9.16",
        carla_version="0.9.16",
    )


def test_build_metadata_with_xodr(tmp_path, sample_files):
    fbx, xodr = sample_files
    ingestor = get_ingestor("0.9.16")
    meta = ingestor.build_metadata(_make_request(tmp_path, fbx, xodr))

    assert meta["props"] == []
    assert len(meta["maps"]) == 1
    entry = meta["maps"][0]
    assert entry["name"] == "mymap"
    assert entry["source"] == "./mymap.fbx"
    assert entry["xodr"] == "./mymap.xodr"
    assert entry["use_carla_materials"] is True


def test_build_metadata_without_xodr(tmp_path, sample_files):
    fbx, _ = sample_files
    ingestor = get_ingestor("0.9.16")
    meta = ingestor.build_metadata(_make_request(tmp_path, fbx, None))
    assert "xodr" not in meta["maps"][0]


def test_stage_creates_import_layout(tmp_path, sample_files):
    fbx, xodr = sample_files
    ingestor = get_ingestor("0.9.16")
    request = _make_request(tmp_path, fbx, xodr)

    import_dir = ingestor.stage(request, tmp_path / "staging")

    assert (import_dir / "mymap.fbx").is_file()
    assert (import_dir / "mymap.xodr").is_file()
    json_path = import_dir / "mymap.json"
    assert json_path.is_file()
    loaded = json.loads(json_path.read_text())
    assert loaded["maps"][0]["source"] == "./mymap.fbx"


def test_container_command_contains_make_steps(tmp_path, sample_files):
    fbx, xodr = sample_files
    ingestor = get_ingestor("0.9.16")
    cmd = ingestor.container_command(_make_request(tmp_path, fbx, xodr))

    assert cmd[0] == "/bin/bash"
    assert cmd[1] == "-c"
    script = cmd[2]
    assert "make import" in script
    assert "make package ARGS=\"--packages=mymap\"" in script


def test_build_run_argv():
    argv = docker_runner.build_run_argv(
        image="carla-build:0.9.16",
        input_dir=Path("/staging"),
        output_dir=Path("/out"),
        input_mount="/input",
        output_mount="/output",
        command=["/bin/bash", "-c", "echo hi"],
        extra_args=["--gpus=all"],
    )
    assert argv[:3] == ["docker", "run", "--rm"]
    assert "/staging:/input:ro" in argv
    assert "/out:/output" in argv
    assert "--gpus=all" in argv
    assert argv[-3:] == ["/bin/bash", "-c", "echo hi"]
    # imageはcommandの直前
    assert argv[argv.index("/bin/bash") - 1] == "carla-build:0.9.16"


def test_unsupported_version_raises():
    with pytest.raises(ValueError):
        get_ingestor("0.9.99")


def test_missing_fbx_validation(tmp_path):
    req = _make_request(tmp_path, tmp_path / "nope.fbx", None)
    with pytest.raises(FileNotFoundError):
        req.validate()
