# Contributing to GitPulse / 贡献指南

Thank you for your interest in contributing to GitPulse! This document provides guidelines for contributing to the project.

感谢你对 GitPulse 项目的关注！本文档提供了参与贡献的指南。

## Getting Started / 开始之前

### Prerequisites / 前置条件

- Python 3.8 or higher
- Git
- A GitHub account

### Development Setup / 开发环境搭建

1. Fork the repository / Fork 仓库
2. Clone your fork / 克隆你的 Fork

```bash
git clone https://github.com/your-username/gitpulse.git
cd gitpulse
```

3. Create a virtual environment / 创建虚拟环境（推荐）

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

4. Run tests / 运行测试

```bash
python -m pytest tests/ -v
```

## How to Contribute / 如何贡献

### Reporting Bugs / 报告 Bug

When reporting bugs, please include:

报告 Bug 时，请包含以下信息：

1. **OS and Python version** / 操作系统和 Python 版本
2. **GitPulse version** / GitPulse 版本
3. **Steps to reproduce** / 复现步骤
4. **Expected behavior** / 期望行为
5. **Actual behavior** / 实际行为
6. **Error messages or logs** / 错误信息或日志

### Suggesting Features / 功能建议

Feature suggestions are welcome! Please describe:

欢迎提出功能建议！请描述：

1. **The problem you want to solve** / 你想解决的问题
2. **Your proposed solution** / 你提出的解决方案
3. **Any alternatives you've considered** / 你考虑过的替代方案

### Submitting Changes / 提交变更

1. Create a feature branch / 创建功能分支

```bash
git checkout -b feature/your-feature-name
```

2. Make your changes / 进行修改
3. Write or update tests / 编写或更新测试
4. Ensure all tests pass / 确保所有测试通过

```bash
python -m pytest tests/ -v
```

5. Commit with a clear message / 使用清晰的提交信息

```bash
git commit -m "feat: add new feature description"
```

6. Push and create a Pull Request / 推送并创建 Pull Request

### Commit Message Convention / 提交信息规范

We follow the Conventional Commits specification:

我们遵循 Conventional Commits 规范：

- `feat:` New feature / 新功能
- `fix:` Bug fix / Bug 修复
- `docs:` Documentation changes / 文档变更
- `refactor:` Code refactoring / 代码重构
- `test:` Adding or updating tests / 添加或更新测试
- `chore:` Maintenance tasks / 维护任务

Example / 示例:

```
feat: add weekly heatmap generation
fix: resolve event deduplication issue
docs: update README with installation instructions
```

### Code Style / 代码风格

- Follow PEP 8 / 遵循 PEP 8 规范
- Use type hints / 使用类型注解
- Add bilingual comments (Chinese + English) / 添加中英双语注释
- Keep functions focused and small / 保持函数聚焦且简短
- Maximum line length: 100 characters / 最大行宽：100 字符

### Testing Guidelines / 测试指南

- Write tests for new features / 为新功能编写测试
- Maintain test coverage above 80% / 保持测试覆盖率在 80% 以上
- Use descriptive test names / 使用描述性的测试名称
- Test edge cases / 测试边界情况

## Project Structure / 项目结构

```
gitpulse/
  gitpulse.py          # Main entry point / 主入口文件
  setup.py             # Installation config / 安装配置
  requirements.txt     # Dependencies / 依赖（空，零外部依赖）
  LICENSE              # MIT License / MIT 许可证
  CONTRIBUTING.md      # This file / 本文件
  tests/
    test_gitpulse.py   # Unit tests / 单元测试
  examples/
    config.yaml        # Configuration example / 配置示例
```

## Design Principles / 设计原则

1. **Zero Dependencies** / 零外部依赖 - Only use Python standard library / 仅使用 Python 标准库
2. **Simplicity** / 简洁 - Keep the code simple and readable / 保持代码简洁可读
3. **Reliability** / 可靠 - Handle errors gracefully / 优雅地处理错误
4. **Bilingual** / 双语 - Comments and messages in both Chinese and English / 中英双语注释和消息

## Questions? / 有问题？

Feel free to open an issue on GitHub for any questions or discussions.

如有任何问题或讨论，欢迎在 GitHub 上开启 Issue。
