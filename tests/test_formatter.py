import json
from pathlib import Path

from rich.console import Console

from pip_package_size.core import PackageInfo
from pip_package_size.formatter import FileExporter, PlainFormatter, RichFormatter


def test_plain_formatter() -> None:
    packages = [
        PackageInfo("requests", "2.31.0", 1024 * 1024, Path("/tmp/requests"), 5),
        PackageInfo("numpy", "1.24.0", 50 * 1024 * 1024, Path("/tmp/numpy"), 10),
    ]

    output = PlainFormatter().format(packages)

    assert "requests" in output
    assert "numpy" in output
    assert "1.0 MB" in output
    assert "50.0 MB" in output


def test_rich_formatter() -> None:
    packages = [
        PackageInfo("requests", "2.31.0", 1024 * 1024, Path("/tmp/requests"), 5),
    ]
    console = Console(record=True)

    formatter = RichFormatter(console=console)
    formatter.format(packages)

    rendered = console.export_text()
    assert "requests" in rendered
    assert "2.31.0" in rendered
    assert "1.0 MB" in rendered


def test_export_json(tmp_path: Path) -> None:
    packages = [
        PackageInfo("requests", "2.31.0", 1024 * 1024, Path("/tmp/requests"), 5),
    ]
    output = tmp_path / "packages.json"

    FileExporter().export_json(packages, output)

    data = json.loads(output.read_text(encoding="utf-8"))
    assert data[0]["name"] == "requests"
    assert data[0]["size_human"] == "1.0 MB"


def test_export_csv(tmp_path: Path) -> None:
    packages = [
        PackageInfo("requests", "2.31.0", 1024 * 1024, Path("/tmp/requests"), 5),
    ]
    output = tmp_path / "packages.csv"

    FileExporter().export_csv(packages, output)

    content = output.read_text(encoding="utf-8")
    assert "requests" in content
    assert "size_bytes" in content


def test_export_markdown(tmp_path: Path) -> None:
    packages = [
        PackageInfo("requests", "2.31.0", 1024 * 1024, Path("/tmp/requests"), 5),
    ]
    output = tmp_path / "packages.md"

    FileExporter().export_markdown(packages, output)

    content = output.read_text(encoding="utf-8")
    assert "# Python 包大小分析报告" in content
    assert "requests" in content
    assert "1.0 MB" in content
