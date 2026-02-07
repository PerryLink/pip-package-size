from __future__ import annotations

import click
from pathlib import Path
from rich.console import Console

from . import __version__
from .core import PackageAnalyzer
from .formatter import FileExporter, PlainFormatter, RichFormatter
from .utils import parse_size


@click.command()
@click.option("--path", "env_path", type=click.Path(exists=True, file_okay=False, path_type=Path), help="指定 Python 环境路径")
@click.option("--top", type=int, help="只显示前 N 个最大的包")
@click.option("--sort", "sort_by", type=click.Choice(["size", "name"]), default="size", show_default=True, help="排序方式")
@click.option("--min-size", type=str, help="最小大小阈值，如 10MB")
@click.option("--include-cache", is_flag=True, help="包含 __pycache__ 等缓存文件")
@click.option("--plain", is_flag=True, help="使用纯文本模式输出")
@click.option("--export", "export_format", type=click.Choice(["json", "csv", "markdown"]), help="导出格式")
@click.option("--output", type=click.Path(path_type=Path), help="导出文件路径")
@click.version_option(version=__version__)
def main(
    env_path: Path | None,
    top: int | None,
    sort_by: str,
    min_size: str | None,
    include_cache: bool,
    plain: bool,
    export_format: str | None,
    output: Path | None,
) -> None:
    """分析 Python 环境中已安装包的磁盘占用大小。"""
    console = Console()
    try:
        min_size_bytes = parse_size(min_size) if min_size else None
        with console.status("[bold green]正在扫描包..."):
            analyzer = PackageAnalyzer(env_path=env_path, include_cache=include_cache)
            packages = analyzer.scan_packages()
        packages = analyzer.filter_and_sort(
            packages,
            sort_by=sort_by,
            top_n=top,
            min_size_bytes=min_size_bytes,
        )
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc

    if not packages:
        console.print("[yellow]未找到符合条件的包[/yellow]")
        return

    if plain:
        click.echo(PlainFormatter().format(packages))
    else:
        RichFormatter(console=console).format(packages)

    if export_format:
        output_path = output or Path(f"packages.{export_format}")
        try:
            FileExporter().export(packages, output_path, export_format)
        except OSError as exc:
            raise click.ClickException(f"导出失败: {exc}") from exc
        console.print(f"[green]已导出到[/green] {output_path}")
