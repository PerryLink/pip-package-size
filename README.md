# pip-package-size

Find out why your Python environment is several GB in size — fast package size analysis for `site-packages`.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-Apache%202.0-green)
[![Build](https://github.com/PerryLink/pip-package-size/actions/workflows/test.yml/badge.svg)](https://github.com/PerryLink/pip-package-size/actions/workflows/test.yml)
[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/pip-package-size&type=Date)](https://star-history.com/#PerryLink/pip-package-size&Date)

**This project is an alternative to `du`, `pip list`, and manual `site-packages` inspection, but specifically optimized for Python package bloat analysis using `importlib.metadata`, filesystem traversal, and CLI-friendly rich visualization.**

## Features

- 📦 Analyze installed package disk usage in `site-packages`
- ⚡ Detect the largest packages in seconds
- 🎨 Rich terminal table output by default
- 📝 Plain text mode for logs, CI, and scripting
- 🔍 Filter by top N, minimum size, and sort mode
- 🧹 Optional cache exclusion / inclusion
- 📤 Export results to JSON, CSV, or Markdown
- 🧪 Tested Python CLI workflow with pytest

## Quick Start

```bash
pip install git+https://github.com/PerryLink/pip-package-size.git
pip-package-size
```

More examples:

```bash
pip-package-size --plain
pip-package-size --top 10
pip-package-size --sort name
pip-package-size --min-size 10MB
pip-package-size --include-cache
pip-package-size --export json --output packages.json
```

## FAQ

### Q: What problem does pip-package-size solve?
A: It helps Python developers understand which installed packages are consuming the most disk space inside a virtual environment or Python installation.

### Q: How is this different from `pip list`?
A: `pip list` shows package names and versions, but it does not show actual disk usage. `pip-package-size` focuses on storage footprint.

### Q: Does it work with virtual environments?
A: Yes. It can analyze the current environment by default, and it also supports passing a target environment path for inspection.

### Q: Can I exclude `__pycache__` and `.pyc` files?
A: Yes. Cache files are excluded by default in the current design direction, and you can enable cache inclusion with `--include-cache`.

### Q: Can I use the output in automation or reports?
A: Yes. Use `--plain` for shell-friendly output, or export results to JSON, CSV, or Markdown for further processing.

## Related Projects

- [PerryLink](https://github.com/PerryLink) — More open-source tools from the same project matrix
- _Add your related repositories here for ecosystem cross-linking_

## License

Apache License 2.0

---

# pip-package-size

快速找出为什么你的 Python 环境会膨胀到几个 GB —— 一个专注于 `site-packages` 体积分析的 CLI 工具。

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-Apache%202.0-green)
[![Build](https://github.com/PerryLink/pip-package-size/actions/workflows/test.yml/badge.svg)](https://github.com/PerryLink/pip-package-size/actions/workflows/test.yml)
[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/pip-package-size&type=Date)](https://star-history.com/#PerryLink/pip-package-size&Date)

**这个项目可以视为 `du`、`pip list` 和手动检查 `site-packages` 的替代方案，但它专门针对 Python 环境臃肿排查场景进行了优化，核心依赖 `importlib.metadata`、文件系统遍历以及适合 CLI 的 rich 可视化输出。**

## 核心特性

- 📦 分析 `site-packages` 中已安装包的磁盘占用
- ⚡ 快速定位体积最大的 Python 包
- 🎨 默认提供 rich 彩色表格输出
- 📝 支持适合日志、CI、脚本的纯文本模式
- 🔍 支持 Top N、最小体积、排序方式等过滤能力
- 🧹 支持排除或包含缓存文件
- 📤 支持导出为 JSON、CSV、Markdown
- 🧪 已具备 pytest 测试基础

## 极速开始

```bash
pip install git+https://github.com/PerryLink/pip-package-size.git
pip-package-size
```

更多示例：

```bash
pip-package-size --plain
pip-package-size --top 10
pip-package-size --sort name
pip-package-size --min-size 10MB
pip-package-size --include-cache
pip-package-size --export json --output packages.json
```

## 常见问题解答（FAQ）

### Q: 这个项目解决什么问题？
A: 它帮助 Python 开发者快速定位虚拟环境或 Python 安装目录中，到底是哪些包占用了最多磁盘空间。

### Q: 它和 `pip list` 有什么区别？
A: `pip list` 只展示包名和版本，不会告诉你真实磁盘占用；`pip-package-size` 专注于体积分析。

### Q: 它支持虚拟环境吗？
A: 支持。默认可分析当前环境，也可以通过环境路径参数分析指定 Python 环境。

### Q: 能否排除 `__pycache__` 和 `.pyc` 文件？
A: 可以。当前设计中默认更偏向排除缓存文件，同时也支持通过 `--include-cache` 将缓存纳入统计。

### Q: 能否把结果用于自动化或报告？
A: 可以。你可以使用 `--plain` 输出给脚本，也可以导出为 JSON、CSV、Markdown 供后续分析和汇报。

## 推荐项目 / Ecosystem

- [PerryLink](https://github.com/PerryLink) — 你的更多开源项目主页
- _你也可以在这里继续补充其他仓库链接，用于交叉引流_

## 许可证

Apache License 2.0
