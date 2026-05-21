<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/dependencies-zero-red.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/platform-linux%20%7C%20macOS%20%7C%20Win32-informational.svg" alt="Platform" />
</p>

<h1 align="center">🔥 GitPulse-Pro</h1>

<p align="center">
  <b>轻量级 Git 仓库实时活动监控与智能告警 CLI 引擎</b><br/>
  <i>Zero external dependencies · Pure Python · Real-time monitoring · Smart alerting</i>
</p>

<p align="center">
  <a href="https://github.com/gitstq/GitPulse-Pro">GitHub</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#详细使用指南">使用指南</a> ·
  <a href="#贡献指南">贡献</a>
</p>

---

> **语言 / Language**
> [简体中文](#) · [繁體中文](#繁體中文) · [English](#english)

---

## 📑 目录

- [🎉 项目介绍](#-项目介绍)
- [✨ 核心特性](#-核心特性)
- [🚀 快速开始](#-快速开始)
- [📖 详细使用指南](#-详细使用指南)
- [💡 设计思路与迭代规划](#-设计思路与迭代规划)
- [📦 打包与部署指南](#-打包与部署指南)
- [🤝 贡献指南](#-贡献指南)
- [📄 开源协议说明](#-开源协议说明)

---

## 🎉 项目介绍

### 项目定位

**GitPulse-Pro** 是一款专为开发者打造的 **轻量级 Git 仓库实时活动监控与智能告警 CLI 引擎**。它像一台精密的"心电图仪"，实时感知你的 Git 仓库每一次脉搏跳动——无论是本地提交、分支变更，还是远程仓库的协作动态，一切尽在掌握。

### 核心价值

| 维度 | 说明 |
|:---:|:---|
| 🎯 **实时感知** | 毫秒级捕获 Git 事件，告别信息滞后 |
| 🧠 **智能分析** | 内置异常检测引擎，自动识别可疑活动 |
| 🪶 **极致轻量** | 零外部依赖，纯 Python 标准库实现 |
| 🎨 **终端美学** | 精心设计的 TUI 界面与 ASCII 热力图 |

### 解决的用户痛点

- **团队协作盲区**：多人协作时无法实时感知队友的提交动态，代码冲突频发
- **仓库安全焦虑**：担心异常推送、敏感文件泄露，缺乏有效的实时监控手段
- **活动统计困难**：需要手动 `git log` 统计贡献，效率低下且不够直观
- **工具链臃肿**：现有监控工具依赖繁重，安装配置复杂，与 CI/CD 集成困难

### 自研差异化亮点

- 🔬 **零依赖架构**：仅使用 Python 标准库（`subprocess`、`threading`、`json` 等），无需 `pip install` 任何第三方包
- 🌡️ **终端原生热力图**：纯 ASCII 字符渲染的活动热力图，无需 GUI 环境
- 📡 **本地+远程双模监控**：同时支持本地 `.git` 仓库和远程 GitHub 仓库的实时监控
- ⚡ **智能告警引擎**：基于滑动窗口的频率异常检测 + 关键词匹配 + 作者黑白名单三重防护

### 灵感来源

灵感来源于日常开发中对仓库活动感知的强烈需求——每次合并代码前的焦虑、每次部署后的忐忑，促使我们打造了这款"仓库心跳监测器"。名字中的 **Pulse** 寓意每一次 Git 操作都是项目的一次心跳，而 **Pro** 代表我们对专业级监控体验的追求。

---

## ✨ 核心特性

### 🔍 Git 事件监控引擎

- **本地仓库监控**：通过 `git` 命令实时轮询，捕获 `commit`、`branch`、`tag`、`merge` 等事件
- **远程仓库监控**：支持直接监控 GitHub 远程仓库活动，无需本地 clone
- **多事件类型覆盖**：完整支持所有 Git 事件类型的识别与分类

```bash
# 监控当前本地仓库
gitpulse watch

# 监控远程 GitHub 仓库
gitpulse remote https://github.com/gitstq/GitPulse-Pro
```

### 🧠 智能告警系统

- **频率异常检测**：基于滑动窗口算法，自动识别异常高频提交（如暴力推送）
- **关键词匹配**：自定义敏感关键词列表，触发即时告警（如 `password`、`secret`、`token`）
- **作者黑白名单**：精确控制告警范围，白名单成员操作静默，黑名单成员操作即时告警
- **多通道通知**：终端实时弹窗 + 日志持久化记录

```bash
# 配置告警规则
gitpulse alert --keyword "password,secret,token" --blacklist "bot-account"
```

### 🌡️ 活动热力图

- **多维度统计**：按 **小时 / 天 / 周 / 月** 四个维度聚合活动数据
- **终端原生渲染**：纯 ASCII 字符绘制热力图，完美适配任何终端环境
- **色彩梯度映射**：从 `░` 到 `█` 的密度梯度，直观展示活动强度

```bash
# 显示活动热力图
gitpulse heatmap --by hour
gitpulse heatmap --by week
```

### 📊 TUI 仪表盘

- **实时事件流**：滚动展示最新 Git 事件，支持暂停/继续
- **健康度评分**：综合提交频率、代码质量、协作活跃度计算仓库健康指数
- **Top 贡献者排行**：实时统计并展示贡献者排名

```bash
# 启动 TUI 仪表盘
gitpulse dashboard
```

### 📝 报告导出

- **多格式输出**：支持 **JSON**、**Markdown**、**终端彩色输出** 三种格式
- **灵活的时间范围**：支持按 `--since` / `--until` 筛选报告时间范围
- **结构化数据**：JSON 输出可直接对接下游分析工具

```bash
# 生成 JSON 格式报告
gitpulse report --format json --since "2025-01-01"

# 生成 Markdown 格式报告
gitpulse report --format markdown
```

### 📈 仓库统计

- **全面数据概览**：提交总数、活跃分支数、贡献者数量、代码行变更统计
- **趋势分析**：按时间维度展示活动趋势变化

```bash
# 显示仓库统计信息
gitpulse stats
```

---

## 🚀 快速开始

### 环境要求

| 项目 | 要求 |
|:---:|:---|
| **Python** | >= 3.8 |
| **Git** | >= 2.0 |
| **操作系统** | Linux / macOS / Windows |
| **外部依赖** | 无（零依赖设计） |

### 安装步骤

#### 方式一：从源码安装（推荐）

```bash
# 1. 克隆仓库
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro

# 2. 安装（无需 pip install 第三方包）
python setup.py install

# 3. 验证安装
gitpulse --version
```

#### 方式二：直接运行

```bash
# 克隆后直接运行，无需安装
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro
python gitpulse.py --help
```

#### 方式三：使用 pip 安装

```bash
pip install gitpulse-pro
```

### 一键运行

```bash
# 监控当前仓库（最常用）
gitpulse watch

# 查看仓库统计概览
gitpulse stats

# 启动交互式仪表盘
gitpulse dashboard
```

---

## 📖 详细使用指南

### 命令速查表

| 命令 | 说明 | 示例 |
|:---|:---|:---|
| `gitpulse watch` | 监控当前仓库实时活动 | `gitpulse watch --interval 5` |
| `gitpulse report` | 生成活动报告 | `gitpulse report --format json` |
| `gitpulse heatmap` | 显示活动热力图 | `gitpulse heatmap --by week` |
| `gitpulse alert` | 配置告警规则 | `gitpulse alert --keyword "secret"` |
| `gitpulse dashboard` | 启动 TUI 仪表盘 | `gitpulse dashboard` |
| `gitpulse stats` | 显示仓库统计信息 | `gitpulse stats --branch main` |
| `gitpulse remote <repo>` | 监控远程 GitHub 仓库 | `gitpulse remote owner/repo` |

### `gitpulse watch` — 实时监控

```bash
# 基础用法：监控当前仓库
gitpulse watch

# 自定义轮询间隔（秒）
gitpulse watch --interval 3

# 仅监控特定事件类型
gitpulse watch --events commit,merge

# 仅监控特定分支
gitpulse watch --branch main,develop

# 静默模式（仅记录日志，不输出到终端）
gitpulse watch --quiet
```

### `gitpulse report` — 活动报告

```bash
# 终端彩色输出（默认）
gitpulse report

# JSON 格式输出
gitpulse report --format json

# Markdown 格式输出
gitpulse report --format markdown

# 指定时间范围
gitpulse report --since "2025-01-01" --until "2025-12-31"

# 指定作者筛选
gitpulse report --author "zhangsan"

# 导出到文件
gitpulse report --format json --output report.json
```

### `gitpulse heatmap` — 活动热力图

```bash
# 按小时统计（默认）
gitpulse heatmap --by hour

# 按天统计
gitpulse heatmap --by day

# 按周统计
gitpulse heatmap --by week

# 按月统计
gitpulse heatmap --by month

# 指定年份
gitpulse heatmap --by month --year 2025
```

### `gitpulse alert` — 告警配置

```bash
# 添加关键词告警
gitpulse alert --keyword "password,secret,token,api_key"

# 设置作者黑名单
gitpulse alert --blacklist "suspicious-user,bot-account"

# 设置作者白名单（白名单内成员操作不触发告警）
gitpulse alert --whitelist "trusted-dev,ci-bot"

# 设置频率阈值（每分钟最大提交数）
gitpulse alert --freq-threshold 10

# 查看当前告警规则
gitpulse alert --show

# 使用配置文件
gitpulse alert --config config.yaml
```

### `gitpulse dashboard` — TUI 仪表盘

```bash
# 启动仪表盘
gitpulse dashboard

# 自定义刷新间隔
gitpulse dashboard --refresh 2

# 仅显示事件流
gitpulse dashboard --mode events

# 仅显示统计面板
gitpulse dashboard --mode stats
```

### `gitpulse remote` — 远程仓库监控

```bash
# 监控远程仓库（简写格式）
gitpulse remote gitstq/GitPulse-Pro

# 监控远程仓库（完整 URL）
gitpulse remote https://github.com/gitstq/GitPulse-Pro

# 设置轮询间隔
gitpulse remote gitstq/GitPulse-Pro --interval 60
```

### 配置文件

在项目根目录创建 `config.yaml` 文件进行持久化配置：

```yaml
# config.yaml 示例
watch:
  interval: 5          # 轮询间隔（秒）
  events:              # 监控的事件类型
    - commit
    - merge
    - branch
  branch:              # 监控的分支
    - main
    - develop

alert:
  keywords:
    - password
    - secret
    - token
    - api_key
  blacklist:
    - suspicious-user
  whitelist:
    - ci-bot
  freq_threshold: 10   # 频率阈值（次/分钟）

report:
  format: json         # 默认报告格式
  output: ./reports    # 报告输出目录

remote:
  interval: 60         # 远程监控轮询间隔（秒）
```

### 典型使用场景

#### 场景一：团队协作实时感知

```bash
# 团队成员在共享仓库中运行，实时感知队友提交
gitpulse watch --interval 3 --events commit,merge
```

#### 场景二：仓库安全审计

```bash
# 配置敏感关键词 + 黑名单，实时监控异常活动
gitpulse alert --keyword "password,secret,.env" --blacklist "unknown-user"
gitpulse watch --quiet
```

#### 场景三：周报数据生成

```bash
# 一键生成本周活动报告
gitpulse report --since "1 week ago" --format markdown --output weekly_report.md
```

#### 场景四：开源项目贡献分析

```bash
# 分析远程仓库贡献者活动
gitpulse remote gitstq/GitPulse-Pro
gitpulse heatmap --by week
gitpulse stats
```

---

## 💡 设计思路与迭代规划

### 设计理念

> **"让每一次 Git 操作都可见、可感知、可分析"**

GitPulse-Pro 的设计遵循以下核心原则：

| 原则 | 说明 |
|:---:|:---|
| 🪶 **极简主义** | 零外部依赖，一个文件即可运行，降低使用门槛 |
| 🔌 **可组合性** | 每个子命令独立可用，也可通过管道组合使用 |
| 🎨 **终端优先** | 所有输出针对终端优化，支持重定向和管道 |
| 🛡️ **安全默认** | 默认配置保守安全，不收集任何敏感信息 |

### 技术选型原因

| 技术决策 | 原因 |
|:---|:---|
| **纯 Python 标准库** | 消除依赖地狱，确保在任何 Python 环境中开箱即用 |
| **Git CLI 调用** | 相比 `libgit2` 等绑定，CLI 调用更稳定、兼容性更好 |
| **轮询模式** | 相比 `inotify`/`FSEvents`，轮询模式跨平台一致性最佳 |
| **YAML 配置** | 人类可读性强，适合复杂嵌套配置 |
| **ASCII 热力图** | 无需 GUI 依赖，在任何终端中均可渲染 |

### 后续迭代计划

#### v1.1 — 增强告警（计划中）

- 📧 邮件 / Webhook 通知集成
- 📊 告警历史记录与趋势分析
- 🔗 与 Slack / 飞书 / 钉钉 集成

#### v1.2 — 多平台扩展（规划中）

- 🔵 GitLab 仓库支持
- 🟠 Gitea / Gogs 支持
- 🟢 Bitbucket 支持

#### v2.0 — 智能分析（远景规划）

- 🤖 基于 ML 的异常检测模型
- 📈 代码质量趋势分析
- 🔄 与 CI/CD 管道深度集成
- 🌐 Web Dashboard 界面

---

## 📦 打包与部署指南

### 使用 setup.py 打包

```bash
# 1. 克隆仓库
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro

# 2. 构建 Source Distribution
python setup.py sdist

# 3. 构建 Wheel 包
pip install wheel
python setup.py bdist_wheel

# 构建产物位于 dist/ 目录
ls dist/
# gitpulse_pro-1.0.0-py3-none-any.whl
# gitpulse-pro-1.0.0.tar.gz
```

### 使用 PyInstaller 打包为可执行文件

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包为单文件可执行程序
pyinstaller --onefile --name gitpulse gitpulse.py

# 打包产物位于 dist/gitpulse（Linux/macOS）或 dist\gitpulse.exe（Windows）
```

### 部署方式

#### 方式一：pip 安装部署

```bash
# 从 PyPI 安装（发布后）
pip install gitpulse-pro

# 从本地 Wheel 安装
pip install dist/gitpulse_pro-1.0.0-py3-none-any.whl
```

#### 方式二：Docker 容器部署

```dockerfile
FROM python:3.8-slim
WORKDIR /app
COPY . .
RUN python setup.py install
ENTRYPOINT ["gitpulse"]
CMD ["watch"]
```

```bash
# 构建镜像
docker build -t gitpulse-pro .

# 运行容器
docker run -v $(pwd):/repo -w /repo gitpulse-pro watch
```

#### 方式三：CI/CD 集成

```yaml
# GitHub Actions 示例
- name: Install GitPulse-Pro
  run: pip install gitpulse-pro

- name: Generate Report
  run: gitpulse report --format json --output report.json

- name: Upload Report
  uses: actions/upload-artifact@v3
  with:
    name: gitpulse-report
    path: report.json
```

---

## 🤝 贡献指南

我们欢迎并感谢每一位贡献者！无论是提交 Bug、改进文档，还是贡献新功能，你的参与都让 GitPulse-Pro 变得更好。

### 贡献流程

```
Fork → Clone → Branch → Code → Test → Commit → Push → Pull Request
```

### 详细步骤

1. **Fork** 本仓库到你的 GitHub 账号
2. **Clone** 你 Fork 的仓库到本地

```bash
git clone https://github.com/YOUR_USERNAME/GitPulse-Pro.git
cd GitPulse-Pro
```

3. 创建**功能分支**

```bash
git checkout -b feature/your-feature-name
```

4. **编写代码**并确保通过所有测试

```bash
python -m pytest tests/
```

5. **提交代码**（遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范）

```bash
git commit -m "feat: add new feature description"
git commit -m "fix: resolve issue description"
git commit -m "docs: update README"
```

6. **推送**到你的 Fork 仓库

```bash
git push origin feature/your-feature-name
```

7. 创建 **Pull Request** 到 `main` 分支

### Commit Message 规范

| 类型 | 说明 | 示例 |
|:---|:---|:---|
| `feat` | 新功能 | `feat: add GitLab remote support` |
| `fix` | Bug 修复 | `fix: resolve heatmap rendering issue` |
| `docs` | 文档更新 | `docs: update installation guide` |
| `style` | 代码格式 | `style: format code with black` |
| `refactor` | 重构 | `refactor: optimize event polling logic` |
| `test` | 测试 | `test: add alert engine unit tests` |
| `chore` | 构建/工具 | `chore: update setup.py metadata` |

### Issue 反馈规则

提交 Issue 时，请尽量包含以下信息：

- **环境信息**：操作系统、Python 版本、Git 版本
- **复现步骤**：详细的操作步骤
- **期望行为**：你期望看到的结果
- **实际行为**：实际发生的结果
- **日志输出**：相关的错误日志或截图

### 代码规范

- 遵循 **PEP 8** 代码风格
- 所有公共函数必须包含 **docstring**
- 新功能必须附带对应的**单元测试**
- 保持 **零外部依赖**原则

---

## 📄 开源协议说明

本项目基于 **[MIT License](https://opensource.org/licenses/MIT)** 开源。

```
MIT License

Copyright (c) 2025 GitPulse-Pro Contributors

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

**这意味着：**

- ✅ 商业使用：允许在商业项目中使用
- ✅ 修改：允许修改源代码
- ✅ 分发：允许分发原始或修改后的版本
- ✅ 私人使用：允许在私人项目中使用
- ⚠️ 唯一要求：保留版权声明和 MIT 协议声明

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/GitPulse-Pro">GitPulse-Pro Contributors</a>
</p>

<p align="center">
  <b>如果这个项目对你有帮助，请给一个 ⭐ Star 支持一下！</b>
</p>

---
---

# 繁體中文

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/dependencies-zero-red.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/platform-linux%20%7C%20macOS%20%7C%20Win32-informational.svg" alt="Platform" />
</p>

<h1 align="center">🔥 GitPulse-Pro</h1>

<p align="center">
  <b>輕量級 Git 倉庫即時活動監控與智慧告警 CLI 引擎</b><br/>
  <i>零外部依賴 · 純 Python · 即時監控 · 智慧告警</i>
</p>

<p align="center">
  <a href="https://github.com/gitstq/GitPulse-Pro">GitHub</a> ·
  <a href="#快速開始">快速開始</a> ·
  <a href="#詳細使用指南">使用指南</a> ·
  <a href="#貢獻指南">貢獻</a>
</p>

---

> **語言 / Language**
> [简体中文](#) · [繁體中文](#繁體中文) · [English](#english)

---

## 📑 目錄

- [🎉 專案介紹](#-專案介紹)
- [✨ 核心特性](#-核心特性)
- [🚀 快速開始](#-快速開始)
- [📖 詳細使用指南](#-詳細使用指南)
- [💡 設計思路與迭代規劃](#-設計思路與迭代規劃)
- [📦 打包與部署指南](#-打包與部署指南)
- [🤝 貢獻指南](#-貢獻指南)
- [📄 開源協議說明](#-開源協議說明)

---

## 🎉 專案介紹

### 專案定位

**GitPulse-Pro** 是一款專為開發者打造的 **輕量級 Git 倉庫即時活動監控與智慧告警 CLI 引擎**。它像一台精密的「心電圖儀」，即時感知你的 Git 倉庫每一次脈搏跳動——無論是本地提交、分支變更，還是遠端倉庫的協作動態，一切盡在掌握。

### 核心價值

| 維度 | 說明 |
|:---:|:---|
| 🎯 **即時感知** | 毫秒級捕獲 Git 事件，告別資訊滯後 |
| 🧠 **智慧分析** | 內建異常檢測引擎，自動識別可疑活動 |
| 🪶 **極致輕量** | 零外部依賴，純 Python 標準函式庫實現 |
| 🎨 **終端美學** | 精心設計的 TUI 介面與 ASCII 熱力圖 |

### 解決的使用者痛點

- **團隊協作盲區**：多人協作時無法即時感知隊友的提交動態，程式碼衝突頻發
- **倉庫安全焦慮**：擔心異常推送、敏感檔案洩露，缺乏有效的即時監控手段
- **活動統計困難**：需要手動 `git log` 統計貢獻，效率低下且不夠直觀
- **工具鏈臃腫**：現有監控工具依賴繁重，安裝配置複雜，與 CI/CD 整合困難

### 自研差異化亮點

- 🔬 **零依賴架構**：僅使用 Python 標準函式庫（`subprocess`、`threading`、`json` 等），無需 `pip install` 任何第三方套件
- 🌡️ **終端原生熱力圖**：純 ASCII 字元渲染的活動熱力圖，無需 GUI 環境
- 📡 **本地+遠端雙模監控**：同時支援本地 `.git` 倉庫和遠端 GitHub 倉庫的即時監控
- ⚡ **智慧告警引擎**：基於滑動視窗的頻率異常檢測 + 關鍵字比對 + 作者黑白名單三重防護

### 靈感來源

靈感來源於日常開發中對倉庫活動感知的強烈需求——每次合併程式碼前的焦慮、每次部署後的忐忑，促使我們打造了這款「倉庫心跳監測器」。名字中的 **Pulse** 寓意每一次 Git 操作都是專案的一次心跳，而 **Pro** 代表我們對專業級監控體驗的追求。

---

## ✨ 核心特性

### 🔍 Git 事件監控引擎

- **本地倉庫監控**：透過 `git` 指令即時輪詢，捕獲 `commit`、`branch`、`tag`、`merge` 等事件
- **遠端倉庫監控**：支援直接監控 GitHub 遠端倉庫活動，無需本地 clone
- **多事件類型覆蓋**：完整支援所有 Git 事件類型的識別與分類

```bash
# 監控當前本地倉庫
gitpulse watch

# 監控遠端 GitHub 倉庫
gitpulse remote https://github.com/gitstq/GitPulse-Pro
```

### 🧠 智慧告警系統

- **頻率異常檢測**：基於滑動視窗演算法，自動識別異常高頻提交（如暴力推送）
- **關鍵字比對**：自訂敏感關鍵字清單，觸發即時告警（如 `password`、`secret`、`token`）
- **作者黑白名單**：精確控制告警範圍，白名單成員操作靜默，黑名單成員操作即時告警
- **多通道通知**：終端即時彈窗 + 日誌持久化記錄

```bash
# 配置告警規則
gitpulse alert --keyword "password,secret,token" --blacklist "bot-account"
```

### 🌡️ 活動熱力圖

- **多維度統計**：按 **小時 / 天 / 週 / 月** 四個維度聚合活動資料
- **終端原生渲染**：純 ASCII 字元繪製熱力圖，完美適配任何終端環境
- **色彩梯度映射**：從 `░` 到 `█` 的密度梯度，直觀展示活動強度

```bash
# 顯示活動熱力圖
gitpulse heatmap --by hour
gitpulse heatmap --by week
```

### 📊 TUI 儀表板

- **即時事件流**：滾動展示最新 Git 事件，支援暫停/繼續
- **健康度評分**：綜合提交頻率、程式碼品質、協作活躍度計算倉庫健康指數
- **Top 貢獻者排行**：即時統計並展示貢獻者排名

```bash
# 啟動 TUI 儀表板
gitpulse dashboard
```

### 📝 報告匯出

- **多格式輸出**：支援 **JSON**、**Markdown**、**終端彩色輸出** 三種格式
- **彈性的時間範圍**：支援按 `--since` / `--until` 篩選報告時間範圍
- **結構化資料**：JSON 輸出可直接對接下游分析工具

```bash
# 產生 JSON 格式報告
gitpulse report --format json --since "2025-01-01"

# 產生 Markdown 格式報告
gitpulse report --format markdown
```

### 📈 倉庫統計

- **全面資料概覽**：提交總數、活躍分支數、貢獻者數量、程式碼行變更統計
- **趨勢分析**：按時間維度展示活動趨勢變化

```bash
# 顯示倉庫統計資訊
gitpulse stats
```

---

## 🚀 快速開始

### 環境要求

| 項目 | 要求 |
|:---:|:---|
| **Python** | >= 3.8 |
| **Git** | >= 2.0 |
| **作業系統** | Linux / macOS / Windows |
| **外部依賴** | 無（零依賴設計） |

### 安裝步驟

#### 方式一：從原始碼安裝（推薦）

```bash
# 1. 複製倉庫
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro

# 2. 安裝（無需 pip install 第三方套件）
python setup.py install

# 3. 驗證安裝
gitpulse --version
```

#### 方式二：直接執行

```bash
# 複製後直接執行，無需安裝
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro
python gitpulse.py --help
```

#### 方式三：使用 pip 安裝

```bash
pip install gitpulse-pro
```

### 一鍵執行

```bash
# 監控當前倉庫（最常用）
gitpulse watch

# 查看倉庫統計概覽
gitpulse stats

# 啟動互動式儀表板
gitpulse dashboard
```

---

## 📖 詳細使用指南

### 指令速查表

| 指令 | 說明 | 範例 |
|:---|:---|:---|
| `gitpulse watch` | 監控當前倉庫即時活動 | `gitpulse watch --interval 5` |
| `gitpulse report` | 產生活動報告 | `gitpulse report --format json` |
| `gitpulse heatmap` | 顯示活動熱力圖 | `gitpulse heatmap --by week` |
| `gitpulse alert` | 配置告警規則 | `gitpulse alert --keyword "secret"` |
| `gitpulse dashboard` | 啟動 TUI 儀表板 | `gitpulse dashboard` |
| `gitpulse stats` | 顯示倉庫統計資訊 | `gitpulse stats --branch main` |
| `gitpulse remote <repo>` | 監控遠端 GitHub 倉庫 | `gitpulse remote owner/repo` |

### `gitpulse watch` — 即時監控

```bash
# 基礎用法：監控當前倉庫
gitpulse watch

# 自訂輪詢間隔（秒）
gitpulse watch --interval 3

# 僅監控特定事件類型
gitpulse watch --events commit,merge

# 僅監控特定分支
gitpulse watch --branch main,develop

# 靜默模式（僅記錄日誌，不輸出到終端）
gitpulse watch --quiet
```

### `gitpulse report` — 活動報告

```bash
# 終端彩色輸出（預設）
gitpulse report

# JSON 格式輸出
gitpulse report --format json

# Markdown 格式輸出
gitpulse report --format markdown

# 指定時間範圍
gitpulse report --since "2025-01-01" --until "2025-12-31"

# 指定作者篩選
gitpulse report --author "zhangsan"

# 匯出到檔案
gitpulse report --format json --output report.json
```

### `gitpulse heatmap` — 活動熱力圖

```bash
# 按小時統計（預設）
gitpulse heatmap --by hour

# 按天統計
gitpulse heatmap --by day

# 按週統計
gitpulse heatmap --by week

# 按月統計
gitpulse heatmap --by month

# 指定年份
gitpulse heatmap --by month --year 2025
```

### `gitpulse alert` — 告警配置

```bash
# 新增關鍵字告警
gitpulse alert --keyword "password,secret,token,api_key"

# 設定作者黑名單
gitpulse alert --blacklist "suspicious-user,bot-account"

# 設定作者白名單（白名單內成員操作不觸發告警）
gitpulse alert --whitelist "trusted-dev,ci-bot"

# 設定頻率閾值（每分鐘最大提交數）
gitpulse alert --freq-threshold 10

# 查看當前告警規則
gitpulse alert --show

# 使用配置檔案
gitpulse alert --config config.yaml
```

### `gitpulse dashboard` — TUI 儀表板

```bash
# 啟動儀表板
gitpulse dashboard

# 自訂重新整理間隔
gitpulse dashboard --refresh 2

# 僅顯示事件流
gitpulse dashboard --mode events

# 僅顯示統計面板
gitpulse dashboard --mode stats
```

### `gitpulse remote` — 遠端倉庫監控

```bash
# 監控遠端倉庫（簡寫格式）
gitpulse remote gitstq/GitPulse-Pro

# 監控遠端倉庫（完整 URL）
gitpulse remote https://github.com/gitstq/GitPulse-Pro

# 設定輪詢間隔
gitpulse remote gitstq/GitPulse-Pro --interval 60
```

### 配置檔案

在專案根目錄建立 `config.yaml` 檔案進行持久化配置：

```yaml
# config.yaml 範例
watch:
  interval: 5          # 輪詢間隔（秒）
  events:              # 監控的事件類型
    - commit
    - merge
    - branch
  branch:              # 監控的分支
    - main
    - develop

alert:
  keywords:
    - password
    - secret
    - token
    - api_key
  blacklist:
    - suspicious-user
  whitelist:
    - ci-bot
  freq_threshold: 10   # 頻率閾值（次/分鐘）

report:
  format: json         # 預設報告格式
  output: ./reports    # 報告輸出目錄

remote:
  interval: 60         # 遠端監控輪詢間隔（秒）
```

### 典型使用場景

#### 場景一：團隊協作即時感知

```bash
# 團隊成員在共享倉庫中執行，即時感知隊友提交
gitpulse watch --interval 3 --events commit,merge
```

#### 場景二：倉庫安全稽核

```bash
# 配置敏感關鍵字 + 黑名單，即時監控異常活動
gitpulse alert --keyword "password,secret,.env" --blacklist "unknown-user"
gitpulse watch --quiet
```

#### 場景三：週報資料產生

```bash
# 一鍵產生本週活動報告
gitpulse report --since "1 week ago" --format markdown --output weekly_report.md
```

#### 場景四：開源專案貢獻分析

```bash
# 分析遠端倉庫貢獻者活動
gitpulse remote gitstq/GitPulse-Pro
gitpulse heatmap --by week
gitpulse stats
```

---

## 💡 設計思路與迭代規劃

### 設計理念

> **「讓每一次 Git 操作都可見、可感知、可分析」**

GitPulse-Pro 的設計遵循以下核心原則：

| 原則 | 說明 |
|:---:|:---|
| 🪶 **極簡主義** | 零外部依賴，一個檔案即可執行，降低使用門檻 |
| 🔌 **可組合性** | 每個子指令獨立可用，也可透過管道組合使用 |
| 🎨 **終端優先** | 所有輸出針對終端最佳化，支援重新導向和管道 |
| 🛡️ **安全預設** | 預設配置保守安全，不收集任何敏感資訊 |

### 技術選型原因

| 技術決策 | 原因 |
|:---|:---|
| **純 Python 標準函式庫** | 消除依賴地獄，確保在任何 Python 環境中開箱即用 |
| **Git CLI 呼叫** | 相比 `libgit2` 等綁定，CLI 呼叫更穩定、相容性更好 |
| **輪詢模式** | 相比 `inotify`/`FSEvents`，輪詢模式跨平台一致性最佳 |
| **YAML 配置** | 人類可讀性強，適合複雜巢狀配置 |
| **ASCII 熱力圖** | 無需 GUI 依賴，在任何終端中均可渲染 |

### 後續迭代計畫

#### v1.1 — 增強告警（計畫中）

- 📧 郵件 / Webhook 通知整合
- 📊 告警歷史記錄與趨勢分析
- 🔗 與 Slack / 飛書 / 釘釘 整合

#### v1.2 — 多平台擴展（規劃中）

- 🔵 GitLab 倉庫支援
- 🟠 Gitea / Gogs 支援
- 🟢 Bitbucket 支援

#### v2.0 — 智慧分析（遠景規劃）

- 🤖 基於 ML 的異常檢測模型
- 📈 程式碼品質趨勢分析
- 🔄 與 CI/CD 管道深度整合
- 🌐 Web Dashboard 介面

---

## 📦 打包與部署指南

### 使用 setup.py 打包

```bash
# 1. 複製倉庫
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro

# 2. 建構 Source Distribution
python setup.py sdist

# 3. 建構 Wheel 套件
pip install wheel
python setup.py bdist_wheel

# 建構產物位於 dist/ 目錄
ls dist/
# gitpulse_pro-1.0.0-py3-none-any.whl
# gitpulse-pro-1.0.0.tar.gz
```

### 使用 PyInstaller 打包為可執行檔

```bash
# 安裝 PyInstaller
pip install pyinstaller

# 打包為單檔可執行程式
pyinstaller --onefile --name gitpulse gitpulse.py

# 打包產物位於 dist/gitpulse（Linux/macOS）或 dist\gitpulse.exe（Windows）
```

### 部署方式

#### 方式一：pip 安裝部署

```bash
# 從 PyPI 安裝（發布後）
pip install gitpulse-pro

# 從本地 Wheel 安裝
pip install dist/gitpulse_pro-1.0.0-py3-none-any.whl
```

#### 方式二：Docker 容器部署

```dockerfile
FROM python:3.8-slim
WORKDIR /app
COPY . .
RUN python setup.py install
ENTRYPOINT ["gitpulse"]
CMD ["watch"]
```

```bash
# 建構映像
docker build -t gitpulse-pro .

# 執行容器
docker run -v $(pwd):/repo -w /repo gitpulse-pro watch
```

#### 方式三：CI/CD 整合

```yaml
# GitHub Actions 範例
- name: Install GitPulse-Pro
  run: pip install gitpulse-pro

- name: Generate Report
  run: gitpulse report --format json --output report.json

- name: Upload Report
  uses: actions/upload-artifact@v3
  with:
    name: gitpulse-report
    path: report.json
```

---

## 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！無論是提交 Bug、改進文件，還是貢獻新功能，你的參與都讓 GitPulse-Pro 變得更好。

### 貢獻流程

```
Fork → Clone → Branch → Code → Test → Commit → Push → Pull Request
```

### 詳細步驟

1. **Fork** 本倉庫到你的 GitHub 帳號
2. **Clone** 你 Fork 的倉庫到本地

```bash
git clone https://github.com/YOUR_USERNAME/GitPulse-Pro.git
cd GitPulse-Pro
```

3. 建立**功能分支**

```bash
git checkout -b feature/your-feature-name
```

4. **撰寫程式碼**並確保通過所有測試

```bash
python -m pytest tests/
```

5. **提交程式碼**（遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範）

```bash
git commit -m "feat: add new feature description"
git commit -m "fix: resolve issue description"
git commit -m "docs: update README"
```

6. **推送**到你的 Fork 倉庫

```bash
git push origin feature/your-feature-name
```

7. 建立 **Pull Request** 到 `main` 分支

### Commit Message 規範

| 類型 | 說明 | 範例 |
|:---|:---|:---|
| `feat` | 新功能 | `feat: add GitLab remote support` |
| `fix` | Bug 修復 | `fix: resolve heatmap rendering issue` |
| `docs` | 文件更新 | `docs: update installation guide` |
| `style` | 程式碼格式 | `style: format code with black` |
| `refactor` | 重構 | `refactor: optimize event polling logic` |
| `test` | 測試 | `test: add alert engine unit tests` |
| `chore` | 建構/工具 | `chore: update setup.py metadata` |

### Issue 回饋規則

提交 Issue 時，請盡量包含以下資訊：

- **環境資訊**：作業系統、Python 版本、Git 版本
- **重現步驟**：詳細的操作步驟
- **期望行為**：你期望看到的結果
- **實際行為**：實際發生的結果
- **日誌輸出**：相關的錯誤日誌或截圖

### 程式碼規範

- 遵循 **PEP 8** 程式碼風格
- 所有公共函式必須包含 **docstring**
- 新功能必須附帶對應的**單元測試**
- 保持 **零外部依賴**原則

---

## 📄 開源協議說明

本專案基於 **[MIT License](https://opensource.org/licenses/MIT)** 開源。

```
MIT License

Copyright (c) 2025 GitPulse-Pro Contributors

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

**這意味著：**

- ✅ 商業使用：允許在商業專案中使用
- ✅ 修改：允許修改原始碼
- ✅ 分發：允許分發原始或修改後的版本
- ✅ 私人使用：允許在私人專案中使用
- ⚠️ 唯一要求：保留版權宣告和 MIT 協議宣告

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/GitPulse-Pro">GitPulse-Pro Contributors</a>
</p>

<p align="center">
  <b>如果這個專案對你有幫助，請給一個 ⭐ Star 支援一下！</b>
</p>

---
---

# English

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/dependencies-zero-red.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/platform-linux%20%7C%20macOS%20%7C%20Win32-informational.svg" alt="Platform" />
</p>

<h1 align="center">🔥 GitPulse-Pro</h1>

<p align="center">
  <b>Lightweight Real-time Git Repository Activity Monitor & Smart Alerting CLI Engine</b><br/>
  <i>Zero external dependencies · Pure Python · Real-time monitoring · Smart alerting</i>
</p>

<p align="center">
  <a href="https://github.com/gitstq/GitPulse-Pro">GitHub</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#detailed-usage-guide">Usage Guide</a> ·
  <a href="#contributing">Contributing</a>
</p>

---

> **Language**
> [简体中文](#) · [繁體中文](#繁體中文) · [English](#english)

---

## 📑 Table of Contents

- [🎉 Project Introduction](#-project-introduction)
- [✨ Core Features](#-core-features)
- [🚀 Quick Start](#-quick-start)
- [📖 Detailed Usage Guide](#-detailed-usage-guide)
- [💡 Design Philosophy & Roadmap](#-design-philosophy--roadmap)
- [📦 Packaging & Deployment Guide](#-packaging--deployment-guide)
- [🤝 Contributing Guide](#-contributing-guide)
- [📄 License](#-license)

---

## 🎉 Project Introduction

### Project Positioning

**GitPulse-Pro** is a **lightweight real-time Git repository activity monitor and smart alerting CLI engine** built specifically for developers. It acts as a precision "ECG monitor" that senses every pulse of your Git repository in real time — whether it's local commits, branch changes, or remote repository collaboration dynamics, everything is under control.

### Core Value

| Dimension | Description |
|:---:|:---|
| 🎯 **Real-time Awareness** | Millisecond-level Git event capture, eliminating information lag |
| 🧠 **Intelligent Analysis** | Built-in anomaly detection engine for automatic suspicious activity identification |
| 🪶 **Ultra Lightweight** | Zero external dependencies, implemented with pure Python standard library |
| 🎨 **Terminal Aesthetics** | Carefully designed TUI interface and ASCII heatmaps |

### Pain Points Addressed

- **Team Collaboration Blind Spots**: Unable to sense teammates' commit activities in real-time during multi-person collaboration, leading to frequent code conflicts
- **Repository Security Anxiety**: Concerns about abnormal pushes, sensitive file leaks, and lack of effective real-time monitoring
- **Activity Statistics Difficulty**: Manual `git log` for contribution statistics is inefficient and unintuitive
- **Bloated Toolchains**: Existing monitoring tools have heavy dependencies, complex installation and configuration, and difficult CI/CD integration

### Differentiating Highlights

- 🔬 **Zero-Dependency Architecture**: Uses only Python standard library (`subprocess`, `threading`, `json`, etc.), no `pip install` of any third-party packages required
- 🌡️ **Native Terminal Heatmaps**: Pure ASCII character rendered activity heatmaps, no GUI environment needed
- 📡 **Local + Remote Dual-Mode Monitoring**: Simultaneous support for local `.git` repositories and remote GitHub repository real-time monitoring
- ⚡ **Smart Alert Engine**: Sliding window-based frequency anomaly detection + keyword matching + author whitelist/blacklist triple protection

### Inspiration

Inspired by the strong need for repository activity awareness in daily development — the anxiety before every code merge, the unease after every deployment, drove us to create this "repository heartbeat monitor." The name **Pulse** signifies that every Git operation is a heartbeat of the project, and **Pro** represents our pursuit of a professional-grade monitoring experience.

---

## ✨ Core Features

### 🔍 Git Event Monitoring Engine

- **Local Repository Monitoring**: Real-time polling via `git` commands to capture `commit`, `branch`, `tag`, `merge` and other events
- **Remote Repository Monitoring**: Direct monitoring of GitHub remote repository activities without local clone
- **Multi-Event Type Coverage**: Complete support for identification and classification of all Git event types

```bash
# Monitor current local repository
gitpulse watch

# Monitor remote GitHub repository
gitpulse remote https://github.com/gitstq/GitPulse-Pro
```

### 🧠 Smart Alert System

- **Frequency Anomaly Detection**: Sliding window algorithm to automatically identify abnormally high-frequency commits (e.g., force pushes)
- **Keyword Matching**: Custom sensitive keyword lists for instant alerts (e.g., `password`, `secret`, `token`)
- **Author Whitelist/Blacklist**: Precise alert scope control — whitelist members operate silently, blacklist members trigger instant alerts
- **Multi-Channel Notifications**: Real-time terminal popups + persistent log recording

```bash
# Configure alert rules
gitpulse alert --keyword "password,secret,token" --blacklist "bot-account"
```

### 🌡️ Activity Heatmap

- **Multi-Dimensional Statistics**: Activity data aggregation across **hour / day / week / month** dimensions
- **Native Terminal Rendering**: Pure ASCII character heatmaps, perfectly adapted to any terminal environment
- **Color Gradient Mapping**: Density gradient from `░` to `█` for intuitive activity intensity visualization

```bash
# Display activity heatmap
gitpulse heatmap --by hour
gitpulse heatmap --by week
```

### 📊 TUI Dashboard

- **Real-time Event Stream**: Scrolling display of latest Git events with pause/resume support
- **Health Score**: Repository health index calculated from commit frequency, code quality, and collaboration activity
- **Top Contributors Ranking**: Real-time statistics and contributor ranking display

```bash
# Launch TUI dashboard
gitpulse dashboard
```

### 📝 Report Export

- **Multi-Format Output**: Support for **JSON**, **Markdown**, and **colorful terminal output** formats
- **Flexible Time Range**: Report filtering by `--since` / `--until` time range
- **Structured Data**: JSON output can directly interface with downstream analysis tools

```bash
# Generate JSON format report
gitpulse report --format json --since "2025-01-01"

# Generate Markdown format report
gitpulse report --format markdown
```

### 📈 Repository Statistics

- **Comprehensive Data Overview**: Total commits, active branches, contributor count, lines of code change statistics
- **Trend Analysis**: Activity trend visualization across time dimensions

```bash
# Display repository statistics
gitpulse stats
```

---

## 🚀 Quick Start

### Prerequisites

| Item | Requirement |
|:---:|:---|
| **Python** | >= 3.8 |
| **Git** | >= 2.0 |
| **Operating System** | Linux / macOS / Windows |
| **External Dependencies** | None (zero-dependency design) |

### Installation

#### Method 1: Install from Source (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro

# 2. Install (no third-party pip packages needed)
python setup.py install

# 3. Verify installation
gitpulse --version
```

#### Method 2: Run Directly

```bash
# Clone and run directly, no installation needed
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro
python gitpulse.py --help
```

#### Method 3: Install via pip

```bash
pip install gitpulse-pro
```

### Quick Run

```bash
# Monitor current repository (most common)
gitpulse watch

# View repository statistics overview
gitpulse stats

# Launch interactive dashboard
gitpulse dashboard
```

---

## 📖 Detailed Usage Guide

### Command Reference

| Command | Description | Example |
|:---|:---|:---|
| `gitpulse watch` | Monitor current repository real-time activity | `gitpulse watch --interval 5` |
| `gitpulse report` | Generate activity report | `gitpulse report --format json` |
| `gitpulse heatmap` | Display activity heatmap | `gitpulse heatmap --by week` |
| `gitpulse alert` | Configure alert rules | `gitpulse alert --keyword "secret"` |
| `gitpulse dashboard` | Launch TUI dashboard | `gitpulse dashboard` |
| `gitpulse stats` | Display repository statistics | `gitpulse stats --branch main` |
| `gitpulse remote <repo>` | Monitor remote GitHub repository | `gitpulse remote owner/repo` |

### `gitpulse watch` — Real-time Monitoring

```bash
# Basic usage: monitor current repository
gitpulse watch

# Custom polling interval (seconds)
gitpulse watch --interval 3

# Monitor specific event types only
gitpulse watch --events commit,merge

# Monitor specific branches only
gitpulse watch --branch main,develop

# Quiet mode (log only, no terminal output)
gitpulse watch --quiet
```

### `gitpulse report` — Activity Reports

```bash
# Colorful terminal output (default)
gitpulse report

# JSON format output
gitpulse report --format json

# Markdown format output
gitpulse report --format markdown

# Specify time range
gitpulse report --since "2025-01-01" --until "2025-12-31"

# Filter by author
gitpulse report --author "zhangsan"

# Export to file
gitpulse report --format json --output report.json
```

### `gitpulse heatmap` — Activity Heatmap

```bash
# By hour (default)
gitpulse heatmap --by hour

# By day
gitpulse heatmap --by day

# By week
gitpulse heatmap --by week

# By month
gitpulse heatmap --by month

# Specify year
gitpulse heatmap --by month --year 2025
```

### `gitpulse alert` — Alert Configuration

```bash
# Add keyword alerts
gitpulse alert --keyword "password,secret,token,api_key"

# Set author blacklist
gitpulse alert --blacklist "suspicious-user,bot-account"

# Set author whitelist (whitelisted members won't trigger alerts)
gitpulse alert --whitelist "trusted-dev,ci-bot"

# Set frequency threshold (max commits per minute)
gitpulse alert --freq-threshold 10

# View current alert rules
gitpulse alert --show

# Use configuration file
gitpulse alert --config config.yaml
```

### `gitpulse dashboard` — TUI Dashboard

```bash
# Launch dashboard
gitpulse dashboard

# Custom refresh interval
gitpulse dashboard --refresh 2

# Events stream only
gitpulse dashboard --mode events

# Statistics panel only
gitpulse dashboard --mode stats
```

### `gitpulse remote` — Remote Repository Monitoring

```bash
# Monitor remote repository (shorthand)
gitpulse remote gitstq/GitPulse-Pro

# Monitor remote repository (full URL)
gitpulse remote https://github.com/gitstq/GitPulse-Pro

# Set polling interval
gitpulse remote gitstq/GitPulse-Pro --interval 60
```

### Configuration File

Create a `config.yaml` file in the project root directory for persistent configuration:

```yaml
# config.yaml example
watch:
  interval: 5          # Polling interval (seconds)
  events:              # Event types to monitor
    - commit
    - merge
    - branch
  branch:              # Branches to monitor
    - main
    - develop

alert:
  keywords:
    - password
    - secret
    - token
    - api_key
  blacklist:
    - suspicious-user
  whitelist:
    - ci-bot
  freq_threshold: 10   # Frequency threshold (per minute)

report:
  format: json         # Default report format
  output: ./reports    # Report output directory

remote:
  interval: 60         # Remote monitoring polling interval (seconds)
```

### Typical Use Cases

#### Use Case 1: Team Collaboration Awareness

```bash
# Team members run in shared repository for real-time commit awareness
gitpulse watch --interval 3 --events commit,merge
```

#### Use Case 2: Repository Security Audit

```bash
# Configure sensitive keywords + blacklist for real-time anomaly monitoring
gitpulse alert --keyword "password,secret,.env" --blacklist "unknown-user"
gitpulse watch --quiet
```

#### Use Case 3: Weekly Report Generation

```bash
# One-click weekly activity report
gitpulse report --since "1 week ago" --format markdown --output weekly_report.md
```

#### Use Case 4: Open Source Contribution Analysis

```bash
# Analyze remote repository contributor activity
gitpulse remote gitstq/GitPulse-Pro
gitpulse heatmap --by week
gitpulse stats
```

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

> **"Make every Git operation visible, perceptible, and analyzable"**

GitPulse-Pro follows these core design principles:

| Principle | Description |
|:---:|:---|
| 🪶 **Minimalism** | Zero external dependencies, single-file execution, lowering the barrier to entry |
| 🔌 **Composability** | Each subcommand works independently or can be composed via pipes |
| 🎨 **Terminal-First** | All output optimized for terminals, supporting redirection and piping |
| 🛡️ **Secure by Default** | Conservative default configuration, no sensitive information collected |

### Technical Decisions

| Decision | Rationale |
|:---|:---|
| **Pure Python Standard Library** | Eliminates dependency hell, ensures works out-of-the-box in any Python environment |
| **Git CLI Invocation** | More stable and compatible than `libgit2` bindings |
| **Polling Mode** | Best cross-platform consistency compared to `inotify`/`FSEvents` |
| **YAML Configuration** | Human-readable, suitable for complex nested configurations |
| **ASCII Heatmaps** | No GUI dependency, renders in any terminal |

### Roadmap

#### v1.1 — Enhanced Alerting (Planned)

- 📧 Email / Webhook notification integration
- 📊 Alert history and trend analysis
- 🔗 Slack / Feishu / DingTalk integration

#### v1.2 — Multi-Platform Extension (In Planning)

- 🔵 GitLab repository support
- 🟠 Gitea / Gogs support
- 🟢 Bitbucket support

#### v2.0 — Intelligent Analysis (Long-term Vision)

- 🤖 ML-based anomaly detection model
- 📈 Code quality trend analysis
- 🔄 Deep CI/CD pipeline integration
- 🌐 Web Dashboard interface

---

## 📦 Packaging & Deployment Guide

### Building with setup.py

```bash
# 1. Clone the repository
git clone https://github.com/gitstq/GitPulse-Pro.git
cd GitPulse-Pro

# 2. Build Source Distribution
python setup.py sdist

# 3. Build Wheel package
pip install wheel
python setup.py bdist_wheel

# Build artifacts are in the dist/ directory
ls dist/
# gitpulse_pro-1.0.0-py3-none-any.whl
# gitpulse-pro-1.0.0.tar.gz
```

### Packaging as Executable with PyInstaller

```bash
# Install PyInstaller
pip install pyinstaller

# Package as single-file executable
pyinstaller --onefile --name gitpulse gitpulse.py

# Build artifact at dist/gitpulse (Linux/macOS) or dist\gitpulse.exe (Windows)
```

### Deployment Methods

#### Method 1: pip Installation

```bash
# Install from PyPI (after release)
pip install gitpulse-pro

# Install from local Wheel
pip install dist/gitpulse_pro-1.0.0-py3-none-any.whl
```

#### Method 2: Docker Container Deployment

```dockerfile
FROM python:3.8-slim
WORKDIR /app
COPY . .
RUN python setup.py install
ENTRYPOINT ["gitpulse"]
CMD ["watch"]
```

```bash
# Build image
docker build -t gitpulse-pro .

# Run container
docker run -v $(pwd):/repo -w /repo gitpulse-pro watch
```

#### Method 3: CI/CD Integration

```yaml
# GitHub Actions example
- name: Install GitPulse-Pro
  run: pip install gitpulse-pro

- name: Generate Report
  run: gitpulse report --format json --output report.json

- name: Upload Report
  uses: actions/upload-artifact@v3
  with:
    name: gitpulse-report
    path: report.json
```

---

## 🤝 Contributing Guide

We welcome and appreciate every contributor! Whether it's submitting bugs, improving documentation, or contributing new features, your participation makes GitPulse-Pro better.

### Contribution Workflow

```
Fork → Clone → Branch → Code → Test → Commit → Push → Pull Request
```

### Detailed Steps

1. **Fork** this repository to your GitHub account
2. **Clone** your forked repository locally

```bash
git clone https://github.com/YOUR_USERNAME/GitPulse-Pro.git
cd GitPulse-Pro
```

3. Create a **feature branch**

```bash
git checkout -b feature/your-feature-name
```

4. **Write code** and ensure all tests pass

```bash
python -m pytest tests/
```

5. **Commit code** (following [Conventional Commits](https://www.conventionalcommits.org/) specification)

```bash
git commit -m "feat: add new feature description"
git commit -m "fix: resolve issue description"
git commit -m "docs: update README"
```

6. **Push** to your forked repository

```bash
git push origin feature/your-feature-name
```

7. Create a **Pull Request** to the `main` branch

### Commit Message Convention

| Type | Description | Example |
|:---|:---|:---|
| `feat` | New feature | `feat: add GitLab remote support` |
| `fix` | Bug fix | `fix: resolve heatmap rendering issue` |
| `docs` | Documentation update | `docs: update installation guide` |
| `style` | Code formatting | `style: format code with black` |
| `refactor` | Refactoring | `refactor: optimize event polling logic` |
| `test` | Tests | `test: add alert engine unit tests` |
| `chore` | Build/tooling | `chore: update setup.py metadata` |

### Issue Reporting Guidelines

When submitting an issue, please include the following information:

- **Environment**: Operating system, Python version, Git version
- **Reproduction Steps**: Detailed step-by-step instructions
- **Expected Behavior**: What you expected to happen
- **Actual Behavior**: What actually happened
- **Log Output**: Relevant error logs or screenshots

### Code Standards

- Follow **PEP 8** code style
- All public functions must include **docstrings**
- New features must include corresponding **unit tests**
- Maintain the **zero external dependency** principle

---

## 📄 License

This project is licensed under the **[MIT License](https://opensource.org/licenses/MIT)**.

```
MIT License

Copyright (c) 2025 GitPulse-Pro Contributors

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

**This means:**

- ✅ Commercial use: Allowed in commercial projects
- ✅ Modification: Source code may be modified
- ✅ Distribution: Original or modified versions may be distributed
- ✅ Private use: Allowed in private projects
- ⚠️ Only requirement: Preserve copyright notice and MIT license declaration

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/GitPulse-Pro">GitPulse-Pro Contributors</a>
</p>

<p align="center">
  <b>If you find this project helpful, please give it a ⭐ Star!</b>
</p>
