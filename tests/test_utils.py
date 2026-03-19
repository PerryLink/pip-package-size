import pytest

from pip_package_size.utils import format_size, parse_size


def test_format_size_bytes() -> None:
    assert format_size(500) == "500 B"
    assert format_size(0) == "0 B"


def test_format_size_kilobytes() -> None:
    assert format_size(1024) == "1.0 KB"
    assert format_size(1536) == "1.5 KB"


def test_format_size_megabytes() -> None:
    assert format_size(1024 * 1024) == "1.0 MB"
    assert format_size(5 * 1024 * 1024) == "5.0 MB"


def test_format_size_gigabytes() -> None:
    assert format_size(1024 * 1024 * 1024) == "1.0 GB"
    assert format_size(2 * 1024 * 1024 * 1024) == "2.0 GB"


def test_parse_size() -> None:
    assert parse_size("100") == 100
    assert parse_size("1KB") == 1024
    assert parse_size("1.5MB") == int(1.5 * 1024 * 1024)
    assert parse_size("2GB") == 2 * 1024 * 1024 * 1024


def test_parse_size_invalid() -> None:
    with pytest.raises(ValueError):
        parse_size("abc")
