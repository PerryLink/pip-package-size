"""
pip-package-size - 快速分析 Python 环境中已安装包的磁盘占用大小

这个工具帮助开发者快速找出占用空间最大的 Python 包，
解决不知道为什么环境占用了几个 G 的痛点。
"""

__version__ = "0.1.0"
__author__ = "PerryLink"
__license__ = "Apache-2.0"

from pip_package_size.core import PackageAnalyzer, PackageInfo

__all__ = ["PackageInfo", "PackageAnalyzer", "__version__"]
