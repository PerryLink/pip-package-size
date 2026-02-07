from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import distributions
from pathlib import Path
from typing import Optional
import site
import sysconfig

from .utils import format_size, is_cache_path


@dataclass
class PackageInfo:
    name: str
    version: str
    size_bytes: int
    path: Path
    file_count: int

    @property
    def size_human(self) -> str:
        return format_size(self.size_bytes)


class PackageAnalyzer:
    def __init__(self, env_path: Optional[Path] = None, include_cache: bool = False):
        self.env_path = env_path
        self.include_cache = include_cache

    @staticmethod
    def _dedupe_paths(paths: list[Path]) -> list[Path]:
        unique: list[Path] = []
        seen: set[Path] = set()
        for path in paths:
            if path in seen:
                continue
            seen.add(path)
            unique.append(path)
        return unique

    def _default_site_packages_paths(self) -> list[Path]:
        candidates: list[Path] = []
        get_site_packages = getattr(site, "getsitepackages", None)
        if get_site_packages is not None:
            for candidate in get_site_packages():
                path = Path(candidate)
                if path.name in {"site-packages", "dist-packages"}:
                    candidates.append(path)

        if getattr(site, "ENABLE_USER_SITE", False):
            user_site = site.getusersitepackages()
            if user_site:
                candidates.append(Path(user_site))

        purelib = sysconfig.get_paths().get("purelib")
        if purelib:
            candidates.append(Path(purelib))

        return [
            path
            for path in self._dedupe_paths(candidates)
            if path.exists() and path.is_dir()
        ]

    def get_site_packages_paths(self) -> list[Path]:
        if self.env_path:
            return [self.get_site_packages_path()]

        paths = self._default_site_packages_paths()
        if paths:
            return paths
        raise RuntimeError("Cannot locate site-packages directory")

    def get_site_packages_path(self) -> Path:
        if self.env_path:
            python_version = sysconfig.get_python_version()
            candidates = [
                self.env_path / "Lib" / "site-packages",
                self.env_path / "lib" / f"python{python_version}" / "site-packages",
                self.env_path / "lib64" / f"python{python_version}" / "site-packages",
            ]
            candidates.extend(sorted(self.env_path.glob("lib/python*/site-packages")))
            candidates.extend(sorted(self.env_path.glob("lib64/python*/site-packages")))
            for candidate in self._dedupe_paths(candidates):
                if candidate.exists() and candidate.is_dir():
                    return candidate
            raise ValueError(f"Invalid environment path: {self.env_path}")

        paths = self._default_site_packages_paths()
        if paths:
            return paths[0]

        raise RuntimeError("Cannot locate site-packages directory")

    def _is_cache_file(self, path: Path) -> bool:
        return is_cache_path(path)

    def _scan_directory(self, directory: Path, include_cache: bool) -> tuple[int, int]:
        total_size = 0
        file_count = 0
        try:
            for path in directory.rglob("*"):
                if not path.is_file():
                    continue
                if not include_cache and is_cache_path(path):
                    continue
                try:
                    total_size += path.stat().st_size
                    file_count += 1
                except OSError:
                    continue
        except OSError:
            return 0, 0
        return total_size, file_count

    def _scan_root(self, root: Path, include_cache: bool) -> tuple[int, int]:
        if root.is_dir():
            return self._scan_directory(root, include_cache)
        if not root.is_file():
            return 0, 0
        if not include_cache and is_cache_path(root):
            return 0, 0
        try:
            return root.stat().st_size, 1
        except OSError:
            return 0, 0

    def _scan_distribution_files(
        self, site_packages: Path, files: list[Path]
    ) -> tuple[int, int]:
        total_size = 0
        file_count = 0
        for file in files:
            if not file.parts or file.is_absolute() or ".." in file.parts:
                continue
            path = site_packages.joinpath(*file.parts)
            if not self.include_cache and is_cache_path(path):
                continue
            try:
                if path.is_file():
                    total_size += path.stat().st_size
                    file_count += 1
            except OSError:
                continue
        return total_size, file_count

    @staticmethod
    def _main_path_key(path: Path) -> tuple[int, int, str]:
        is_metadata = path.name.endswith((".dist-info", ".egg-info"))
        return (len(path.parts), int(is_metadata), path.name.lower())

    def scan_packages(self) -> list[PackageInfo]:
        package_map: dict[str, PackageInfo] = {}
        scanned_roots: dict[Path, tuple[int, int]] = {}
        entries = []
        root_counts: dict[Path, int] = {}

        for site_packages in self.get_site_packages_paths():
            for dist in distributions(path=[str(site_packages)]):
                if not dist.files:
                    continue

                roots: dict[Path, None] = {}
                for file in dist.files:
                    if not file.parts:
                        continue
                    if file.is_absolute() or ".." in file.parts:
                        continue
                    root = site_packages / file.parts[0]
                    if root.is_dir() or root.is_file():
                        roots[root] = None

                if not roots:
                    continue

                for root in roots:
                    root_counts[root] = root_counts.get(root, 0) + 1
                entries.append((site_packages, dist, roots))

        for site_packages, dist, roots in entries:
            name = (
                dist.metadata.get("Name")
                or getattr(dist, "name", None)
                or "unknown"
            )
            version = getattr(dist, "version", None) or "unknown"
            root_paths = list(roots.keys())

            if any(root_counts[root] > 1 for root in root_paths):
                total_size, file_count = self._scan_distribution_files(
                    site_packages, dist.files
                )
            else:
                total_size = 0
                file_count = 0
                for root in root_paths:
                    size_and_count = scanned_roots.get(root)
                    if size_and_count is None:
                        size_and_count = self._scan_root(root, self.include_cache)
                        scanned_roots[root] = size_and_count
                    total_size += size_and_count[0]
                    file_count += size_and_count[1]

            main_path = min(root_paths, key=self._main_path_key)
            package_map[name] = PackageInfo(
                name=name,
                version=version,
                size_bytes=total_size,
                path=main_path,
                file_count=file_count,
            )

        return list(package_map.values())

    def filter_and_sort(
        self,
        packages: list[PackageInfo],
        sort_by: str = "size",
        top_n: Optional[int] = None,
        min_size_bytes: Optional[int] = None,
    ) -> list[PackageInfo]:
        result = packages.copy()

        if min_size_bytes is not None:
            result = [package for package in result if package.size_bytes >= min_size_bytes]

        if sort_by == "name":
            result.sort(key=lambda item: item.name.lower())
        else:
            result.sort(key=lambda item: item.size_bytes, reverse=True)

        if top_n is not None and top_n > 0:
            result = result[:top_n]

        return result
