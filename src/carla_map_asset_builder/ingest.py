"""ビルド全体のオーケストレーション。

staging(入力の配置) -> docker run(取り込み+パッケージ化) -> 生成物の回収
という流れをまとめる。
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from . import docker_runner
from .models import BuildRequest
from .versions import get_ingestor


def build(request: BuildRequest) -> list[Path]:
    """BuildRequest に従ってアセットをビルドし、生成物パスの一覧を返す。

    dry_run のときは docker を実行せず、組み立てた argv を表示するだけ。
    """
    request.validate()
    ingestor = get_ingestor(request.carla_version)

    # docker の bind mount は絶対パス必須（相対だと名前付きボリューム扱いになる）
    output_dir = request.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="carla-ingest-") as tmp:
        staging_dir = Path(tmp).resolve()
        ingestor.stage(request, staging_dir)

        argv = docker_runner.build_run_argv(
            image=request.image,
            input_dir=staging_dir,
            output_dir=output_dir,
            input_mount=ingestor.INPUT_MOUNT,
            output_mount=ingestor.OUTPUT_MOUNT,
            command=ingestor.container_command(request),
            extra_args=request.extra_docker_args,
        )

        if request.dry_run:
            print("[dry-run] 実行される docker コマンド:")
            print("  " + " ".join(_quote(a) for a in argv))
            print(f"[dry-run] staging(Import/) 内容: {sorted(p.name for p in (staging_dir / 'Import').iterdir())}")
            return []

        docker_runner.ensure_docker_available()
        docker_runner.run(argv)

    # 生成物を回収
    return sorted(p for p in output_dir.rglob("*") if p.is_file())


def _quote(arg: str) -> str:
    """表示用の簡易クォート。"""
    if any(c in arg for c in " \t\n\"'"):
        escaped = arg.replace('"', '\\"')
        return f'"{escaped}"'
    return arg
