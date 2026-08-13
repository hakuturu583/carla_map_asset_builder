"""docker コマンドの組み立てと実行。"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


class DockerError(RuntimeError):
    """docker実行に関する失敗。"""


def ensure_docker_available() -> None:
    """docker CLI が使えるか確認する。"""
    if shutil.which("docker") is None:
        raise DockerError("docker が見つかりません。Dockerをインストールしてください。")


def build_run_argv(
    *,
    image: str,
    input_dir: Path,
    output_dir: Path,
    input_mount: str,
    output_mount: str,
    command: list[str],
    extra_args: list[str] | None = None,
) -> list[str]:
    """`docker run ...` の argv を組み立てる（実行はしない）。

    テストしやすいよう、コマンド生成と実行を分離している。
    """
    argv = [
        "docker",
        "run",
        "--rm",
        "-v",
        f"{input_dir}:{input_mount}:ro",
        "-v",
        f"{output_dir}:{output_mount}",
    ]
    if extra_args:
        argv.extend(extra_args)
    argv.append(image)
    argv.extend(command)
    return argv


def run(argv: list[str]) -> int:
    """docker コマンドを実行し、終了コードを返す。失敗時は DockerError。"""
    try:
        proc = subprocess.run(argv, check=False)
    except OSError as exc:  # pragma: no cover - 実行環境依存
        raise DockerError(f"docker実行に失敗しました: {exc}") from exc
    if proc.returncode != 0:
        raise DockerError(f"docker がエラー終了しました (code={proc.returncode})")
    return proc.returncode
