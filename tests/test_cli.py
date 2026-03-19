from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

import pip_package_size.cli as cli_module
from pip_package_size.cli import main
from pip_package_size.core import PackageInfo


def _fake_packages() -> list[PackageInfo]:
    return [
        PackageInfo("numpy", "1.26.0", 50 * 1024 * 1024, Path("/tmp/numpy"), 10),
        PackageInfo("requests", "2.31.0", 1024 * 1024, Path("/tmp/requests"), 5),
    ]


def test_cli_plain_mode(monkeypatch) -> None:
    monkeypatch.setattr(cli_module.PackageAnalyzer, "scan_packages", lambda self: _fake_packages())
    monkeypatch.setattr(cli_module.PackageAnalyzer, "filter_and_sort", lambda self, packages, **kwargs: packages)

    result = CliRunner().invoke(main, ["--plain"])

    assert result.exit_code == 0
    assert "numpy" in result.output
    assert "requests" in result.output


def test_cli_help() -> None:
    result = CliRunner().invoke(main, ["--help"])

    assert result.exit_code == 0
    assert "--plain" in result.output
    assert "--top" in result.output
    assert "--export" in result.output


def test_cli_version() -> None:
    result = CliRunner().invoke(main, ["--version"])

    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_cli_export_json(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(cli_module.PackageAnalyzer, "scan_packages", lambda self: _fake_packages())
    monkeypatch.setattr(cli_module.PackageAnalyzer, "filter_and_sort", lambda self, packages, **kwargs: packages)
    output = tmp_path / "out.json"

    result = CliRunner().invoke(main, ["--plain", "--export", "json", "--output", str(output)])

    assert result.exit_code == 0
    assert output.exists()


def test_cli_export_error_is_reported(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(cli_module.PackageAnalyzer, "scan_packages", lambda self: _fake_packages())
    monkeypatch.setattr(
        cli_module.PackageAnalyzer,
        "filter_and_sort",
        lambda self, packages, **kwargs: packages,
    )

    def fail_export(self, packages, output_path, export_format):
        raise OSError("disk full")

    monkeypatch.setattr(cli_module.FileExporter, "export", fail_export)
    output = tmp_path / "out.json"

    result = CliRunner().invoke(
        main, ["--plain", "--export", "json", "--output", str(output)]
    )

    assert result.exit_code == 1
    assert "disk full" in result.output


def test_cli_sort_by_name(monkeypatch) -> None:
    monkeypatch.setattr(cli_module.PackageAnalyzer, "scan_packages", lambda self: list(reversed(_fake_packages())))

    def fake_filter(self, packages, **kwargs):
        return sorted(packages, key=lambda item: item.name.lower())

    monkeypatch.setattr(cli_module.PackageAnalyzer, "filter_and_sort", fake_filter)

    result = CliRunner().invoke(main, ["--plain", "--sort", "name"])

    assert result.exit_code == 0
    assert result.output.index("numpy") < result.output.index("requests")
