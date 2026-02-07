from __future__ import annotations

import csv
import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .core import PackageInfo


def package_to_dict(package: PackageInfo) -> dict[str, str | int]:
    return {
        "name": package.name,
        "version": package.version,
        "size_bytes": package.size_bytes,
        "size_human": package.size_human,
        "file_count": package.file_count,
        "path": str(package.path),
    }


class PlainFormatter:
    def format(self, packages: list[PackageInfo]) -> str:
        lines = [f"{'包名':<30} {'版本':<15} {'大小':>12}", "-" * 61]
        for package in packages:
            lines.append(
                f"{package.name:<30} {package.version:<15} {package.size_human:>12}"
            )
        lines.append(f"\n总计: {len(packages)} 个包")
        return "\n".join(lines)


class RichFormatter:
    def __init__(self, console: Console | None = None):
        self.console = console or Console()

    def _build_bar(self, current: int, maximum: int, width: int = 20) -> str:
        if maximum <= 0:
            return ""
        length = max(1, int(current / maximum * width)) if current > 0 else 0
        return "█" * length

    def format(self, packages: list[PackageInfo]) -> None:
        if not packages:
            self.console.print("[yellow]未找到任何已安装的包[/yellow]")
            return

        table = Table(title="📦 已安装 Python 包体积分析")
        table.add_column("包名", style="cyan", no_wrap=True)
        table.add_column("版本", style="magenta")
        table.add_column("大小", justify="right", style="green")
        table.add_column("占用", justify="left")

        max_size = max(package.size_bytes for package in packages)
        for package in packages:
            table.add_row(
                package.name,
                package.version,
                package.size_human,
                f"[green]{self._build_bar(package.size_bytes, max_size)}[/green]",
            )

        self.console.print(table)
        self.console.print(f"\n[bold]总计:[/bold] {len(packages)} 个包")


class FileExporter:
    def export(self, packages: list[PackageInfo], output_path: Path, export_format: str) -> None:
        if export_format == "json":
            self.export_json(packages, output_path)
        elif export_format == "csv":
            self.export_csv(packages, output_path)
        else:
            self.export_markdown(packages, output_path)

    def export_json(self, packages: list[PackageInfo], output_path: Path) -> None:
        data = [package_to_dict(package) for package in packages]
        output_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def export_csv(self, packages: list[PackageInfo], output_path: Path) -> None:
        rows = [package_to_dict(package) for package in packages]
        with output_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["name", "version", "size_bytes", "size_human", "file_count", "path"],
            )
            writer.writeheader()
            writer.writerows(rows)

    def export_markdown(self, packages: list[PackageInfo], output_path: Path) -> None:
        lines = [
            "# Python 包大小分析报告",
            "",
            "| 包名 | 版本 | 大小 | 文件数 |",
            "|---|---|---:|---:|",
        ]
        for package in packages:
            row = package_to_dict(package)
            lines.append(
                f"| {row['name']} | {row['version']} | {row['size_human']} | {row['file_count']} |"
            )
        lines.append("")
        lines.append(f"**总计:** {len(packages)} 个包")
        output_path.write_text("\n".join(lines), encoding="utf-8")
