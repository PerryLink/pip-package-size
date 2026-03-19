from pathlib import Path
from types import SimpleNamespace
import tempfile

import pytest

import pip_package_size.core as core_module
from pip_package_size.core import PackageAnalyzer, PackageInfo


def test_package_info_creation() -> None:
    package = PackageInfo(
        name="requests",
        version="2.31.0",
        size_bytes=1024,
        path=Path("/tmp/requests"),
        file_count=5,
    )
    assert package.name == "requests"
    assert package.version == "2.31.0"
    assert package.size_bytes == 1024
    assert package.file_count == 5


def test_package_info_size_human() -> None:
    package = PackageInfo(
        name="numpy",
        version="1.0.0",
        size_bytes=50 * 1024 * 1024,
        path=Path("/tmp/numpy"),
        file_count=10,
    )
    assert package.size_human == "50.0 MB"


def test_scan_directory() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "test.txt"
        test_file.write_text("Hello World", encoding="utf-8")

        analyzer = PackageAnalyzer()
        assert analyzer._scan_directory(Path(tmpdir), include_cache=False) == (11, 1)


def test_scan_directory_exclude_cache() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        normal_file = Path(tmpdir) / "normal.py"
        normal_file.write_text("print('hello')", encoding="utf-8")
        cache_dir = Path(tmpdir) / "__pycache__"
        cache_dir.mkdir()
        cache_file = cache_dir / "normal.cpython-38.pyc"
        cache_file.write_text("cached", encoding="utf-8")

        analyzer = PackageAnalyzer()
        assert analyzer._scan_directory(Path(tmpdir), include_cache=False) == (14, 1)


def test_is_cache_file() -> None:
    analyzer = PackageAnalyzer()
    assert analyzer._is_cache_file(Path("/tmp/__pycache__/a.pyc")) is True
    assert analyzer._is_cache_file(Path("/tmp/a.pyc")) is True
    assert analyzer._is_cache_file(Path("/tmp/a.pyo")) is True
    assert analyzer._is_cache_file(Path("/tmp/a.py")) is False


def test_get_site_packages_path_custom() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        env_path = Path(tmpdir)
        site_packages = env_path / "Lib" / "site-packages"
        site_packages.mkdir(parents=True)

        analyzer = PackageAnalyzer(env_path=env_path)
        assert analyzer.get_site_packages_path() == site_packages


def test_get_site_packages_path_invalid() -> None:
    analyzer = PackageAnalyzer(env_path=Path("/invalid/path"))
    with pytest.raises(ValueError, match="Invalid environment path"):
        analyzer.get_site_packages_path()


def test_get_site_packages_path_custom_other_python_version() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        env_path = Path(tmpdir)
        site_packages = env_path / "lib" / "python3.9" / "site-packages"
        site_packages.mkdir(parents=True)

        analyzer = PackageAnalyzer(env_path=env_path)
        assert analyzer.get_site_packages_path() == site_packages


def test_default_site_packages_paths_include_user_site(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    system_site = tmp_path / "system" / "site-packages"
    user_site = tmp_path / "user" / "site-packages"
    system_site.mkdir(parents=True)
    user_site.mkdir(parents=True)

    monkeypatch.setattr(core_module.site, "getsitepackages", lambda: [str(system_site)])
    monkeypatch.setattr(
        core_module.site, "getusersitepackages", lambda: str(user_site)
    )
    monkeypatch.setattr(core_module.site, "ENABLE_USER_SITE", True)
    monkeypatch.setattr(
        core_module.sysconfig, "get_paths", lambda: {"purelib": str(system_site)}
    )

    paths = PackageAnalyzer().get_site_packages_paths()

    assert paths == [system_site, user_site]


def test_scan_packages(monkeypatch: pytest.MonkeyPatch) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        site_packages = Path(tmpdir)
        alpha_dir = site_packages / "alpha"
        beta_dir = site_packages / "beta"
        alpha_dir.mkdir()
        beta_dir.mkdir()
        (alpha_dir / "a.py").write_text("a" * 10, encoding="utf-8")
        (beta_dir / "b.py").write_text("b" * 20, encoding="utf-8")

        fake_distributions = [
            SimpleNamespace(
                metadata={"Name": "alpha"},
                name="alpha",
                version="1.0.0",
                files=[Path("alpha/__init__.py")],
            ),
            SimpleNamespace(
                metadata={"Name": "beta"},
                name="beta",
                version="2.0.0",
                files=[Path("beta/__init__.py")],
            ),
        ]

        monkeypatch.setattr(core_module, "distributions", lambda path=None: fake_distributions)

        analyzer = PackageAnalyzer(env_path=site_packages.parent)
        monkeypatch.setattr(analyzer, "get_site_packages_path", lambda: site_packages)
        packages = analyzer.scan_packages()

        assert isinstance(packages, list)
        assert len(packages) == 2
        assert all(isinstance(package, PackageInfo) for package in packages)


def test_scan_packages_ignores_record_entries_outside_site_packages(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    site_packages = tmp_path / "site-packages"
    alpha_dir = site_packages / "alpha"
    alpha_dir.mkdir(parents=True)
    (alpha_dir / "a.py").write_text("a" * 10, encoding="utf-8")
    (tmp_path / "outside.py").write_text("x" * 100, encoding="utf-8")

    fake_dist = SimpleNamespace(
        metadata={"Name": "alpha"},
        name="alpha",
        version="1.0.0",
        files=[Path("alpha/__init__.py"), Path("../../../bin/alpha")],
    )
    monkeypatch.setattr(
        core_module, "distributions", lambda path=None: [fake_dist]
    )

    analyzer = PackageAnalyzer(env_path=tmp_path)
    monkeypatch.setattr(analyzer, "get_site_packages_path", lambda: site_packages)
    packages = analyzer.scan_packages()

    assert len(packages) == 1
    assert packages[0].size_bytes == 10


def test_scan_packages_includes_single_file_modules(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    site_packages = tmp_path / "site-packages"
    site_packages.mkdir()
    single_file = site_packages / "single.py"
    single_file.write_text("s" * 8, encoding="utf-8")

    fake_dist = SimpleNamespace(
        metadata={"Name": "single"},
        name="single",
        version="1.0.0",
        files=[Path("single.py")],
    )
    monkeypatch.setattr(
        core_module, "distributions", lambda path=None: [fake_dist]
    )

    analyzer = PackageAnalyzer(env_path=tmp_path)
    monkeypatch.setattr(analyzer, "get_site_packages_path", lambda: site_packages)
    packages = analyzer.scan_packages()

    assert len(packages) == 1
    assert packages[0].path == single_file
    assert packages[0].size_bytes == 8
    assert packages[0].file_count == 1


def test_scan_packages_attributes_shared_namespace_files(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    site_packages = tmp_path / "site-packages"
    namespace_dir = site_packages / "namespace"
    namespace_dir.mkdir(parents=True)
    (namespace_dir / "a.py").write_text("a" * 5, encoding="utf-8")
    (namespace_dir / "b.py").write_text("b" * 7, encoding="utf-8")

    fake_distributions = [
        SimpleNamespace(
            metadata={"Name": "alpha"},
            name="alpha",
            version="1.0.0",
            files=[Path("namespace/a.py")],
        ),
        SimpleNamespace(
            metadata={"Name": "beta"},
            name="beta",
            version="1.0.0",
            files=[Path("namespace/b.py")],
        ),
    ]
    monkeypatch.setattr(
        core_module, "distributions", lambda path=None: fake_distributions
    )

    analyzer = PackageAnalyzer(env_path=tmp_path)
    monkeypatch.setattr(analyzer, "get_site_packages_path", lambda: site_packages)
    packages = analyzer.scan_packages()

    assert {package.name: package.size_bytes for package in packages} == {
        "alpha": 5,
        "beta": 7,
    }


def test_scan_packages_prefers_package_root_over_metadata_root(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    site_packages = tmp_path / "site-packages"
    package_dir = site_packages / "alpha"
    metadata_dir = site_packages / "alpha-1.0.0.dist-info"
    package_dir.mkdir(parents=True)
    metadata_dir.mkdir()
    (package_dir / "__init__.py").write_text("a" * 4, encoding="utf-8")
    (metadata_dir / "RECORD").write_text("alpha/__init__.py\n", encoding="utf-8")

    fake_dist = SimpleNamespace(
        metadata={"Name": "alpha"},
        name="alpha",
        version="1.0.0",
        files=[
            Path("alpha-1.0.0.dist-info/RECORD"),
            Path("alpha/__init__.py"),
        ],
    )
    monkeypatch.setattr(
        core_module, "distributions", lambda path=None: [fake_dist]
    )

    analyzer = PackageAnalyzer(env_path=tmp_path)
    monkeypatch.setattr(analyzer, "get_site_packages_path", lambda: site_packages)
    packages = analyzer.scan_packages()

    assert packages[0].path == package_dir


def test_scan_packages_returns_raw_scan_order(monkeypatch: pytest.MonkeyPatch) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        site_packages = Path(tmpdir)
        small_dir = site_packages / "small"
        large_dir = site_packages / "large"
        small_dir.mkdir()
        large_dir.mkdir()
        (small_dir / "s.py").write_text("s" * 5, encoding="utf-8")
        (large_dir / "l.py").write_text("l" * 15, encoding="utf-8")

        fake_distributions = [
            SimpleNamespace(
                metadata={"Name": "small"},
                name="small",
                version="1.0.0",
                files=[Path("small/__init__.py")],
            ),
            SimpleNamespace(
                metadata={"Name": "large"},
                name="large",
                version="1.0.0",
                files=[Path("large/__init__.py")],
            ),
        ]

        monkeypatch.setattr(core_module, "distributions", lambda path=None: fake_distributions)

        analyzer = PackageAnalyzer(env_path=site_packages.parent)
        monkeypatch.setattr(analyzer, "get_site_packages_path", lambda: site_packages)
        packages = analyzer.scan_packages()

        assert [item.name for item in packages] == ["small", "large"]


def test_filter_and_sort() -> None:
    analyzer = PackageAnalyzer()
    packages = [
        PackageInfo("zeta", "1.0", 100, Path("/tmp/zeta"), 1),
        PackageInfo("alpha", "1.0", 300, Path("/tmp/alpha"), 1),
        PackageInfo("beta", "1.0", 200, Path("/tmp/beta"), 1),
    ]

    by_name = analyzer.filter_and_sort(packages, sort_by="name")
    assert [item.name for item in by_name] == ["alpha", "beta", "zeta"]

    top_two = analyzer.filter_and_sort(packages, top_n=2)
    assert [item.name for item in top_two] == ["alpha", "beta"]

    filtered = analyzer.filter_and_sort(packages, min_size_bytes=201)
    assert [item.name for item in filtered] == ["alpha"]
