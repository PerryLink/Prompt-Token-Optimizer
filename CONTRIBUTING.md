# Contributing to Prompt Token Optimizer

Thank you for your interest in contributing to Prompt Token Optimizer!

感谢你对 Prompt Token Optimizer 项目的关注！

---

## 📌 Project Status / 项目状态

This is currently a **personal project** maintained by Chance Dean. While contributions are welcome, please note that this project is primarily developed and maintained by a single person.

这是一个**个人维护项目**，由 Chance Dean 独立开发和维护。虽然欢迎贡献，但请注意这是一个个人项目。

---

## 🐛 Reporting Issues / 报告问题

If you find a bug or have a feature request, please open an issue on GitHub:

如果你发现了 bug 或有功能建议，请在 GitHub 上提交 issue：

1. Go to the [Issues page](https://github.com/PerryLink/prompt-token-optimizer/issues)
2. Click "New Issue"
3. Provide a clear title and description
4. Include steps to reproduce (for bugs)
5. Add relevant labels if possible

**What to include in a bug report / Bug 报告应包含：**
- Python version / Python 版本
- Operating system / 操作系统
- Command or code that triggered the issue / 触发问题的命令或代码
- Expected behavior / 期望行为
- Actual behavior / 实际行为
- Error messages or logs / 错误信息或日志

---

## 🛠️ Development Environment Setup / 开发环境搭建

### Prerequisites / 前置要求

- Python 3.9 or higher / Python 3.9 或更高版本
- Poetry (for dependency management) / Poetry（用于依赖管理）
- Git

### Setup Steps / 搭建步骤

1. **Fork and clone the repository / Fork 并克隆仓库**

```bash
git clone https://github.com/YOUR_USERNAME/prompt-token-optimizer.git
cd prompt-token-optimizer
```

2. **Install Poetry (if not already installed) / 安装 Poetry（如果尚未安装）**

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

3. **Install dependencies / 安装依赖**

```bash
poetry install
```

4. **Activate the virtual environment / 激活虚拟环境**

```bash
poetry shell
```

5. **Run tests to verify setup / 运行测试验证安装**

```bash
poetry run pytest
```

---

## 📝 Code Standards / 代码规范

This project follows **PEP 8** style guidelines for Python code.

本项目遵循 **PEP 8** Python 代码风格指南。

### Key Guidelines / 主要规范

- **Indentation** / 缩进: 4 spaces (no tabs) / 4 个空格（不使用制表符）
- **Line Length** / 行长度: Maximum 100 characters / 最多 100 字符
- **Naming Conventions** / 命名约定:
  - Functions and variables: `snake_case`
  - Classes: `PascalCase`
  - Constants: `UPPER_CASE`
- **Docstrings** / 文档字符串: Use for all public functions and classes / 为所有公共函数和类添加文档字符串
- **Type Hints** / 类型提示: Use type hints where appropriate / 适当使用类型提示

### Code Formatting / 代码格式化

We use **Black** for code formatting and **Ruff** for linting.

我们使用 **Black** 进行代码格式化，使用 **Ruff** 进行代码检查。

```bash
# Format code / 格式化代码
poetry run black src/ tests/

# Run linter / 运行代码检查
poetry run ruff check src/ tests/
```

---

## 🧪 Testing / 测试

All new features and bug fixes should include tests.

所有新功能和 bug 修复都应包含测试。

### Running Tests / 运行测试

```bash
# Run all tests / 运行所有测试
poetry run pytest

# Run with coverage / 运行并生成覆盖率报告
poetry run pytest --cov=prompt_token_optimizer --cov-report=html

# Run specific test file / 运行特定测试文件
poetry run pytest tests/test_core.py

# Run specific test function / 运行特定测试函数
poetry run pytest tests/test_core.py::test_token_counter_openai
```

### Writing Tests / 编写测试

- Place tests in the `tests/` directory / 将测试放在 `tests/` 目录
- Name test files with `test_` prefix / 测试文件以 `test_` 开头
- Name test functions with `test_` prefix / 测试函数以 `test_` 开头
- Use descriptive test names / 使用描述性的测试名称
- Aim for high test coverage / 追求高测试覆盖率

---

## 🔄 Pull Request Process / 提交 Pull Request 流程

1. **Create a new branch / 创建新分支**

```bash
git checkout -b feature/your-feature-name
# or / 或
git checkout -b fix/your-bug-fix
```

2. **Make your changes / 进行修改**

- Write clean, readable code / 编写清晰、可读的代码
- Follow the code standards / 遵循代码规范
- Add tests for new functionality / 为新功能添加测试
- Update documentation if needed / 如需要，更新文档

3. **Run tests and linting / 运行测试和代码检查**

```bash
poetry run pytest
poetry run black src/ tests/
poetry run ruff check src/ tests/
```

4. **Commit your changes / 提交更改**

```bash
git add .
git commit -m "feat: add new feature" # or "fix: resolve bug"
```

Use conventional commit messages / 使用约定式提交信息:
- `feat:` for new features / 新功能
- `fix:` for bug fixes / bug 修复
- `docs:` for documentation / 文档
- `test:` for tests / 测试
- `refactor:` for refactoring / 重构
- `style:` for formatting / 格式化
- `chore:` for maintenance / 维护

5. **Push to your fork / 推送到你的 fork**

```bash
git push origin feature/your-feature-name
```

6. **Open a Pull Request / 创建 Pull Request**

- Go to the original repository / 访问原始仓库
- Click "New Pull Request" / 点击 "New Pull Request"
- Select your branch / 选择你的分支
- Provide a clear title and description / 提供清晰的标题和描述
- Reference any related issues / 引用相关的 issue

### PR Review Process / PR 审查流程

- The maintainer will review your PR / 维护者会审查你的 PR
- Address any feedback or requested changes / 处理反馈或修改请求
- Once approved, your PR will be merged / 批准后，你的 PR 将被合并

---

## 💡 Development Tips / 开发提示

### Project Structure / 项目结构

```
src/prompt_token_optimizer/
├── __init__.py      # Package initialization / 包初始化
├── __main__.py      # CLI entry point / CLI 入口
├── cli.py           # Command-line interface / 命令行界面
├── core.py          # Core optimization logic / 核心优化逻辑
└── utils.py         # Utility functions / 工具函数
```

### Key Components / 关键组件

- **TokenCounter**: Handles token counting for different providers / 处理不同提供商的 token 计数
- **PromptOptimizer**: Main optimization engine / 主要优化引擎
- **OptimizerMode**: Enum for optimization modes / 优化模式枚举
- **CLI**: Command-line interface using Typer and Rich / 使用 Typer 和 Rich 的命令行界面

---

## 📞 Contact / 联系方式

- **GitHub**: [@PerryLink](https://github.com/PerryLink)
- **Email**: novelnexusai@outlook.com
- **Issues**: [GitHub Issues](https://github.com/PerryLink/prompt-token-optimizer/issues)

---

## 📄 License / 许可证

By contributing to this project, you agree that your contributions will be licensed under the Apache License 2.0.

通过为本项目做出贡献，你同意你的贡献将采用 Apache License 2.0 许可证。

---

Thank you for contributing! 🎉

感谢你的贡献！🎉
