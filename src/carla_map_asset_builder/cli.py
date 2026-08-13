"""CLIエントリポイント。"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from . import DEFAULT_CARLA_VERSION, SUPPORTED_CARLA_VERSIONS, __version__
from . import ingest as ingest_mod
from .models import BuildRequest, MapAsset

app = typer.Typer(
    add_completion=False,
    help="Docker内のCARLAでマップ/アセットをビルド(ingest/cook)するCLI。",
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"carla-map-asset-builder {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    _version: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="バージョンを表示して終了。",
    ),
) -> None:
    """CARLAアセットビルダー。"""


@app.command()
def build(
    fbx: Path = typer.Option(..., "--fbx", help="取り込むマップのfbxファイル。"),
    xodr: Optional[Path] = typer.Option(
        None, "--xodr", help="対応するOpenDRIVE(.xodr)ファイル。"
    ),
    name: Optional[str] = typer.Option(
        None, "--name", help="マップ名(未指定ならfbxのファイル名を使用)。"
    ),
    package: Optional[str] = typer.Option(
        None, "--package", help="パッケージ名(未指定ならマップ名を使用)。"
    ),
    image: str = typer.Option(
        ...,
        "--image",
        help="cook可能なCARLAビルド済みDockerイメージ名。",
    ),
    output: Path = typer.Option(
        Path("./dist"), "--output", "-o", help="生成物の出力先ディレクトリ。"
    ),
    carla_version: str = typer.Option(
        DEFAULT_CARLA_VERSION, "--carla-version", help="対象CARLAバージョン。"
    ),
    carla_root: str = typer.Option(
        "/home/carla/carla",
        "--carla-root",
        help="コンテナ内のCARLAソースルート。",
    ),
    use_carla_materials: bool = typer.Option(
        True,
        "--use-carla-materials/--no-carla-materials",
        help="CARLA標準マテリアルを適用するか。",
    ),
    docker_arg: list[str] = typer.Option(
        [],
        "--docker-arg",
        help="docker run に渡す追加引数(複数指定可)。例: --docker-arg=--gpus=all",
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="dockerを実行せず、生成コマンドを表示するだけ。"
    ),
) -> None:
    """fbx(+xodr)からCARLAマップパッケージ(.tar.gz)をビルドする。"""
    if carla_version not in SUPPORTED_CARLA_VERSIONS:
        supported = ", ".join(SUPPORTED_CARLA_VERSIONS)
        typer.secho(
            f"未対応のCARLAバージョン: {carla_version} (対応: {supported})",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(code=2)

    map_name = name or fbx.stem
    package_name = package or map_name

    request = BuildRequest(
        package_name=package_name,
        maps=[
            MapAsset(
                name=map_name,
                fbx=fbx,
                xodr=xodr,
                use_carla_materials=use_carla_materials,
            )
        ],
        output_dir=output,
        image=image,
        carla_version=carla_version,
        carla_root=carla_root,
        extra_docker_args=list(docker_arg),
        dry_run=dry_run,
    )

    try:
        request.validate()
    except (ValueError, FileNotFoundError) as exc:
        typer.secho(f"入力エラー: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2)

    typer.secho(
        f"ビルド開始: package={package_name} map={map_name} "
        f"version={carla_version} image={image}",
        fg=typer.colors.CYAN,
    )

    try:
        artifacts = ingest_mod.build(request)
    except Exception as exc:  # noqa: BLE001 - CLI境界でまとめて表示
        typer.secho(f"ビルド失敗: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    if dry_run:
        return

    if artifacts:
        typer.secho("生成物:", fg=typer.colors.GREEN)
        for a in artifacts:
            typer.echo(f"  {a}")
    else:
        typer.secho(
            "出力ディレクトリに生成物が見つかりませんでした。"
            "コンテナ内のビルドが失敗している可能性があります。",
            fg=typer.colors.YELLOW,
            err=True,
        )


if __name__ == "__main__":
    app()
