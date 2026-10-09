# 🚀 Prompt Token Optimizer
[![Gitee](https://img.shields.io/badge/Gitee-mirror-c71d23?logo=gitee)](https://gitee.com/perrylink/prompt-token-optimizer)

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)
[![Poetry](https://img.shields.io/badge/poetry-managed-blue.svg)](https://python-poetry.org/)

**Intelligently optimize prompts by removing stopwords to reduce token usage and API costs.**

通过智能移除停用词优化 Prompt，减少 Token 使用量和 API 成本。

---

## ✨ Features / 核心特性

- 🎯 **Smart Optimization** - Remove redundant stopwords while preserving key semantics / 移除冗余停用词，保留关键语义
- 🛡️ **Semantic Protection** - Automatically preserve negations, emphasis, and conditional words / 自动保留否定词、强调词、条件词
- 💻 **Code Protection** - Fully preserve code blocks, URLs, and quoted content / 完整保留代码块、URL、引号内容
- 📊 **Visualization** - Beautiful animations and comparison tables / 精美的动画和对比表格
- 💰 **Cost Calculation** - Accurately calculate token and API cost savings / 准确计算 Token 和 API 成本节省
- 🔧 **Three Modes** - Conservative, Balanced, Aggressive / 保守、平衡、激进三种模式
- 🌐 **Multi-Provider** - Support for OpenAI and Anthropic / 支持 OpenAI 和 Anthropic

---

## 📦 Installation / 安装

```bash
pip install "git+https://github.com/PerryLink/Prompt-Token-Optimizer.git"
# （PyPI 未发布，源码直装）
```

Or using Poetry / 或使用 Poetry:

```bash
poetry add git+https://github.com/PerryLink/Prompt-Token-Optimizer.git
# （PyPI 未发布，源码直装）
```

---

## 🎮 Quick Start / 快速开始

### Basic Usage / 基础用法

```bash
# Read from stdin / 从 stdin 读取
echo "Please help me to understand this concept carefully" | prompt-token-optimizer

# Read from file / 从文件读取
prompt-token-optimizer -i input.txt -o output.txt

# Specify optimization mode / 指定优化模式
prompt-token-optimizer -i prompt.txt -m aggressive

# Specify model for token counting / 指定模型（用于 token 计数）
prompt-token-optimizer -i prompt.txt --model gpt-4 --provider openai
```

### Optimization Modes / 优化模式

- **Conservative** (保守): Remove ~50 most common stopwords / 仅移除 ~50 个最常见停用词
- **Balanced** (平衡): Remove ~150 stopwords (default) / 移除 ~150 个停用词（默认）
- **Aggressive** (激进): Remove ~300 stopwords / 移除 ~300 个停用词

### Command Line Options / 命令行选项

```bash
prompt-token-optimizer [OPTIONS]

Options:
  -i, --input PATH          Input file path (default: stdin) / 输入文件路径（默认从 stdin 读取）
  -o, --output PATH         Output file path (default: stdout) / 输出文件路径（默认输出到 stdout）
  -m, --mode TEXT           Optimization mode: conservative, balanced, aggressive / 优化模式
  -p, --provider TEXT       API provider: openai, anthropic / API 提供商
  --model TEXT              Model name for token counting / 模型名称（用于 token 计数）
  --diff/--no-diff          Show before/after comparison (default: True) / 显示优化前后对比
  --animate/--no-animate    Show animation effects (default: True) / 显示动画效果
  --help                    Show help message / 显示帮助信息
```

---

## 📊 Example Results / 效果示例

### Before / 优化前
```
Please help me to understand this concept carefully and thoroughly.
I think it would be very helpful if you could explain it in detail.
```

**Token Count**: 28 tokens
**Cost**: $0.00084 (GPT-4)

### After / 优化后
```
help understand concept carefully thoroughly.
explain detail.
```

**Token Count**: 12 tokens (-57%)
**Cost**: $0.00036 (saved $0.00048)

### Cost Savings / 成本节省计算

| Requests / 请求量 | Before / 优化前成本 | After / 优化后成本 | Savings / 节省 |
|--------|-----------|-----------|------|
| 1 | $0.00084 | $0.00036 | $0.00048 |
| 1,000 | $0.84 | $0.36 | $0.48 |
| 10,000 | $8.40 | $3.60 | $4.80 |
| Monthly (100k) / 月度 | $84.00 | $36.00 | **$48.00** |

---

## 🛡️ Smart Protection Strategy / 智能保护策略

### Never Removed / 永不移除的词
- **Negations** / 否定词: not, no, never, neither, nor, none
- **Emphasis** / 强调词: very, too, so, such, most
- **Conditionals** / 条件词: if, when, while, unless, until
- **Questions** / 疑问词: what, where, when, why, how

### Auto-Protected Content / 自动保护的内容
- Code blocks / 代码块: `` `code` `` and ``` ```code``` ```
- URLs: `https://example.com`
- Quoted text / 引号内容: `"quoted text"`
- Email addresses / 邮箱地址: `user@example.com`

---

## 🔧 Python API

```python
from prompt_token_optimizer import PromptOptimizer, OptimizerMode

# Create optimizer / 创建优化器
optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)

# Optimize text / 优化文本
result = optimizer.optimize(
    text="Please help me understand this",
    provider="openai",
    model="gpt-4"
)

print(f"Original tokens: {result.original_tokens}")
print(f"Optimized tokens: {result.optimized_tokens}")
print(f"Savings: {result.reduction_percentage:.1f}%")
print(f"Cost saved: ${result.cost_saved:.6f}")
print(f"Optimized text: {result.optimized_text}")
```

---

## 📁 Project Structure / 项目结构

```
prompt-token-optimizer/
├── .github/
│   └── workflows/          # CI/CD workflows
├── src/
│   └── prompt_token_optimizer/
│       ├── __init__.py     # Package initialization
│       ├── __main__.py     # CLI entry point
│       ├── cli.py          # Command-line interface
│       ├── core.py         # Core optimization engine
│       └── utils.py        # Utility functions
├── tests/                  # Test suite
├── examples/               # Usage examples
├── .gitignore
├── LICENSE
├── README.md
├── CONTRIBUTING.md
└── pyproject.toml          # Poetry configuration
```

---

## 🛠️ Tech Stack / 技术栈

- **Python 3.9+** - Core language / 核心语言
- **Typer** - CLI framework / 命令行框架
- **Rich** - Terminal UI / 终端界面
- **Tiktoken** - OpenAI token counting / OpenAI token 计数
- **Poetry** - Dependency management / 依赖管理
- **Pytest** - Testing framework / 测试框架

---

## 🧪 Testing / 测试

```bash
# Install development dependencies / 安装开发依赖
poetry install

# Run tests / 运行测试
poetry run pytest

# Run tests with coverage / 运行测试并生成覆盖率报告
poetry run pytest --cov=prompt_token_optimizer --cov-report=html
```

---

## 📝 Supported Models / 支持的模型

### OpenAI
- GPT-4
- GPT-4 Turbo
- GPT-3.5 Turbo

### Anthropic
- Claude 3 Opus
- Claude 3 Sonnet
- Claude 3 Haiku
- Claude Opus 4
- Claude Sonnet 4

---

## ⚠️ Important Notes / 注意事项

1. **Semantic Check** / 语义检查: Warning displayed when optimization exceeds 60% / 优化率超过 60% 时会显示警告
2. **Code Protection** / 代码保护: Code block protection enabled by default / 默认启用代码块保护
3. **Context Preservation** / 上下文保留: First and last words of sentences are preserved / 句首和句尾的词会被保留

---

## 💡 Use Cases / 使用场景

- 🤖 **AI Application Development** / AI 应用开发: Reduce LLM API call costs / 减少 LLM API 调用成本
- 📝 **Prompt Engineering** / Prompt 工程: Optimize long prompt templates / 优化长 Prompt 模板
- 💼 **Enterprise Applications** / 企业应用: Lower large-scale AI deployment costs / 降低大规模 AI 部署成本
- 🔬 **Research Experiments** / 研究实验: Quickly test different prompt variants / 快速测试不同 Prompt 变体

---

## 📈 Performance / 性能

- Small text (< 100 tokens) / 小文本: < 0.1 seconds / 秒
- Medium text (100-1000 tokens) / 中等文本: < 0.5 seconds / 秒
- Large text (1000-10000 tokens) / 大文本: < 2 seconds / 秒

---

## 🤝 Contributing / 贡献

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

欢迎贡献！详情请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 📄 License / 许可证

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

本项目采用 Apache License 2.0 许可证 - 详情请参阅 [LICENSE](LICENSE) 文件。

Copyright 2026 Chance Dean (novelnexusai@outlook.com)

---

## 🔗 Links / 相关链接

- [GitHub Repository](https://github.com/PerryLink/prompt-token-optimizer)
- [PyPI Package](https://pypi.org/project/prompt-token-optimizer/)
- [Report Issues](https://github.com/PerryLink/prompt-token-optimizer/issues)

---

**Made with ❤️ by Chance Dean**
