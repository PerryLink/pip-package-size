# pip-package-size MVP 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个 Python CLI 工具，用于分析和可视化已安装包的磁盘占用大小

**Architecture:** 采用分层架构：CLI 层（click）处理用户输入，Core 层负责包扫描和分析，Formatter 层负责输出格式化（rich）。使用 Poetry 管理依赖和打包。

**Tech Stack:** Python 3.8+, click, rich, importlib.metadata, pathlib, pytest

---

## Milestone 1: 基础框架搭建

### Task 1: 项目初始化和配置

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `src/pip_package_size/__init__.py`

**Step 1: 创建 pyproject.toml**

```toml
[tool.poetry]
name = "pip-package-size"
version = "0.1.0"
description = "分析 Python 环境中已安装包的磁盘占用大小"
authors = ["PerryLink <novelnexusai@outlook.com>"]
license = "MIT"
readme = "README.md"
packages = [{include = "pip_package_size", from = "src"}]

[tool.poetry.dependencies]
python = "^3.8"
click = "^8.1.0"
rich = "^13.0.0"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
pytest-cov = "^4.1.0"
black = "^23.0.0"
ruff = "^0.1.0"

[tool.poetry.scripts]
pip-package-size = "pip_package_size.cli:main"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

**Step 2: 创建 .gitignore**

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
ENV/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Testing
.pytest_cache/
.coverage
htmlcov/

# Poetry
poetry.lock
```

**Step 3: 创建包初始化文件**

```python
"""pip-package-size - 分析 Python 包的磁盘占用大小"""

__version__ = "0.1.0"
```

**Step 4: 初始化 Poetry 项目**

Run: `poetry install`
Expected: 依赖安装成功，创建虚拟环境

**Step 5: 验证项目结构**

Run: `ls -la`
Expected: 看到 pyproject.toml, .gitignore, src/ 目录

**Step 6: 初始化 Git 仓库并提交**

```bash
git init
git add .
git commit -m "chore: 初始化项目结构和配置"
```

---

### Task 2: 工具函数模块

**Files:**
- Create: `src/pip_package_size/utils.py`
- Create: `tests/test_utils.py`

**Step 1: 编写大小格式化测试**

```python
# tests/test_utils.py
import pytest
from pip_package_size.utils import format_size


def test_format_size_bytes():
    """测试字节格式化"""
    assert format_size(500) == "500 B"
    assert format_size(0) == "0 B"


def test_format_size_kilobytes():
    """测试 KB 格式化"""
    assert format_size(1024) == "1.0 KB"
    assert format_size(1536) == "1.5 KB"


def test_format_size_megabytes():
    """测试 MB 格式化"""
    assert format_size(1048576) == "1.0 MB"
    assert format_size(5242880) == "5.0 MB"


def test_format_size_gigabytes():
    """测试 GB 格式化"""
    assert format_size(1073741824) == "1.0 GB"
    assert format_size(2147483648) == "2.0 GB"
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_utils.py -v`
Expected: FAIL - ModuleNotFoundError: No module named 'pip_package_size.utils'

**Step 3: 实现 format_size 函数**

```python
# src/pip_package_size/utils.py
"""工具函数模块"""


def format_size(size_bytes: int) -> str:
    """
    将字节数转换为人类可读的格式

    Args:
        size_bytes: 字节数

    Returns:
        格式化后的字符串（如 "1.5 MB"）
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.1f} MB"
    else:
        return f"{size_bytes / (1024 ** 3):.1f} GB"
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_utils.py -v`
Expected: PASS - 所有测试通过

**Step 5: 提交代码**

```bash
git add src/pip_package_size/utils.py tests/test_utils.py
git commit -m "feat: 添加文件大小格式化工具函数"
```

---

### Task 3: 核心数据结构

**Files:**
- Create: `src/pip_package_size/core.py`
- Create: `tests/test_core.py`

**Step 1: 编写 PackageInfo 数据类测试**

```python
# tests/test_core.py
from pathlib import Path
from pip_package_size.core import PackageInfo


def test_package_info_creation():
    """测试 PackageInfo 创建"""
    pkg = PackageInfo(
        name="requests",
        version="2.31.0",
        size_bytes=1048576,
        path=Path("/path/to/requests"),
        file_count=50
    )
    assert pkg.name == "requests"
    assert pkg.version == "2.31.0"
    assert pkg.size_bytes == 1048576
    assert pkg.file_count == 50


def test_package_info_size_human():
    """测试人类可读大小属性"""
    pkg = PackageInfo(
        name="numpy",
        version="1.24.0",
        size_bytes=52428800,  # 50 MB
        path=Path("/path/to/numpy"),
        file_count=100
    )
    assert pkg.size_human == "50.0 MB"
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_core.py::test_package_info_creation -v`
Expected: FAIL - ImportError: cannot import name 'PackageInfo'

**Step 3: 实现 PackageInfo 数据类**

```python
# src/pip_package_size/core.py
"""核心分析逻辑模块"""

from dataclasses import dataclass
from pathlib import Path
from .utils import format_size


@dataclass
class PackageInfo:
    """包信息数据类"""
    name: str              # 包名
    version: str           # 版本号
    size_bytes: int        # 字节数
    path: Path             # 包路径
    file_count: int        # 文件数量

    @property
    def size_human(self) -> str:
        """人类可读的大小格式"""
        return format_size(self.size_bytes)
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_core.py -v`
Expected: PASS - 所有测试通过

**Step 5: 提交代码**

```bash
git add src/pip_package_size/core.py tests/test_core.py
git commit -m "feat: 添加 PackageInfo 数据类"
```

---

### Task 4: 包扫描和分析器

**Files:**
- Modify: `src/pip_package_size/core.py`
- Modify: `tests/test_core.py`

**Step 1: 编写 PackageAnalyzer 测试**

```python
# tests/test_core.py (追加)
import tempfile
import os
from pip_package_size.core import PackageAnalyzer


def test_calculate_directory_size():
    """测试目录大小计算"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建测试文件
        test_file = Path(tmpdir) / "test.txt"
        test_file.write_text("Hello World")  # 11 bytes

        analyzer = PackageAnalyzer()
        size = analyzer._calculate_directory_size(Path(tmpdir), include_cache=False)
        assert size == 11


def test_calculate_directory_size_exclude_cache():
    """测试排除缓存文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建普通文件
        normal_file = Path(tmpdir) / "normal.py"
        normal_file.write_text("print('hello')")  # 15 bytes

        # 创建缓存目录和文件
        cache_dir = Path(tmpdir) / "__pycache__"
        cache_dir.mkdir()
        cache_file = cache_dir / "normal.cpython-38.pyc"
        cache_file.write_text("cached")  # 6 bytes

        analyzer = PackageAnalyzer()
        size = analyzer._calculate_directory_size(Path(tmpdir), include_cache=False)
        assert size == 15  # 只计算普通文件


def test_is_cache_file():
    """测试缓存文件识别"""
    analyzer = PackageAnalyzer()
    assert analyzer._is_cache_file(Path("/path/__pycache__/file.pyc")) is True
    assert analyzer._is_cache_file(Path("/path/module.pyc")) is True
    assert analyzer._is_cache_file(Path("/path/module.pyo")) is True
    assert analyzer._is_cache_file(Path("/path/module.py")) is False
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_core.py::test_calculate_directory_size -v`
Expected: FAIL - AttributeError

**Step 3: 实现 PackageAnalyzer 基础方法**

```python
# src/pip_package_size/core.py (追加到文件末尾)
from typing import List, Optional


class PackageAnalyzer:
    """包分析器"""

    def __init__(self, env_path: Optional[Path] = None, include_cache: bool = False):
        self.env_path = env_path
        self.include_cache = include_cache

    def _is_cache_file(self, path: Path) -> bool:
        """判断是否为缓存文件"""
        return (
            "__pycache__" in path.parts or
            path.suffix == ".pyc" or
            path.suffix == ".pyo"
        )

    def _calculate_directory_size(self, directory: Path, include_cache: bool) -> int:
        """递归计算目录大小"""
        total_size = 0
        try:
            for item in directory.rglob("*"):
                if item.is_file():
                    if not include_cache and self._is_cache_file(item):
                        continue
                    try:
                        total_size += item.stat().st_size
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        return total_size
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_core.py -v`
Expected: PASS

**Step 5: 提交代码**

```bash
git add src/pip_package_size/core.py tests/test_core.py
git commit -m "feat: 添加包大小计算功能"
```

---

### Task 5: site-packages 路径检测

**Files:**
- Modify: `src/pip_package_size/core.py`
- Modify: `tests/test_core.py`

**Step 1: 编写路径检测测试**

```python
# tests/test_core.py (追加)
import site


def test_get_site_packages_path_default():
    """测试获取默认 site-packages 路径"""
    analyzer = PackageAnalyzer()
    path = analyzer.get_site_packages_path()
    assert path.exists()
    assert path.name == "site-packages"


def test_get_site_packages_path_custom():
    """测试自定义环境路径"""
    with tempfile.TemporaryDirectory() as tmpdir:
        env_path = Path(tmpdir)
        site_packages = env_path / "Lib" / "site-packages"
        site_packages.mkdir(parents=True)

        analyzer = PackageAnalyzer(env_path=env_path)
        path = analyzer.get_site_packages_path()
        assert path == site_packages


def test_get_site_packages_path_invalid():
    """测试无效路径"""
    analyzer = PackageAnalyzer(env_path=Path("/invalid/path"))
    with pytest.raises(ValueError, match="Invalid environment path"):
        analyzer.get_site_packages_path()
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_core.py::test_get_site_packages_path_default -v`
Expected: FAIL - AttributeError

**Step 3: 实现路径检测方法**

```python
# src/pip_package_size/core.py (在 PackageAnalyzer 类中追加)
import site


    def get_site_packages_path(self) -> Path:
        """获取 site-packages 目录路径"""
        if self.env_path:
            site_packages = self.env_path / "Lib" / "site-packages"
            if site_packages.exists():
                return site_packages
            site_packages = self.env_path / "lib" / "python3.8" / "site-packages"
            if site_packages.exists():
                return site_packages
            raise ValueError(f"Invalid environment path: {self.env_path}")

        site_packages_list = site.getsitepackages()
        if site_packages_list:
            return Path(site_packages_list[0])

        raise RuntimeError("Cannot locate site-packages directory")
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_core.py -v`
Expected: PASS

**Step 5: 提交代码**

```bash
git add src/pip_package_size/core.py tests/test_core.py
git commit -m "feat: 添加 site-packages 路径检测"
```

---

### Task 6: 包扫描功能

**Files:**
- Modify: `src/pip_package_size/core.py`
- Modify: `tests/test_core.py`

**Step 1: 编写包扫描测试**

```python
# tests/test_core.py (追加)
from importlib.metadata import distributions


def test_scan_packages():
    """测试包扫描功能"""
    analyzer = PackageAnalyzer()
    packages = analyzer.scan_packages()

    assert isinstance(packages, list)
    assert len(packages) > 0

    for pkg in packages:
        assert isinstance(pkg, PackageInfo)
        assert pkg.name
        assert pkg.version
        assert pkg.size_bytes >= 0


def test_scan_packages_sorted_by_size():
    """测试包按大小降序排列"""
    analyzer = PackageAnalyzer()
    packages = analyzer.scan_packages()

    for i in range(len(packages) - 1):
        assert packages[i].size_bytes >= packages[i + 1].size_bytes
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_core.py::test_scan_packages -v`
Expected: FAIL - AttributeError

**Step 3: 实现包扫描方法**

```python
# src/pip_package_size/core.py (在 PackageAnalyzer 类中追加)
from importlib.metadata import distributions


    def scan_packages(self) -> List[PackageInfo]:
        """扫描所有已安装的包"""
        packages = []
        site_packages = self.get_site_packages_path()

        for dist in distributions():
            try:
                name = dist.metadata["Name"]
                version = dist.metadata["Version"]

                if dist.files:
                    package_paths = set()
                    for file in dist.files:
                        package_path = site_packages / file.parts[0]
                        if package_path.exists() and package_path.is_dir():
                            package_paths.add(package_path)

                    total_size = 0
                    file_count = 0
                    for package_path in package_paths:
                        total_size += self._calculate_directory_size(
                            package_path,
                            self.include_cache
                        )
                        file_count += sum(1 for _ in package_path.rglob("*") if _.is_file())

                    main_path = list(package_paths)[0] if package_paths else site_packages

                    packages.append(PackageInfo(
                        name=name,
                        version=version,
                        size_bytes=total_size,
                        path=main_path,
                        file_count=file_count
                    ))
            except (KeyError, AttributeError, OSError):
                continue

        packages.sort(key=lambda p: p.size_bytes, reverse=True)
        return packages
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_core.py -v`
Expected: PASS

**Step 5: 提交代码**

```bash
git add src/pip_package_size/core.py tests/test_core.py
git commit -m "feat: 添加包扫描功能"
```

---

### Task 7: 基础 CLI 实现

**Files:**
- Create: `src/pip_package_size/cli.py`
- Create: `src/pip_package_size/__main__.py`

**Step 1: 编写 CLI 基础代码**

```python
# src/pip_package_size/cli.py
"""CLI 命令行接口"""

import click
from .core import PackageAnalyzer


@click.command()
@click.version_option()
def main():
    """分析 Python 环境中已安装包的磁盘占用大小"""
    try:
        analyzer = PackageAnalyzer()
        packages = analyzer.scan_packages()

        if not packages:
            click.echo("未找到任何已安装的包")
            return

        # 简单的纯文本输出
        click.echo(f"\n{'包名':<30} {'版本':<15} {'大小':>15}")
        click.echo("-" * 60)

        for pkg in packages:
            click.echo(f"{pkg.name:<30} {pkg.version:<15} {pkg.size_human:>15}")

        click.echo(f"\n总计: {len(packages)} 个包")

    except Exception as e:
        click.echo(f"错误: {e}", err=True)
        raise click.Abort()


if __name__ == "__main__":
    main()
```

**Step 2: 创建入口点**

```python
# src/pip_package_size/__main__.py
"""包入口点，支持 python -m pip_package_size"""

from .cli import main

if __name__ == "__main__":
    main()
```

**Step 3: 手动测试 CLI**

Run: `poetry run pip-package-size`
Expected: 显示当前环境所有包的列表，按大小降序排列

**Step 4: 验证 python -m 方式**

Run: `poetry run python -m pip_package_size`
Expected: 同样显示包列表

**Step 5: 提交代码**

```bash
git add src/pip_package_size/cli.py src/pip_package_size/__main__.py
git commit -m "feat: 添加基础 CLI 命令"
```

---

## Milestone 2: Rich 美化输出

### Task 8: 格式化器基础架构

**Files:**
- Create: `src/pip_package_size/formatter.py`
- Create: `tests/test_formatter.py`

**Step 1: 编写格式化器测试**

```python
# tests/test_formatter.py
from pathlib import Path
from pip_package_size.core import PackageInfo
from pip_package_size.formatter import PlainFormatter, RichFormatter


def test_plain_formatter():
    """测试纯文本格式化器"""
    packages = [
        PackageInfo("requests", "2.31.0", 1048576, Path("/path"), 50),
        PackageInfo("numpy", "1.24.0", 52428800, Path("/path"), 100),
    ]

    formatter = PlainFormatter()
    output = formatter.format(packages)

    assert "requests" in output
    assert "numpy" in output
    assert "2.31.0" in output
    assert "1.0 MB" in output
    assert "50.0 MB" in output


def test_rich_formatter():
    """测试 Rich 格式化器"""
    packages = [
        PackageInfo("requests", "2.31.0", 1048576, Path("/path"), 50),
    ]

    formatter = RichFormatter()
    # Rich 格式化器不返回字符串，而是直接打印
    # 这里只测试不抛出异常
    try:
        formatter.format(packages)
    except Exception as e:
        pytest.fail(f"RichFormatter raised exception: {e}")
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_formatter.py -v`
Expected: FAIL - ModuleNotFoundError

**Step 3: 实现格式化器**

```python
# src/pip_package_size/formatter.py
"""输出格式化器模块"""

from abc import ABC, abstractmethod
from typing import List
from rich.console import Console
from rich.table import Table
from .core import PackageInfo


class BaseFormatter(ABC):
    """格式化器基类"""

    @abstractmethod
    def format(self, packages: List[PackageInfo]) -> None:
        """格式化包列表"""
        pass


class PlainFormatter(BaseFormatter):
    """纯文本格式化器"""

    def format(self, packages: List[PackageInfo]) -> str:
        """格式化为纯文本"""
        lines = []
        lines.append(f"\n{'包名':<30} {'版本':<15} {'大小':>15}")
        lines.append("-" * 60)

        for pkg in packages:
            lines.append(f"{pkg.name:<30} {pkg.version:<15} {pkg.size_human:>15}")

        lines.append(f"\n总计: {len(packages)} 个包")
        return "\n".join(lines)


class RichFormatter(BaseFormatter):
    """Rich 彩色格式化器"""

    def __init__(self):
        self.console = Console()

    def format(self, packages: List[PackageInfo]) -> None:
        """使用 rich 输出彩色表格"""
        table = Table(title="📦 已安装的 Python 包（按大小排序）")

        table.add_column("包名", style="cyan", no_wrap=True)
        table.add_column("版本", style="magenta")
        table.add_column("大小", justify="right", style="green")
        table.add_column("占用", justify="left")

        if not packages:
            self.console.print("[yellow]未找到任何已安装的包[/yellow]")
            return

        max_size = packages[0].size_bytes if packages else 1

        for pkg in packages:
            # 计算相对比例
            ratio = pkg.size_bytes / max_size if max_size > 0 else 0
            bar_length = int(ratio * 20)
            bar = "█" * bar_length

            table.add_row(
                pkg.name,
                pkg.version,
                pkg.size_human,
                f"[green]{bar}[/green]"
            )

        self.console.print(table)
        self.console.print(f"\n[bold]总计:[/bold] {len(packages)} 个包")
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_formatter.py -v`
Expected: PASS

**Step 5: 提交代码**

```bash
git add src/pip_package_size/formatter.py tests/test_formatter.py
git commit -m "feat: 添加格式化器基础架构"
```

---

### Task 9: 集成 Rich 输出到 CLI

**Files:**
- Modify: `src/pip_package_size/cli.py`

**Step 1: 更新 CLI 使用 Rich 格式化器**

```python
# src/pip_package_size/cli.py (完全替换)
"""CLI 命令行接口"""

import click
from rich.console import Console
from .core import PackageAnalyzer
from .formatter import RichFormatter, PlainFormatter


@click.command()
@click.option(
    "--plain",
    is_flag=True,
    help="使用纯文本模式输出（不使用彩色）"
)
@click.version_option()
def main(plain):
    """分析 Python 环境中已安装包的磁盘占用大小"""
    console = Console()

    try:
        with console.status("[bold green]正在扫描包..."):
            analyzer = PackageAnalyzer()
            packages = analyzer.scan_packages()

        if not packages:
            console.print("[yellow]未找到任何已安装的包[/yellow]")
            return

        # 选择格式化器
        if plain:
            formatter = PlainFormatter()
            output = formatter.format(packages)
            click.echo(output)
        else:
            formatter = RichFormatter()
            formatter.format(packages)

    except Exception as e:
        console.print(f"[bold red]错误:[/bold red] {e}")
        raise click.Abort()


if __name__ == "__main__":
    main()
```

**Step 2: 手动测试默认输出**

Run: `poetry run pip-package-size`
Expected: 显示彩色表格和柱状图

**Step 3: 手动测试纯文本模式**

Run: `poetry run pip-package-size --plain`
Expected: 显示纯文本输出

**Step 4: 测试帮助信息**

Run: `poetry run pip-package-size --help`
Expected: 显示帮助信息，包含 --plain 选项

**Step 5: 提交代码**

```bash
git add src/pip_package_size/cli.py
git commit -m "feat: 集成 Rich 彩色输出和柱状图"
```

---

## Milestone 3: 高级过滤和排序

### Task 10: 添加过滤和排序参数

**Files:**
- Modify: `src/pip_package_size/cli.py`
- Modify: `src/pip_package_size/core.py`
- Modify: `tests/test_core.py`

**Step 1: 编写过滤和排序测试**

```python
# tests/test_core.py (追加)


def test_filter_and_sort_by_size():
    """测试按大小排序"""
    packages = [
        PackageInfo("small", "1.0", 100, Path("/path"), 1),
        PackageInfo("large", "1.0", 1000, Path("/path"), 1),
        PackageInfo("medium", "1.0", 500, Path("/path"), 1),
    ]

    analyzer = PackageAnalyzer()
    result = analyzer.filter_and_sort(packages, sort_by="size")

    assert result[0].name == "large"
    assert result[1].name == "medium"
    assert result[2].name == "small"


def test_filter_and_sort_by_name():
    """测试按名称排序"""
    packages = [
        PackageInfo("zebra", "1.0", 100, Path("/path"), 1),
        PackageInfo("apple", "1.0", 100, Path("/path"), 1),
        PackageInfo("banana", "1.0", 100, Path("/path"), 1),
    ]

    analyzer = PackageAnalyzer()
    result = analyzer.filter_and_sort(packages, sort_by="name")

    assert result[0].name == "apple"
    assert result[1].name == "banana"
    assert result[2].name == "zebra"


def test_filter_top_n():
    """测试只返回前 N 个"""
    packages = [
        PackageInfo(f"pkg{i}", "1.0", 1000 - i * 100, Path("/path"), 1)
        for i in range(10)
    ]

    analyzer = PackageAnalyzer()
    result = analyzer.filter_and_sort(packages, top_n=3)

    assert len(result) == 3
    assert result[0].name == "pkg0"


def test_filter_min_size():
    """测试最小大小过滤"""
    packages = [
        PackageInfo("small", "1.0", 100, Path("/path"), 1),
        PackageInfo("large", "1.0", 10000000, Path("/path"), 1),  # 10 MB
    ]

    analyzer = PackageAnalyzer()
    result = analyzer.filter_and_sort(packages, min_size_bytes=1000000)  # 1 MB

    assert len(result) == 1
    assert result[0].name == "large"
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_core.py::test_filter_and_sort_by_size -v`
Expected: FAIL - AttributeError

**Step 3: 实现过滤和排序方法**

```python
# src/pip_package_size/core.py (在 PackageAnalyzer 类中追加)


    def filter_and_sort(
        self,
        packages: List[PackageInfo],
        sort_by: str = "size",
        top_n: Optional[int] = None,
        min_size_bytes: Optional[int] = None
    ) -> List[PackageInfo]:
        """
        过滤和排序包列表

        Args:
            packages: 包列表
            sort_by: 排序方式 ("size" 或 "name")
            top_n: 只返回前 N 个
            min_size_bytes: 最小大小（字节）

        Returns:
            过滤和排序后的包列表
        """
        result = packages.copy()

        # 过滤最小大小
        if min_size_bytes is not None:
            result = [pkg for pkg in result if pkg.size_bytes >= min_size_bytes]

        # 排序
        if sort_by == "name":
            result.sort(key=lambda p: p.name.lower())
        else:  # 默认按大小
            result.sort(key=lambda p: p.size_bytes, reverse=True)

        # 限制数量
        if top_n is not None and top_n > 0:
            result = result[:top_n]

        return result
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_core.py -v`
Expected: PASS

**Step 5: 提交代码**

```bash
git add src/pip_package_size/core.py tests/test_core.py
git commit -m "feat: 添加过滤和排序功能"
```

---

### Task 11: 添加 CLI 高级参数

**Files:**
- Modify: `src/pip_package_size/cli.py`
- Modify: `src/pip_package_size/utils.py`

**Step 1: 添加大小解析工具函数**

```python
# src/pip_package_size/utils.py (追加)


def parse_size(size_str: str) -> int:
    """
    解析大小字符串为字节数

    Args:
        size_str: 大小字符串（如 "10MB", "1.5GB"）

    Returns:
        字节数

    Examples:
        >>> parse_size("10MB")
        10485760
        >>> parse_size("1.5GB")
        1610612736
    """
    size_str = size_str.upper().strip()

    # 提取数字和单位
    import re
    match = re.match(r"^([\d.]+)\s*([KMGT]?B?)$", size_str)
    if not match:
        raise ValueError(f"Invalid size format: {size_str}")

    value = float(match.group(1))
    unit = match.group(2) or "B"

    # 转换为字节
    multipliers = {
        "B": 1,
        "KB": 1024,
        "MB": 1024 ** 2,
        "GB": 1024 ** 3,
        "TB": 1024 ** 4,
    }

    return int(value * multipliers.get(unit, 1))
```

**Step 2: 更新 CLI 添加所有参数**

```python
# src/pip_package_size/cli.py (完全替换)
"""CLI 命令行接口"""

import click
from pathlib import Path
from rich.console import Console
from .core import PackageAnalyzer
from .formatter import RichFormatter, PlainFormatter
from .utils import parse_size


@click.command()
@click.option(
    "--path",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="指定 Python 环境路径"
)
@click.option(
    "--top",
    type=int,
    help="只显示前 N 个最大的包"
)
@click.option(
    "--sort",
    type=click.Choice(["size", "name"], case_sensitive=False),
    default="size",
    help="排序方式（默认：size）"
)
@click.option(
    "--min-size",
    type=str,
    help="最小大小阈值（如：10MB, 1GB）"
)
@click.option(
    "--include-cache",
    is_flag=True,
    help="包含 __pycache__ 等缓存文件"
)
@click.option(
    "--plain",
    is_flag=True,
    help="使用纯文本模式输出"
)
@click.version_option()
def main(path, top, sort, min_size, include_cache, plain):
    """分析 Python 环境中已安装包的磁盘占用大小"""
    console = Console()

    try:
        # 解析最小大小
        min_size_bytes = None
        if min_size:
            try:
                min_size_bytes = parse_size(min_size)
            except ValueError as e:
                console.print(f"[bold red]错误:[/bold red] {e}")
                raise click.Abort()

        # 扫描包
        with console.status("[bold green]正在扫描包..."):
            analyzer = PackageAnalyzer(env_path=path, include_cache=include_cache)
            packages = analyzer.scan_packages()

        if not packages:
            console.print("[yellow]未找到任何已安装的包[/yellow]")
            return

        # 过滤和排序
        packages = analyzer.filter_and_sort(
            packages,
            sort_by=sort,
            top_n=top,
            min_size_bytes=min_size_bytes
        )

        if not packages:
            console.print("[yellow]没有符合条件的包[/yellow]")
            return

        # 输出
        if plain:
            formatter = PlainFormatter()
            output = formatter.format(packages)
            click.echo(output)
        else:
            formatter = RichFormatter()
            formatter.format(packages)

    except ValueError as e:
        console.print(f"[bold red]错误:[/bold red] {e}")
        raise click.Abort()
    except Exception as e:
        console.print(f"[bold red]错误:[/bold red] {e}")
        raise click.Abort()


if __name__ == "__main__":
    main()
```

**Step 3: 测试各种参数组合**

Run: `poetry run pip-package-size --top 5`
Expected: 只显示前 5 个最大的包

Run: `poetry run pip-package-size --sort name`
Expected: 按名称排序显示

Run: `poetry run pip-package-size --min-size 10MB`
Expected: 只显示大于 10MB 的包

Run: `poetry run pip-package-size --include-cache`
Expected: 包含缓存文件的大小

**Step 4: 测试参数组合**

Run: `poetry run pip-package-size --top 10 --min-size 1MB --plain`
Expected: 纯文本显示前 10 个大于 1MB 的包

**Step 5: 提交代码**

```bash
git add src/pip_package_size/cli.py src/pip_package_size/utils.py
git commit -m "feat: 添加高级过滤和排序参数"
```

---

## Milestone 4: 文件导出功能

### Task 12: 实现文件导出器

**Files:**
- Modify: `src/pip_package_size/formatter.py`
- Modify: `tests/test_formatter.py`

**Step 1: 编写导出器测试**

```python
# tests/test_formatter.py (追加)
import json
import csv
from pip_package_size.formatter import FileExporter


def test_export_json(tmp_path):
    """测试 JSON 导出"""
    packages = [
        PackageInfo("requests", "2.31.0", 1048576, Path("/path"), 50),
        PackageInfo("numpy", "1.24.0", 52428800, Path("/path"), 100),
    ]

    output_file = tmp_path / "packages.json"
    exporter = FileExporter()
    exporter.export_json(packages, output_file)

    assert output_file.exists()

    with open(output_file) as f:
        data = json.load(f)

    assert len(data) == 2
    assert data[0]["name"] == "requests"
    assert data[0]["size_bytes"] == 1048576


def test_export_csv(tmp_path):
    """测试 CSV 导出"""
    packages = [
        PackageInfo("requests", "2.31.0", 1048576, Path("/path"), 50),
    ]

    output_file = tmp_path / "packages.csv"
    exporter = FileExporter()
    exporter.export_csv(packages, output_file)

    assert output_file.exists()

    with open(output_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["name"] == "requests"


def test_export_markdown(tmp_path):
    """测试 Markdown 导出"""
    packages = [
        PackageInfo("requests", "2.31.0", 1048576, Path("/path"), 50),
    ]

    output_file = tmp_path / "packages.md"
    exporter = FileExporter()
    exporter.export_markdown(packages, output_file)

    assert output_file.exists()

    content = output_file.read_text()
    assert "requests" in content
    assert "2.31.0" in content
    assert "1.0 MB" in content
```

**Step 2: 运行测试验证失败**

Run: `poetry run pytest tests/test_formatter.py::test_export_json -v`
Expected: FAIL - AttributeError

**Step 3: 实现文件导出器**

```python
# src/pip_package_size/formatter.py (追加)
import json
import csv
from pathlib import Path


class FileExporter:
    """文件导出器"""

    def export_json(self, packages: List[PackageInfo], output_path: Path) -> None:
        """导出为 JSON 格式"""
        data = [
            {
                "name": pkg.name,
                "version": pkg.version,
                "size_bytes": pkg.size_bytes,
                "size_human": pkg.size_human,
                "file_count": pkg.file_count,
                "path": str(pkg.path)
            }
            for pkg in packages
        ]

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def export_csv(self, packages: List[PackageInfo], output_path: Path) -> None:
        """导出为 CSV 格式"""
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "version", "size_bytes", "size_human", "file_count", "path"])

            for pkg in packages:
                writer.writerow([
                    pkg.name,
                    pkg.version,
                    pkg.size_bytes,
                    pkg.size_human,
                    pkg.file_count,
                    str(pkg.path)
                ])

    def export_markdown(self, packages: List[PackageInfo], output_path: Path) -> None:
        """导出为 Markdown 格式"""
        lines = [
            "# Python 包大小分析报告\n",
            "| 包名 | 版本 | 大小 | 文件数 |",
            "|------|------|------|--------|"
        ]

        for pkg in packages:
            lines.append(f"| {pkg.name} | {pkg.version} | {pkg.size_human} | {pkg.file_count} |")

        lines.append(f"\n**总计:** {len(packages)} 个包")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
```

**Step 4: 运行测试验证通过**

Run: `poetry run pytest tests/test_formatter.py -v`
Expected: PASS

**Step 5: 提交代码**

```bash
git add src/pip_package_size/formatter.py tests/test_formatter.py
git commit -m "feat: 添加文件导出功能"
```

---

### Task 13: 集成导出功能到 CLI

**Files:**
- Modify: `src/pip_package_size/cli.py`

**Step 1: 添加导出参数到 CLI**

```python
# src/pip_package_size/cli.py (在 @click.command() 后添加选项)
@click.option(
    "--export",
    type=click.Choice(["json", "csv", "markdown"], case_sensitive=False),
    help="导出格式"
)
@click.option(
    "--output",
    type=click.Path(path_type=Path),
    help="导出文件路径"
)
```

**Step 2: 更新 main 函数处理导出**

```python
# src/pip_package_size/cli.py (在 main 函数签名中添加参数)
def main(path, top, sort, min_size, include_cache, plain, export, output):
```

**Step 3: 添加导出逻辑**

```python
# src/pip_package_size/cli.py (在输出部分之后添加)
from .formatter import FileExporter

        # 输出到终端
        if plain:
            formatter = PlainFormatter()
            output_text = formatter.format(packages)
            click.echo(output_text)
        else:
            formatter = RichFormatter()
            formatter.format(packages)

        # 导出到文件
        if export:
            if not output:
                output = Path(f"packages.{export}")

            exporter = FileExporter()
            try:
                if export == "json":
                    exporter.export_json(packages, output)
                elif export == "csv":
                    exporter.export_csv(packages, output)
                elif export == "markdown":
                    exporter.export_markdown(packages, output)

                console.print(f"\n[green]✓[/green] 已导出到: {output}")
            except Exception as e:
                console.print(f"\n[bold red]导出失败:[/bold red] {e}")
```

**Step 4: 测试导出功能**

Run: `poetry run pip-package-size --export json --output test.json`
Expected: 生成 test.json 文件

Run: `poetry run pip-package-size --export csv`
Expected: 生成 packages.csv 文件（默认文件名）

Run: `poetry run pip-package-size --export markdown --top 10 --output top10.md`
Expected: 生成 top10.md 文件，包含前 10 个包

**Step 5: 提交代码**

```bash
git add src/pip_package_size/cli.py
git commit -m "feat: 集成文件导出功能到 CLI"
```

---

## Milestone 5: 测试和文档完善

### Task 14: 完善测试覆盖率

**Files:**
- Modify: `tests/test_utils.py`
- Modify: `tests/test_core.py`
- Create: `tests/test_cli.py`

**Step 1: 添加 utils 测试**

```python
# tests/test_utils.py (追加)


def test_parse_size_bytes():
    """测试字节解析"""
    assert parse_size("100B") == 100
    assert parse_size("100") == 100


def test_parse_size_kb():
    """测试 KB 解析"""
    assert parse_size("1KB") == 1024
    assert parse_size("1.5KB") == 1536


def test_parse_size_mb():
    """测试 MB 解析"""
    assert parse_size("1MB") == 1048576
    assert parse_size("10MB") == 10485760


def test_parse_size_gb():
    """测试 GB 解析"""
    assert parse_size("1GB") == 1073741824
    assert parse_size("2.5GB") == 2684354560


def test_parse_size_invalid():
    """测试无效格式"""
    with pytest.raises(ValueError):
        parse_size("invalid")

    with pytest.raises(ValueError):
        parse_size("10XB")
```

**Step 2: 添加 CLI 集成测试**

```python
# tests/test_cli.py
from click.testing import CliRunner
from pip_package_size.cli import main


def test_cli_basic():
    """测试基本 CLI 功能"""
    runner = CliRunner()
    result = runner.invoke(main)

    assert result.exit_code == 0
    # 应该有一些输出
    assert len(result.output) > 0


def test_cli_plain_mode():
    """测试纯文本模式"""
    runner = CliRunner()
    result = runner.invoke(main, ["--plain"])

    assert result.exit_code == 0
    assert "总计" in result.output


def test_cli_top_option():
    """测试 --top 参数"""
    runner = CliRunner()
    result = runner.invoke(main, ["--top", "5", "--plain"])

    assert result.exit_code == 0


def test_cli_help():
    """测试帮助信息"""
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])

    assert result.exit_code == 0
    assert "--plain" in result.output
    assert "--top" in result.output
    assert "--export" in result.output
```

**Step 3: 运行所有测试**

Run: `poetry run pytest tests/ -v --cov=src/pip_package_size --cov-report=term-missing`
Expected: 所有测试通过，覆盖率 > 80%

**Step 4: 修复任何失败的测试**

如果有测试失败，修复代码直到所有测试通过

**Step 5: 提交代码**

```bash
git add tests/
git commit -m "test: 完善测试覆盖率"
```

---

### Task 15: 编写 README 文档

**Files:**
- Create: `README.md`
- Create: `LICENSE`

**Step 1: 创建 README**

```markdown
# pip-package-size

📦 分析 Python 环境中已安装包的磁盘占用大小

## 特性

- ✅ 快速扫描所有已安装的包
- 📊 彩色表格 + 柱状图可视化
- 🔍 灵活的过滤和排序选项
- 📤 导出为 JSON/CSV/Markdown 格式
- 🎯 支持分析指定环境路径

## 安装

```bash
pip install pip-package-size
```

## 使用

### 基本用法

```bash
# 显示所有包（彩色输出）
pip-package-size

# 纯文本模式
pip-package-size --plain
```

### 过滤和排序

```bash
# 只显示前 10 个最大的包
pip-package-size --top 10

# 按名称排序
pip-package-size --sort name

# 只显示大于 10MB 的包
pip-package-size --min-size 10MB

# 包含缓存文件
pip-package-size --include-cache
```

### 导出结果

```bash
# 导出为 JSON
pip-package-size --export json --output packages.json

# 导出为 CSV
pip-package-size --export csv

# 导出为 Markdown
pip-package-size --export markdown --output report.md
```

### 分析指定环境

```bash
# 分析指定路径的 Python 环境
pip-package-size --path /path/to/venv
```

## 开发

```bash
# 克隆仓库
git clone https://github.com/PerryLink/pip-package-size.git
cd pip-package-size

# 安装依赖
poetry install

# 运行测试
poetry run pytest

# 运行代码检查
poetry run ruff check src/
poetry run black --check src/
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
```

**Step 2: 创建 LICENSE 文件**

```
MIT License

Copyright (c) 2026 PerryLink

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Step 3: 验证文档**

阅读 README.md，确保所有示例都正确

**Step 4: 提交代码**

```bash
git add README.md LICENSE
git commit -m "docs: 添加 README 和 LICENSE"
```

---

### Task 16: 配置 GitHub Actions

**Files:**
- Create: `.github/workflows/test.yml`
- Create: `.github/workflows/publish.yml`

**Step 1: 创建测试工作流**

```yaml
# .github/workflows/test.yml
name: Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
        python-version: ["3.8", "3.9", "3.10", "3.11", "3.12"]

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}

    - name: Install Poetry
      uses: snok/install-poetry@v1

    - name: Install dependencies
      run: poetry install

    - name: Run tests
      run: poetry run pytest --cov=src/pip_package_size --cov-report=xml

    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

**Step 2: 创建发布工作流**

```yaml
# .github/workflows/publish.yml
name: Publish to PyPI

on:
  release:
    types: [published]

jobs:
  publish:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: "3.11"

    - name: Install Poetry
      uses: snok/install-poetry@v1

    - name: Build package
      run: poetry build

    - name: Publish to PyPI
      env:
        POETRY_PYPI_TOKEN_PYPI: ${{ secrets.PYPI_TOKEN }}
      run: poetry publish
```

**Step 3: 创建 .github 目录**

Run: `mkdir -p .github/workflows`

**Step 4: 提交代码**

```bash
git add .github/
git commit -m "ci: 添加 GitHub Actions 工作流"
```

---

### Task 17: 最终验证和发布准备

**Step 1: 运行完整测试套件**

Run: `poetry run pytest tests/ -v --cov=src/pip_package_size`
Expected: 所有测试通过，覆盖率 > 80%

**Step 2: 运行代码质量检查**

Run: `poetry run ruff check src/`
Expected: 无错误

Run: `poetry run black --check src/`
Expected: 代码格式正确

**Step 3: 测试包构建**

Run: `poetry build`
Expected: 成功生成 dist/ 目录，包含 .whl 和 .tar.gz 文件

**Step 4: 测试本地安装**

Run: `pip install dist/*.whl`
Run: `pip-package-size --help`
Expected: 命令正常工作

**Step 5: 最终提交**

```bash
git add .
git commit -m "chore: 准备 v0.1.0 发布"
git tag v0.1.0
```

---

## 完成清单

- [ ] Milestone 1: 基础框架搭建（Task 1-7）
- [ ] Milestone 2: Rich 美化输出（Task 8-9）
- [ ] Milestone 3: 高级过滤和排序（Task 10-11）
- [ ] Milestone 4: 文件导出功能（Task 12-13）
- [ ] Milestone 5: 测试和文档完善（Task 14-17）

## 下一步

完成所有任务后：

1. 推送到 GitHub: `git push origin main --tags`
2. 创建 GitHub Release
3. 自动触发 PyPI 发布
4. 录制 GIF 演示并更新 README
5. 在社交媒体分享

---

**计划创建时间:** 2026-03-08
**预计完成时间:** 1-2 天
**总任务数:** 17 个任务
