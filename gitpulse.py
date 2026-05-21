#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitPulse - Git仓库实时活动监控与智能告警CLI引擎
GitPulse - A lightweight Git repository real-time activity monitoring and intelligent alerting CLI engine

零外部依赖，仅使用Python标准库。
Zero external dependencies, using only Python standard library.

作者 / Author: GitPulse Team
许可证 / License: MIT
"""

from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import json
import os
import re
import signal
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


# ============================================================================
# 常量定义 / Constants
# ============================================================================

VERSION = "1.0.0"
APP_NAME = "GitPulse"

# 颜色代码 / ANSI color codes
class Colors:
    """终端颜色常量 / Terminal color constants"""
    RESET = "\033[0m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    @staticmethod
    def disable() -> None:
        """禁用颜色输出 / Disable color output"""
        Colors.RESET = ""
        Colors.RED = ""
        Colors.GREEN = ""
        Colors.YELLOW = ""
        Colors.BLUE = ""
        Colors.MAGENTA = ""
        Colors.CYAN = ""
        Colors.WHITE = ""
        Colors.BOLD = ""
        Colors.DIM = ""


# 热力图颜色梯度 / Heatmap color gradient
HEATMAP_CHARS = [" ", ".", ":", "+", "*", "#", "%", "@"]
HEATMAP_COLORS = [
    Colors.DIM, Colors.CYAN, Colors.CYAN, Colors.GREEN,
    Colors.YELLOW, Colors.YELLOW, Colors.RED, Colors.RED
]

# GitHub API 常量 / GitHub API constants
GITHUB_API_BASE = "https://api.github.com"
GITHUB_EVENTS_ENDPOINT = "/repos/{owner}/{repo}/events"
GITHUB_RATE_LIMIT_ENDPOINT = "/rate_limit"

# 默认配置 / Default configuration
DEFAULT_POLL_INTERVAL = 5  # 轮询间隔（秒）/ Poll interval in seconds
DEFAULT_ALERT_SILENCE = 300  # 告警静默期（秒）/ Alert silence period in seconds
DEFAULT_CACHE_SIZE = 1000  # 事件缓存大小 / Event cache size
DEFAULT_HEATMAP_DAYS = 30  # 热力图默认天数 / Default heatmap days


# ============================================================================
# 数据模型 / Data Models
# ============================================================================

class EventType(Enum):
    """事件类型枚举 / Event type enumeration"""
    COMMIT = "commit"
    BRANCH = "branch"
    TAG = "tag"
    PULL_REQUEST = "pull_request"
    ISSUE = "issue"
    RELEASE = "release"
    UNKNOWN = "unknown"


class AlertLevel(Enum):
    """告警级别枚举 / Alert level enumeration"""
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


@dataclass
class GitEvent:
    """
    Git事件数据模型 / Git event data model
    表示一个Git仓库事件，包含类型、作者、时间等信息。
    Represents a Git repository event with type, author, timestamp, etc.
    """
    event_type: EventType
    event_id: str
    author: str
    timestamp: datetime.datetime
    message: str = ""
    branch: str = ""
    repo_path: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典 / Convert to dictionary"""
        return {
            "event_type": self.event_type.value,
            "event_id": self.event_id,
            "author": self.author,
            "timestamp": self.timestamp.isoformat(),
            "message": self.message,
            "branch": self.branch,
            "repo_path": self.repo_path,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GitEvent":
        """从字典创建 / Create from dictionary"""
        return cls(
            event_type=EventType(data.get("event_type", "unknown")),
            event_id=data.get("event_id", ""),
            author=data.get("author", "unknown"),
            timestamp=datetime.datetime.fromisoformat(data["timestamp"])
            if isinstance(data.get("timestamp"), str)
            else data.get("timestamp", datetime.datetime.now()),
            message=data.get("message", ""),
            branch=data.get("branch", ""),
            repo_path=data.get("repo_path", ""),
            metadata=data.get("metadata", {}),
        )


@dataclass
class AlertRule:
    """
    告警规则数据模型 / Alert rule data model
    定义触发告警的条件和对应的告警级别。
    Defines conditions for triggering alerts and corresponding alert levels.
    """
    name: str
    level: AlertLevel
    condition: str  # 条件表达式 / Condition expression
    enabled: bool = True
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典 / Convert to dictionary"""
        return {
            "name": self.name,
            "level": self.level.value,
            "condition": self.condition,
            "enabled": self.enabled,
            "description": self.description,
        }


@dataclass
class Alert:
    """
    告警实例数据模型 / Alert instance data model
    表示一个被触发的告警，包含规则、事件和触发时间。
    Represents a triggered alert with rule, event, and trigger time.
    """
    rule: AlertRule
    event: GitEvent
    triggered_at: datetime.datetime = field(default_factory=datetime.datetime.now)
    message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典 / Convert to dictionary"""
        return {
            "rule_name": self.rule.name,
            "level": self.rule.level.value,
            "event_id": self.event.event_id,
            "triggered_at": self.triggered_at.isoformat(),
            "message": self.message,
        }


# ============================================================================
# 工具函数 / Utility Functions
# ============================================================================

def generate_event_id(event: GitEvent) -> str:
    """
    生成事件唯一ID / Generate unique event ID
    基于事件的关键属性生成SHA256哈希值作为唯一标识。
    Generates a SHA256 hash based on key event properties as unique identifier.
    """
    raw = f"{event.event_type.value}:{event.author}:{event.timestamp.isoformat()}:{event.message}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def run_git_command(args: List[str], repo_path: str = ".") -> Tuple[int, str, str]:
    """
    执行Git命令 / Execute a Git command
    在指定仓库路径下执行git命令，返回退出码、标准输出和标准错误。
    Executes a git command in the specified repo path, returns exit code, stdout, and stderr.
    """
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except FileNotFoundError:
        return -1, "", "git command not found"
    except subprocess.TimeoutExpired:
        return -1, "", "git command timed out"
    except Exception as e:
        return -1, "", str(e)


def is_git_repo(path: str = ".") -> bool:
    """
    检查是否为Git仓库 / Check if path is a Git repository
    验证给定路径是否包含.git目录。
    Verifies if the given path contains a .git directory.
    """
    return os.path.isdir(os.path.join(path, ".git"))


def format_duration(seconds: float) -> str:
    """
    格式化持续时间 / Format duration
    将秒数转换为人类可读的时间格式。
    Converts seconds to human-readable time format.
    """
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"


def truncate_text(text: str, max_length: int = 50) -> str:
    """
    截断文本 / Truncate text
    如果文本超过最大长度，截断并添加省略号。
    Truncates text and adds ellipsis if it exceeds max length.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def parse_github_repo(repo_string: str) -> Optional[Tuple[str, str]]:
    """
    解析GitHub仓库标识 / Parse GitHub repository identifier
    支持格式: "owner/repo" 或 "https://github.com/owner/repo"
    Supported formats: "owner/repo" or "https://github.com/owner/repo"
    """
    repo_string = repo_string.strip().rstrip("/")
    # 直接格式 / Direct format
    match = re.match(r"^([a-zA-Z0-9_.-]+)/([a-zA-Z0-9_.-]+)$", repo_string)
    if match:
        return match.group(1), match.group(2)
    # URL格式 / URL format (支持 https:// 和 http://)
    match = re.match(r"https?://github\.com/([a-zA-Z0-9_.-]+)/([a-zA-Z0-9_.-]+)", repo_string)
    if match:
        return match.group(1), match.group(2)
    return None


# ============================================================================
# Git事件监控引擎 / Git Event Monitoring Engine
# ============================================================================

class EventCache:
    """
    事件缓存 / Event cache
    使用LRU策略缓存已处理的事件，用于去重。
    Uses LRU strategy to cache processed events for deduplication.
    """

    def __init__(self, max_size: int = DEFAULT_CACHE_SIZE) -> None:
        """
        初始化事件缓存 / Initialize event cache

        Args:
            max_size: 缓存最大容量 / Maximum cache size
        """
        self._cache: collections.OrderedDict[str, GitEvent] = collections.OrderedDict()
        self._max_size = max_size
        self._lock = threading.Lock()

    def add(self, event: GitEvent) -> bool:
        """
        添加事件到缓存 / Add event to cache
        如果事件已存在返回False，否则添加并返回True。
        Returns False if event already exists, otherwise adds and returns True.
        """
        with self._lock:
            if event.event_id in self._cache:
                return False
            self._cache[event.event_id] = event
            # LRU淘汰 / LRU eviction
            while len(self._cache) > self._max_size:
                self._cache.popitem(last=False)
            return True

    def contains(self, event_id: str) -> bool:
        """检查事件是否已缓存 / Check if event is already cached"""
        with self._lock:
            return event_id in self._cache

    def size(self) -> int:
        """获取缓存大小 / Get cache size"""
        return len(self._cache)

    def clear(self) -> None:
        """清空缓存 / Clear cache"""
        with self._lock:
            self._cache.clear()


class GitEventMonitor:
    """
    Git事件监控器 / Git event monitor
    通过轮询git命令检测本地仓库的变更事件。
    Detects local repository changes by polling git commands.
    """

    def __init__(self, repo_path: str = ".", poll_interval: int = DEFAULT_POLL_INTERVAL) -> None:
        """
        初始化Git事件监控器 / Initialize Git event monitor

        Args:
            repo_path: 仓库路径 / Repository path
            poll_interval: 轮询间隔秒数 / Poll interval in seconds
        """
        self.repo_path = os.path.abspath(repo_path)
        self.poll_interval = poll_interval
        self.cache = EventCache()
        self._last_commit_hash: Optional[str] = None
        self._last_branches: Set[str] = set()
        self._last_tags: Set[str] = set()
        self._running = False
        self._callbacks: List[Any] = []

    def _get_current_branch(self) -> str:
        """获取当前分支名 / Get current branch name"""
        _, stdout, _ = run_git_command(["rev-parse", "--abbrev-ref", "HEAD"], self.repo_path)
        return stdout or "unknown"

    def _get_commit_hash(self, ref: str = "HEAD") -> str:
        """获取指定引用的提交哈希 / Get commit hash for specified ref"""
        _, stdout, _ = run_git_command(["rev-parse", ref], self.repo_path)
        return stdout or ""

    def _get_branches(self) -> Set[str]:
        """获取所有分支名 / Get all branch names"""
        _, stdout, _ = run_git_command(["branch", "--format=%(refname:short)"], self.repo_path)
        if not stdout:
            return set()
        return set(stdout.splitlines())

    def _get_tags(self) -> Set[str]:
        """获取所有标签名 / Get all tag names"""
        _, stdout, _ = run_git_command(["tag"], self.repo_path)
        if not stdout:
            return set()
        return set(stdout.splitlines())

    def _parse_commit_log(self, since_hash: Optional[str] = None) -> List[GitEvent]:
        """
        解析提交日志 / Parse commit log
        解析git log输出，生成提交事件列表。
        Parses git log output and generates a list of commit events.
        """
        events: List[GitEvent] = []
        args = [
            "log", "--pretty=format:%H|%an|%aI|%s",
            "--no-merges", "-20"
        ]
        if since_hash:
            args = ["log", "--pretty=format:%H|%an|%aI|%s", "--no-merges", f"{since_hash}..HEAD"]

        _, stdout, _ = run_git_command(args, self.repo_path)
        if not stdout:
            return events

        branch = self._get_current_branch()
        for line in stdout.splitlines():
            parts = line.split("|", 3)
            if len(parts) < 4:
                continue
            commit_hash, author, date_str, message = parts[0], parts[1], parts[2], parts[3]
            try:
                timestamp = datetime.datetime.fromisoformat(date_str)
            except (ValueError, TypeError):
                timestamp = datetime.datetime.now()

            event = GitEvent(
                event_type=EventType.COMMIT,
                event_id=commit_hash[:12],
                author=author,
                timestamp=timestamp,
                message=message,
                branch=branch,
                repo_path=self.repo_path,
                metadata={"full_hash": commit_hash},
            )
            events.append(event)

        return events

    def _detect_branch_changes(self) -> List[GitEvent]:
        """
        检测分支变更 / Detect branch changes
        对比当前分支列表与上次记录的分支列表，生成分支事件。
        Compares current branches with last recorded branches, generates branch events.
        """
        events: List[GitEvent] = []
        current_branches = self._get_branches()

        # 检测新分支 / Detect new branches
        new_branches = current_branches - self._last_branches
        for branch_name in new_branches:
            event = GitEvent(
                event_type=EventType.BRANCH,
                event_id=f"branch-{branch_name}-{time.time()}",
                author="system",
                timestamp=datetime.datetime.now(),
                message=f"New branch created: {branch_name}",
                branch=branch_name,
                repo_path=self.repo_path,
            )
            events.append(event)

        # 检测删除的分支 / Detect deleted branches
        deleted_branches = self._last_branches - current_branches
        for branch_name in deleted_branches:
            event = GitEvent(
                event_type=EventType.BRANCH,
                event_id=f"branch-del-{branch_name}-{time.time()}",
                author="system",
                timestamp=datetime.datetime.now(),
                message=f"Branch deleted: {branch_name}",
                branch=branch_name,
                repo_path=self.repo_path,
            )
            events.append(event)

        self._last_branches = current_branches
        return events

    def _detect_tag_changes(self) -> List[GitEvent]:
        """
        检测标签变更 / Detect tag changes
        对比当前标签列表与上次记录的标签列表，生成标签事件。
        Compares current tags with last recorded tags, generates tag events.
        """
        events: List[GitEvent] = []
        current_tags = self._get_tags()

        new_tags = current_tags - self._last_tags
        for tag_name in new_tags:
            event = GitEvent(
                event_type=EventType.TAG,
                event_id=f"tag-{tag_name}-{time.time()}",
                author="system",
                timestamp=datetime.datetime.now(),
                message=f"New tag created: {tag_name}",
                repo_path=self.repo_path,
                metadata={"tag": tag_name},
            )
            events.append(event)

        self._last_tags = current_tags
        return events

    def poll(self) -> List[GitEvent]:
        """
        执行一次轮询 / Execute one poll cycle
        检测仓库中的所有变更并返回新事件列表。
        Detects all changes in the repository and returns a list of new events.
        """
        if not is_git_repo(self.repo_path):
            return []

        new_events: List[GitEvent] = []

        # 检测提交变更 / Detect commit changes
        current_hash = self._get_commit_hash()
        if current_hash and current_hash != self._last_commit_hash:
            commits = self._parse_commit_log(self._last_commit_hash)
            for commit in commits:
                if self.cache.add(commit):
                    new_events.append(commit)
            self._last_commit_hash = current_hash

        # 检测分支变更 / Detect branch changes
        branch_events = self._detect_branch_changes()
        for event in branch_events:
            if self.cache.add(event):
                new_events.append(event)

        # 检测标签变更 / Detect tag changes
        tag_events = self._detect_tag_changes()
        for event in tag_events:
            if self.cache.add(event):
                new_events.append(event)

        return new_events

    def watch(self, callback: Any = None, duration: Optional[float] = None) -> None:
        """
        持续监控仓库 / Continuously watch repository
        以固定间隔轮询仓库变更，发现新事件时调用回调函数。
        Polls repository changes at fixed intervals, invokes callback on new events.
        """
        if not is_git_repo(self.repo_path):
            print(f"{Colors.RED}Error: Not a git repository: {self.repo_path}{Colors.RESET}")
            return

        # 初始化状态 / Initialize state
        self._last_commit_hash = self._get_commit_hash()
        self._last_branches = self._get_branches()
        self._last_tags = self._get_tags()

        self._running = True
        start_time = time.time()

        print(f"{Colors.GREEN}{APP_NAME} watching: {self.repo_path}{Colors.RESET}")
        print(f"{Colors.DIM}Poll interval: {self.poll_interval}s | Press Ctrl+C to stop{Colors.RESET}")
        print("-" * 60)

        def signal_handler(signum: int, frame: Any) -> None:
            """信号处理函数 / Signal handler"""
            self._running = False

        signal.signal(signal.SIGINT, signal_handler)

        try:
            while self._running:
                if duration and (time.time() - start_time) > duration:
                    break

                events = self.poll()
                for event in events:
                    self._print_event(event)
                    if callback:
                        callback(event)

                time.sleep(self.poll_interval)
        except KeyboardInterrupt:
            pass
        finally:
            self._running = False
            print(f"\n{Colors.YELLOW}Stopped watching.{Colors.RESET}")

    def _print_event(self, event: GitEvent) -> None:
        """
        打印事件到终端 / Print event to terminal
        以彩色格式输出事件信息。
        Outputs event information in colorized format.
        """
        type_colors = {
            EventType.COMMIT: Colors.GREEN,
            EventType.BRANCH: Colors.CYAN,
            EventType.TAG: Colors.MAGENTA,
            EventType.PULL_REQUEST: Colors.YELLOW,
            EventType.ISSUE: Colors.RED,
            EventType.RELEASE: Colors.BLUE,
        }
        color = type_colors.get(event.event_type, Colors.WHITE)
        type_icon = {
            EventType.COMMIT: "[C]",
            EventType.BRANCH: "[B]",
            EventType.TAG: "[T]",
            EventType.PULL_REQUEST: "[PR]",
            EventType.ISSUE: "[I]",
            EventType.RELEASE: "[R]",
        }
        icon = type_icon.get(event.event_type, "[?]")

        time_str = event.timestamp.strftime("%H:%M:%S")
        msg = truncate_text(event.message, 60)
        print(f"{color}{icon}{Colors.RESET} {Colors.DIM}{time_str}{Colors.RESET} "
              f"{Colors.BOLD}{event.author}{Colors.RESET} {msg}")


# ============================================================================
# GitHub远程监控 / GitHub Remote Monitoring
# ============================================================================

class GitHubRemoteMonitor:
    """
    GitHub远程仓库监控器 / GitHub remote repository monitor
    通过GitHub API获取远程仓库的活动事件。
    Fetches activity events from remote repositories via GitHub API.
    """

    def __init__(self, token: Optional[str] = None) -> None:
        """
        初始化GitHub远程监控器 / Initialize GitHub remote monitor

        Args:
            token: GitHub个人访问令牌（可选）/ GitHub personal access token (optional)
        """
        self.token = token
        self.cache = EventCache()

    def _make_request(self, url: str) -> Optional[Dict[str, Any]]:
        """
        发送HTTP请求 / Send HTTP request
        使用urllib发送GET请求到GitHub API。
        Sends a GET request to GitHub API using urllib.
        """
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": f"{APP_NAME}/{VERSION}",
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"

        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode("utf-8"))
                return data
        except urllib.error.HTTPError as e:
            print(f"{Colors.RED}HTTP Error {e.code}: {e.reason}{Colors.RESET}")
            return None
        except urllib.error.URLError as e:
            print(f"{Colors.RED}URL Error: {e.reason}{Colors.RESET}")
            return None
        except Exception as e:
            print(f"{Colors.RED}Request failed: {e}{Colors.RESET}")
            return None

    def fetch_events(self, owner: str, repo: str) -> List[GitEvent]:
        """
        获取远程仓库事件 / Fetch remote repository events
        从GitHub API获取指定仓库的最近活动事件。
        Fetches recent activity events for the specified repo from GitHub API.
        """
        url = f"{GITHUB_API_BASE}{GITHUB_EVENTS_ENDPOINT.format(owner=owner, repo=repo)}"
        data = self._make_request(url)
        if not data or not isinstance(data, list):
            return []

        events: List[GitEvent] = []
        for item in data:
            event = self._parse_github_event(item, f"{owner}/{repo}")
            if event and self.cache.add(event):
                events.append(event)

        return events

    def _parse_github_event(self, item: Dict[str, Any], repo: str) -> Optional[GitEvent]:
        """
        解析GitHub API事件 / Parse GitHub API event
        将GitHub API返回的事件数据转换为GitEvent对象。
        Converts GitHub API event data to GitEvent objects.
        """
        event_type_str = item.get("type", "")
        payload = item.get("payload", {})
        actor = item.get("actor", {}).get("login", "unknown")

        # 解析时间 / Parse timestamp
        created_at = item.get("created_at", "")
        try:
            timestamp = datetime.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            timestamp = datetime.datetime.now()

        # 映射事件类型 / Map event types
        type_mapping = {
            "PushEvent": EventType.COMMIT,
            "PullRequestEvent": EventType.PULL_REQUEST,
            "IssuesEvent": EventType.ISSUE,
            "CreateEvent": EventType.BRANCH,
            "DeleteEvent": EventType.BRANCH,
            "ReleaseEvent": EventType.RELEASE,
            "TagEvent": EventType.TAG,
        }

        event_type = type_mapping.get(event_type_str, EventType.UNKNOWN)

        # 提取消息 / Extract message
        message = ""
        if event_type_str == "PushEvent":
            commits = payload.get("commits", [])
            if commits:
                message = commits[0].get("message", "Push event")
            else:
                message = "Push event (no commits)"
        elif event_type_str == "PullRequestEvent":
            pr = payload.get("pull_request", {})
            action = payload.get("action", "")
            message = f"PR {action}: {pr.get('title', 'Untitled')}"
        elif event_type_str == "IssuesEvent":
            issue = payload.get("issue", {})
            action = payload.get("action", "")
            message = f"Issue {action}: {issue.get('title', 'Untitled')}"
        elif event_type_str == "ReleaseEvent":
            release = payload.get("release", {})
            message = f"Release: {release.get('name', 'Untitled')}"
        elif event_type_str == "CreateEvent":
            ref_type = payload.get("ref_type", "")
            ref = payload.get("ref", "")
            message = f"Created {ref_type}: {ref}"
        else:
            message = f"Event: {event_type_str}"

        event_id = str(item.get("id", hashlib.md5(f"{event_type_str}{created_at}".encode()).hexdigest()[:12]))

        return GitEvent(
            event_type=event_type,
            event_id=event_id,
            author=actor,
            timestamp=timestamp,
            message=message,
            repo_path=repo,
            metadata={"github_type": event_type_str},
        )

    def check_rate_limit(self) -> Optional[Dict[str, Any]]:
        """
        检查API速率限制 / Check API rate limit
        查询GitHub API的剩余请求次数和重置时间。
        Queries remaining requests and reset time for GitHub API.
        """
        url = f"{GITHUB_API_BASE}{GITHUB_RATE_LIMIT_ENDPOINT}"
        return self._make_request(url)


# ============================================================================
# 智能告警系统 / Intelligent Alerting System
# ============================================================================

class AlertEngine:
    """
    告警引擎 / Alert engine
    基于规则评估事件并生成告警，支持静默期和告警聚合。
    Evaluates events against rules and generates alerts, supports silence period and aggregation.
    """

    def __init__(self, silence_period: int = DEFAULT_ALERT_SILENCE) -> None:
        """
        初始化告警引擎 / Initialize alert engine

        Args:
            silence_period: 告警静默期（秒）/ Alert silence period in seconds
        """
        self.rules: List[AlertRule] = []
        self.alerts: List[Alert] = []
        self.silence_period = silence_period
        self._last_alert_time: Dict[str, datetime.datetime] = {}
        self._whitelist: Set[str] = set()
        self._blacklist: Set[str] = set()
        self._keywords: Dict[str, AlertLevel] = {}
        self._event_counts: Dict[str, List[datetime.datetime]] = collections.defaultdict(list)

    def add_rule(self, rule: AlertRule) -> None:
        """添加告警规则 / Add alert rule"""
        self.rules.append(rule)

    def set_whitelist(self, authors: Set[str]) -> None:
        """设置作者白名单 / Set author whitelist"""
        self._whitelist = authors

    def set_blacklist(self, authors: Set[str]) -> None:
        """设置作者黑名单 / Set author blacklist"""
        self._blacklist = authors

    def add_keyword(self, keyword: str, level: AlertLevel = AlertLevel.WARNING) -> None:
        """添加关键词告警 / Add keyword alert"""
        self._keywords[keyword.lower()] = level

    def _is_in_silence(self, rule_name: str) -> bool:
        """
        检查是否在静默期 / Check if in silence period
        判断指定规则是否仍在静默期内。
        Checks if the specified rule is still in its silence period.
        """
        if rule_name not in self._last_alert_time:
            return False
        elapsed = (datetime.datetime.now() - self._last_alert_time[rule_name]).total_seconds()
        return elapsed < self.silence_period

    def _check_frequency_anomaly(self, event: GitEvent) -> Optional[Alert]:
        """
        检查频率异常 / Check frequency anomaly
        检测短时间内大量提交是否构成异常。
        Detects if a large number of commits in a short time constitutes an anomaly.
        """
        key = event.author
        now = datetime.datetime.now()
        self._event_counts[key].append(now)

        # 清理5分钟前的事件记录 / Clean up event records older than 5 minutes
        cutoff = now - datetime.timedelta(minutes=5)
        self._event_counts[key] = [
            t for t in self._event_counts[key] if t > cutoff
        ]

        count = len(self._event_counts[key])
        if count > 20:  # 5分钟内超过20次提交 / More than 20 commits in 5 minutes
            rule = AlertRule(
                name="frequency_anomaly",
                level=AlertLevel.CRITICAL,
                condition=f"commit_count_5min > 20 (actual: {count})",
                description="High frequency commit detected",
            )
            return Alert(
                rule=rule,
                event=event,
                message=f"{event.author} has {count} commits in the last 5 minutes",
            )
        return None

    def _check_keywords(self, event: GitEvent) -> Optional[Alert]:
        """
        检查关键词匹配 / Check keyword matching
        在提交消息中搜索预定义的关键词。
        Searches for predefined keywords in commit messages.
        """
        msg_lower = event.message.lower()
        for keyword, level in self._keywords.items():
            if keyword in msg_lower:
                rule = AlertRule(
                    name=f"keyword_{keyword}",
                    level=level,
                    condition=f"keyword '{keyword}' in message",
                    description=f"Keyword alert: {keyword}",
                )
                return Alert(
                    rule=rule,
                    event=event,
                    message=f"Keyword '{keyword}' found in commit by {event.author}",
                )
        return None

    def _check_blacklist(self, event: GitEvent) -> Optional[Alert]:
        """
        检查黑名单作者 / Check blacklist author
        如果事件作者在黑名单中，生成告警。
        Generates alert if event author is in the blacklist.
        """
        if event.author in self._blacklist:
            rule = AlertRule(
                name="blacklist_author",
                level=AlertLevel.CRITICAL,
                condition=f"author in blacklist",
                description="Blacklisted author activity",
            )
            return Alert(
                rule=rule,
                event=event,
                message=f"Blacklisted author '{event.author}' has activity",
            )
        return None

    def evaluate(self, event: GitEvent) -> List[Alert]:
        """
        评估事件 / Evaluate event
        对事件执行所有告警规则检查，返回触发的告警列表。
        Runs all alert rule checks against the event, returns list of triggered alerts.
        """
        triggered: List[Alert] = []

        # 白名单跳过 / Skip whitelist
        if event.author in self._whitelist:
            return triggered

        # 检查黑名单 / Check blacklist
        alert = self._check_blacklist(event)
        if alert and not self._is_in_silence(alert.rule.name):
            triggered.append(alert)
            self._last_alert_time[alert.rule.name] = datetime.datetime.now()

        # 检查关键词 / Check keywords
        alert = self._check_keywords(event)
        if alert and not self._is_in_silence(alert.rule.name):
            triggered.append(alert)
            self._last_alert_time[alert.rule.name] = datetime.datetime.now()

        # 检查频率异常 / Check frequency anomaly
        if event.event_type == EventType.COMMIT:
            alert = self._check_frequency_anomaly(event)
            if alert and not self._is_in_silence(alert.rule.name):
                triggered.append(alert)
                self._last_alert_time[alert.rule.name] = datetime.datetime.now()

        # 检查自定义规则 / Check custom rules
        for rule in self.rules:
            if not rule.enabled:
                continue
            if self._is_in_silence(rule.name):
                continue
            if self._evaluate_rule(rule, event):
                alert = Alert(
                    rule=rule,
                    event=event,
                    message=f"Rule '{rule.name}' triggered by {event.author}",
                )
                triggered.append(alert)
                self._last_alert_time[rule.name] = datetime.datetime.now()

        self.alerts.extend(triggered)
        return triggered

    def _evaluate_rule(self, rule: AlertRule, event: GitEvent) -> bool:
        """
        评估单条规则 / Evaluate a single rule
        基于规则条件表达式评估事件是否触发告警。
        Evaluates whether an event triggers an alert based on rule condition expression.
        """
        condition = rule.condition.lower()

        # 作者匹配 / Author match
        if "author:" in condition:
            expected_author = condition.split("author:")[1].strip()
            if event.author.lower() == expected_author.lower():
                return True

        # 类型匹配 / Type match
        if "type:" in condition:
            expected_type = condition.split("type:")[1].strip()
            if event.event_type.value == expected_type:
                return True

        # 消息包含 / Message contains
        if "contains:" in condition:
            keyword = condition.split("contains:")[1].strip()
            if keyword in event.message.lower():
                return True

        return False

    def get_alerts(self, level: Optional[AlertLevel] = None) -> List[Alert]:
        """
        获取告警列表 / Get alert list
        可按级别过滤告警。
        Filters alerts by level if specified.
        """
        if level is None:
            return list(self.alerts)
        return [a for a in self.alerts if a.rule.level == level]


# ============================================================================
# 活动热力图生成器 / Activity Heatmap Generator
# ============================================================================

class HeatmapGenerator:
    """
    活动热力图生成器 / Activity heatmap generator
    统计提交频率并生成终端ASCII热力图。
    Calculates commit frequency and generates terminal ASCII heatmap.
    """

    def __init__(self, repo_path: str = ".") -> None:
        """
        初始化热力图生成器 / Initialize heatmap generator

        Args:
            repo_path: 仓库路径 / Repository path
        """
        self.repo_path = repo_path

    def _get_commit_history(self, days: int = DEFAULT_HEATMAP_DAYS) -> List[Dict[str, Any]]:
        """
        获取提交历史 / Get commit history
        使用git log获取指定天数内的提交记录。
        Uses git log to get commit records within specified days.
        """
        since_date = (datetime.datetime.now() - datetime.timedelta(days=days)).strftime("%Y-%m-%d")
        _, stdout, _ = run_git_command([
            "log", "--all", f"--since={since_date}",
            "--pretty=format:%aI|%an", "--no-merges"
        ], self.repo_path)

        if not stdout:
            return []

        commits = []
        for line in stdout.splitlines():
            parts = line.split("|", 1)
            if len(parts) < 2:
                continue
            try:
                dt = datetime.datetime.fromisoformat(parts[0])
                commits.append({"timestamp": dt, "author": parts[1]})
            except (ValueError, TypeError):
                continue

        return commits

    def generate_hourly_heatmap(self, days: int = 7) -> str:
        """
        生成按小时的热力图 / Generate hourly heatmap
        统计每天每个小时的提交频率，渲染为ASCII热力图。
        Calculates commit frequency per hour per day, renders as ASCII heatmap.
        """
        commits = self._get_commit_history(days)
        if not commits:
            return f"{Colors.YELLOW}No commits found in the last {days} days.{Colors.RESET}"

        # 构建小时矩阵 / Build hour matrix
        hour_matrix: Dict[int, Dict[int, int]] = collections.defaultdict(lambda: collections.defaultdict(int))
        for commit in commits:
            dow = commit["timestamp"].weekday()  # 0=Monday
            hour = commit["timestamp"].hour
            hour_matrix[dow][hour] += 1

        # 找到最大值 / Find max value
        max_count = max(
            (count for day_hours in hour_matrix.values() for count in day_hours.values()),
            default=1,
        )
        if max_count == 0:
            max_count = 1

        # 渲染热力图 / Render heatmap
        day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        lines: List[str] = []
        lines.append(f"{Colors.BOLD}  Commit Activity Heatmap (by hour, last {days} days){Colors.RESET}")
        lines.append(f"  {'':>4}" + "".join(f"{h:2d}" for h in range(24)))
        lines.append(f"  {'':>4}" + "-" * 48)

        for dow in range(7):
            row = f"  {day_names[dow]:>3} "
            for hour in range(24):
                count = hour_matrix[dow][hour]
                if count == 0:
                    row += f"{Colors.DIM} .{Colors.RESET}"
                else:
                    idx = min(int(count / max_count * (len(HEATMAP_CHARS) - 1)), len(HEATMAP_CHARS) - 1)
                    char = HEATMAP_CHARS[idx]
                    color = HEATMAP_COLORS[idx]
                    row += f"{color}{char:>2}{Colors.RESET}"
            lines.append(row)

        lines.append(f"\n  Legend: {Colors.DIM}. = 0{Colors.RESET}", )
        for i, char in enumerate(HEATMAP_CHARS[1:], 1):
            count = int(i / len(HEATMAP_CHARS) * max_count)
            color = HEATMAP_COLORS[i]
            lines[0]  # just to have the reference
            lines.append(f"  {color}{char}{Colors.RESET} = ~{count} commits")

        return "\n".join(lines)

    def generate_daily_heatmap(self, days: int = DEFAULT_HEATMAP_DAYS) -> str:
        """
        生成按天的热力图 / Generate daily heatmap
        统计每天的提交频率，渲染为ASCII热力图。
        Calculates commit frequency per day, renders as ASCII heatmap.
        """
        commits = self._get_commit_history(days)
        if not commits:
            return f"{Colors.YELLOW}No commits found in the last {days} days.{Colors.RESET}"

        # 按天统计 / Count by day
        daily_counts: Dict[str, int] = collections.defaultdict(int)
        for commit in commits:
            day_key = commit["timestamp"].strftime("%Y-%m-%d")
            daily_counts[day_key] += 1

        # 排序 / Sort
        sorted_days = sorted(daily_counts.keys())
        max_count = max(daily_counts.values(), default=1)
        if max_count == 0:
            max_count = 1

        # 渲染 / Render
        lines: List[str] = []
        lines.append(f"{Colors.BOLD}  Daily Commit Activity (last {days} days){Colors.RESET}")
        lines.append(f"  {'Date':<12} {'Bar':<40} {'Count'}")
        lines.append(f"  {'-' * 60}")

        for day in sorted_days:
            count = daily_counts[day]
            bar_len = int(count / max_count * 35)
            idx = min(int(count / max_count * (len(HEATMAP_CHARS) - 1)), len(HEATMAP_CHARS) - 1)
            color = HEATMAP_COLORS[idx]
            bar = HEATMAP_CHARS[idx] * bar_len
            lines.append(f"  {day:<12} {color}{bar:<35}{Colors.RESET} {count}")

        # 统计信息 / Statistics
        counts = list(daily_counts.values())
        if counts:
            avg = statistics.mean(counts)
            lines.append(f"\n  {Colors.BOLD}Statistics:{Colors.RESET}")
            lines.append(f"  Total commits: {sum(counts)}")
            lines.append(f"  Active days: {len(counts)}/{days}")
            lines.append(f"  Average/day: {avg:.1f}")
            lines.append(f"  Max/day: {max(counts)}")
            lines.append(f"  Min/day: {min(counts)}")

        return "\n".join(lines)

    def get_activity_trend(self, days: int = 14) -> Dict[str, Any]:
        """
        获取活动趋势 / Get activity trend
        计算环比和同比的活动趋势数据。
        Calculates week-over-week and day-over-day activity trend data.
        """
        commits = self._get_commit_history(days)
        if not commits:
            return {"error": "No commits found"}

        # 按天统计 / Count by day
        daily_counts: Dict[str, int] = collections.defaultdict(int)
        for commit in commits:
            day_key = commit["timestamp"].strftime("%Y-%m-%d")
            daily_counts[day_key] += 1

        sorted_days = sorted(daily_counts.keys())
        counts = [daily_counts[d] for d in sorted_days]

        # 环比（与前一天比较）/ Day-over-day (compare with previous day)
        dod_changes = []
        for i in range(1, len(counts)):
            if counts[i - 1] > 0:
                change = ((counts[i] - counts[i - 1]) / counts[i - 1]) * 100
            else:
                change = 100.0 if counts[i] > 0 else 0.0
            dod_changes.append(round(change, 1))

        # 周同比 / Week-over-week
        wow_change = 0.0
        if len(counts) >= 14:
            this_week = sum(counts[-7:])
            last_week = sum(counts[-14:-7])
            if last_week > 0:
                wow_change = round(((this_week - last_week) / last_week) * 100, 1)

        return {
            "period_days": days,
            "total_commits": sum(counts),
            "daily_average": round(statistics.mean(counts), 1) if counts else 0,
            "day_over_day_changes": dod_changes,
            "week_over_week_change": wow_change,
            "daily_counts": {d: daily_counts[d] for d in sorted_days},
        }


# ============================================================================
# TUI仪表盘 / TUI Dashboard
# ============================================================================

class TUIDashboard:
    """
    终端UI仪表盘 / Terminal UI Dashboard
    使用简单的终端渲染技术展示仓库活动概览。
    Uses simple terminal rendering to display repository activity overview.
    """

    def __init__(self, repo_path: str = ".") -> None:
        """
        初始化仪表盘 / Initialize dashboard

        Args:
            repo_path: 仓库路径 / Repository path
        """
        self.repo_path = os.path.abspath(repo_path)
        self.monitor = GitEventMonitor(repo_path, poll_interval=3)
        self.heatmap_gen = HeatmapGenerator(repo_path)
        self._running = False

    def _get_repo_stats(self) -> Dict[str, Any]:
        """
        获取仓库统计信息 / Get repository statistics
        收集仓库的基本统计信息，包括提交数、分支数、贡献者等。
        Collects basic repository stats including commit count, branches, contributors, etc.
        """
        stats: Dict[str, Any] = {}

        # 总提交数 / Total commits
        _, stdout, _ = run_git_command(["rev-list", "--count", "HEAD"], self.repo_path)
        stats["total_commits"] = int(stdout) if stdout.isdigit() else 0

        # 分支数 / Branch count
        _, stdout, _ = run_git_command(["branch", "--format=%(refname:short)"], self.repo_path)
        stats["branches"] = len(stdout.splitlines()) if stdout else 0

        # 标签数 / Tag count
        _, stdout, _ = run_git_command(["tag"], self.repo_path)
        stats["tags"] = len(stdout.splitlines()) if stdout else 0

        # 贡献者 / Contributors
        _, stdout, _ = run_git_command(
            ["shortlog", "-sn", "--all", "--no-merges"], self.repo_path
        )
        contributors = []
        if stdout:
            for line in stdout.splitlines()[:10]:
                parts = line.strip().split("\t", 1)
                if len(parts) == 2:
                    contributors.append({"name": parts[1], "commits": int(parts[0])})
        stats["contributors"] = contributors

        # 最近活动 / Recent activity
        _, stdout, _ = run_git_command(
            ["log", "-1", "--pretty=format:%aI"], self.repo_path
        )
        if stdout:
            try:
                last_activity = datetime.datetime.fromisoformat(stdout)
                stats["last_activity"] = last_activity.isoformat()
                stats["inactive_days"] = (datetime.datetime.now() - last_activity).days
            except (ValueError, TypeError):
                stats["last_activity"] = "unknown"
                stats["inactive_days"] = -1
        else:
            stats["last_activity"] = "unknown"
            stats["inactive_days"] = -1

        return stats

    def _calculate_health_score(self, stats: Dict[str, Any]) -> int:
        """
        计算仓库健康度评分 / Calculate repository health score
        基于多个因素评估仓库健康度（0-100）。
        Evaluates repository health based on multiple factors (0-100).
        """
        score = 100

        # 活跃度扣分 / Inactivity penalty
        inactive_days = stats.get("inactive_days", -1)
        if inactive_days >= 0:
            if inactive_days > 90:
                score -= 40
            elif inactive_days > 30:
                score -= 25
            elif inactive_days > 14:
                score -= 15
            elif inactive_days > 7:
                score -= 5

        # 提交数评估 / Commit count assessment
        total_commits = stats.get("total_commits", 0)
        if total_commits < 10:
            score -= 20
        elif total_commits < 50:
            score -= 10

        # 贡献者评估 / Contributor assessment
        contributors = stats.get("contributors", [])
        if len(contributors) == 0:
            score -= 20
        elif len(contributors) == 1:
            score -= 10

        return max(0, min(100, score))

    def _render_dashboard(self, stats: Dict[str, Any], recent_events: List[GitEvent]) -> str:
        """
        渲染仪表盘 / Render dashboard
        生成仪表盘的完整文本内容。
        Generates the complete text content of the dashboard.
        """
        lines: List[str] = []
        health = self._calculate_health_score(stats)

        # 健康度颜色 / Health color
        if health >= 80:
            health_color = Colors.GREEN
        elif health >= 50:
            health_color = Colors.YELLOW
        else:
            health_color = Colors.RED

        # 清屏并渲染 / Clear screen and render
        lines.append("\033[2J\033[H")  # ANSI clear screen
        lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        lines.append(f"{Colors.BOLD}{Colors.CYAN}  {APP_NAME} Dashboard - {self.repo_path}{Colors.RESET}")
        lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        lines.append("")

        # 健康度 / Health score
        health_bar_len = int(health / 100 * 30)
        health_bar = "=" * health_bar_len + "-" * (30 - health_bar_len)
        lines.append(f"  {Colors.BOLD}Health Score:{Colors.RESET} {health_color}{health:>3}/100{Colors.RESET}")
        lines.append(f"  [{health_color}{health_bar}{Colors.RESET}]")
        lines.append("")

        # 统计面板 / Statistics panel
        lines.append(f"  {Colors.BOLD}--- Repository Statistics ---{Colors.RESET}")
        lines.append(f"  Total Commits:  {Colors.BOLD}{stats.get('total_commits', 0):>6}{Colors.RESET}")
        lines.append(f"  Branches:       {Colors.BOLD}{stats.get('branches', 0):>6}{Colors.RESET}")
        lines.append(f"  Tags:           {Colors.BOLD}{stats.get('tags', 0):>6}{Colors.RESET}")
        lines.append(f"  Contributors:   {Colors.BOLD}{len(stats.get('contributors', [])):>6}{Colors.RESET}")
        lines.append(f"  Last Activity:  {Colors.DIM}{stats.get('last_activity', 'N/A')}{Colors.RESET}")
        lines.append("")

        # Top贡献者 / Top contributors
        contributors = stats.get("contributors", [])
        if contributors:
            lines.append(f"  {Colors.BOLD}--- Top Contributors ---{Colors.RESET}")
            max_commits = contributors[0]["commits"] if contributors else 1
            for i, contrib in enumerate(contributors[:5], 1):
                name = truncate_text(contrib["name"], 20)
                bar_len = int(contrib["commits"] / max_commits * 20)
                bar = "#" * bar_len
                lines.append(
                    f"  {i:>2}. {Colors.GREEN}{name:<20}{Colors.RESET} "
                    f"{Colors.CYAN}{bar:<20}{Colors.RESET} {contrib['commits']}"
                )
            lines.append("")

        # 最近事件 / Recent events
        if recent_events:
            lines.append(f"  {Colors.BOLD}--- Recent Events ---{Colors.RESET}")
            for event in recent_events[-8:]:
                time_str = event.timestamp.strftime("%H:%M:%S")
                msg = truncate_text(event.message, 45)
                lines.append(
                    f"  {Colors.DIM}{time_str}{Colors.RESET} "
                    f"{Colors.BOLD}{event.author:<12}{Colors.RESET} {msg}"
                )
            lines.append("")

        # 底部信息 / Footer
        lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        lines.append(f"  {Colors.DIM}Press Ctrl+C to exit | Updated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}")

        return "\n".join(lines)

    def run(self) -> None:
        """
        启动仪表盘 / Start dashboard
        启动交互式TUI仪表盘，实时更新显示。
        Starts the interactive TUI dashboard with real-time updates.
        """
        if not is_git_repo(self.repo_path):
            print(f"{Colors.RED}Error: Not a git repository: {self.repo_path}{Colors.RESET}")
            return

        self._running = True
        recent_events: List[GitEvent] = []

        def signal_handler(signum: int, frame: Any) -> None:
            """信号处理 / Signal handler"""
            self._running = False

        signal.signal(signal.SIGINT, signal_handler)

        try:
            while self._running:
                stats = self._get_repo_stats()
                new_events = self.monitor.poll()
                recent_events.extend(new_events)
                recent_events = recent_events[-50:]  # 保留最近50个事件 / Keep last 50 events

                dashboard_text = self._render_dashboard(stats, recent_events)
                print(dashboard_text, end="", flush=True)

                time.sleep(3)
        except KeyboardInterrupt:
            pass
        finally:
            self._running = False
            print(f"\n{Colors.YELLOW}Dashboard closed.{Colors.RESET}")


# ============================================================================
# 报告导出器 / Report Exporter
# ============================================================================

class ReportExporter:
    """
    报告导出器 / Report exporter
    将仓库活动数据导出为多种格式。
    Exports repository activity data in multiple formats.
    """

    def __init__(self, repo_path: str = ".") -> None:
        """
        初始化报告导出器 / Initialize report exporter

        Args:
            repo_path: 仓库路径 / Repository path
        """
        self.repo_path = repo_path
        self.heatmap_gen = HeatmapGenerator(repo_path)

    def _collect_report_data(self, days: int = 30) -> Dict[str, Any]:
        """
        收集报告数据 / Collect report data
        汇总仓库活动数据用于报告生成。
        Aggregates repository activity data for report generation.
        """
        data: Dict[str, Any] = {
            "repo_path": os.path.abspath(self.repo_path),
            "generated_at": datetime.datetime.now().isoformat(),
            "period_days": days,
        }

        # 提交统计 / Commit statistics
        since_date = (datetime.datetime.now() - datetime.timedelta(days=days)).strftime("%Y-%m-%d")
        _, stdout, _ = run_git_command([
            "log", "--all", f"--since={since_date}",
            "--pretty=format:%aI|%an|%s", "--no-merges"
        ], self.repo_path)

        commits = []
        author_counts: Dict[str, int] = collections.defaultdict(int)
        if stdout:
            for line in stdout.splitlines():
                parts = line.split("|", 2)
                if len(parts) < 3:
                    continue
                commits.append({
                    "timestamp": parts[0],
                    "author": parts[1],
                    "message": parts[2],
                })
                author_counts[parts[1]] += 1

        data["total_commits"] = len(commits)
        data["commits"] = commits[:100]  # 最多保留100条 / Keep at most 100
        data["author_stats"] = dict(
            sorted(author_counts.items(), key=lambda x: x[1], reverse=True)
        )

        # 分支和标签 / Branches and tags
        _, stdout, _ = run_git_command(["branch", "--format=%(refname:short)"], self.repo_path)
        data["branches"] = stdout.splitlines() if stdout else []

        _, stdout, _ = run_git_command(["tag"], self.repo_path)
        data["tags"] = stdout.splitlines() if stdout else []

        # 活动趋势 / Activity trend
        data["trend"] = self.heatmap_gen.get_activity_trend(days)

        return data

    def export_json(self, output_path: str, days: int = 30) -> None:
        """
        导出JSON报告 / Export JSON report
        将活动数据导出为JSON格式文件。
        Exports activity data to a JSON format file.
        """
        data = self._collect_report_data(days)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        print(f"{Colors.GREEN}JSON report saved to: {output_path}{Colors.RESET}")

    def export_markdown(self, output_path: str, days: int = 30) -> None:
        """
        导出Markdown报告 / Export Markdown report
        将活动数据导出为Markdown格式文件。
        Exports activity data to a Markdown format file.
        """
        data = self._collect_report_data(days)
        lines: List[str] = []

        lines.append(f"# {APP_NAME} Activity Report")
        lines.append(f"")
        lines.append(f"**Repository:** `{data['repo_path']}`")
        lines.append(f"**Generated:** {data['generated_at']}")
        lines.append(f"**Period:** Last {days} days")
        lines.append(f"")

        # 概览 / Overview
        lines.append(f"## Overview")
        lines.append(f"")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Total Commits | {data['total_commits']} |")
        lines.append(f"| Branches | {len(data['branches'])} |")
        lines.append(f"| Tags | {len(data['tags'])} |")
        lines.append(f"| Contributors | {len(data['author_stats'])} |")
        lines.append(f"")

        # 趋势 / Trend
        trend = data.get("trend", {})
        if "error" not in trend:
            lines.append(f"## Activity Trend")
            lines.append(f"")
            lines.append(f"- Daily Average: {trend.get('daily_average', 0)} commits")
            lines.append(f"- Week-over-Week Change: {trend.get('week_over_week_change', 0)}%")
            lines.append(f"")

        # 贡献者 / Contributors
        lines.append(f"## Top Contributors")
        lines.append(f"")
        lines.append(f"| Rank | Author | Commits |")
        lines.append(f"|------|--------|---------|")
        for i, (author, count) in enumerate(data["author_stats"].items()[:10], 1):
            lines.append(f"| {i} | {author} | {count} |")
        lines.append(f"")

        # 最近提交 / Recent commits
        lines.append(f"## Recent Commits")
        lines.append(f"")
        for commit in data["commits"][:20]:
            lines.append(f"- **{commit['author']}** ({commit['timestamp']}): {commit['message']}")
        lines.append(f"")

        content = "\n".join(lines)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"{Colors.GREEN}Markdown report saved to: {output_path}{Colors.RESET}")

    def export_terminal(self, days: int = 30) -> None:
        """
        输出终端报告 / Output terminal report
        以彩色格式在终端输出活动报告。
        Outputs activity report in colorized format to the terminal.
        """
        data = self._collect_report_data(days)

        print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}  {APP_NAME} Activity Report{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        print(f"  Repository: {Colors.BOLD}{data['repo_path']}{Colors.RESET}")
        print(f"  Period:     Last {days} days")
        print(f"  Generated:  {data['generated_at']}")
        print()

        # 概览 / Overview
        print(f"  {Colors.BOLD}--- Overview ---{Colors.RESET}")
        print(f"  Total Commits:  {Colors.GREEN}{data['total_commits']}{Colors.RESET}")
        print(f"  Branches:       {Colors.CYAN}{len(data['branches'])}{Colors.RESET}")
        print(f"  Tags:           {Colors.MAGENTA}{len(data['tags'])}{Colors.RESET}")
        print(f"  Contributors:   {Colors.YELLOW}{len(data['author_stats'])}{Colors.RESET}")
        print()

        # 趋势 / Trend
        trend = data.get("trend", {})
        if "error" not in trend:
            wow = trend.get("week_over_week_change", 0)
            wow_color = Colors.GREEN if wow >= 0 else Colors.RED
            wow_sign = "+" if wow >= 0 else ""
            print(f"  {Colors.BOLD}--- Trend ---{Colors.RESET}")
            print(f"  Daily Average:    {trend.get('daily_average', 0)} commits/day")
            print(f"  Week-over-Week:   {wow_color}{wow_sign}{wow}%{Colors.RESET}")
            print()

        # 贡献者 / Contributors
        print(f"  {Colors.BOLD}--- Top Contributors ---{Colors.RESET}")
        for i, (author, count) in enumerate(data["author_stats"].items()[:8], 1):
            bar = "#" * min(count, 30)
            print(f"  {i:>2}. {Colors.BOLD}{author:<20}{Colors.RESET} {Colors.GREEN}{bar}{Colors.RESET} {count}")
        print()

        # 最近提交 / Recent commits
        print(f"  {Colors.BOLD}--- Recent Commits ---{Colors.RESET}")
        for commit in data["commits"][:10]:
            msg = truncate_text(commit["message"], 50)
            print(f"  {Colors.DIM}{commit['timestamp'][:16]}{Colors.RESET} "
                  f"{Colors.BOLD}{commit['author']:<15}{Colors.RESET} {msg}")

        print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")


# ============================================================================
# 统计信息 / Statistics
# ============================================================================

class RepoStats:
    """
    仓库统计信息 / Repository statistics
    收集和展示Git仓库的详细统计信息。
    Collects and displays detailed statistics of a Git repository.
    """

    def __init__(self, repo_path: str = ".") -> None:
        """初始化 / Initialize"""
        self.repo_path = repo_path

    def get_stats(self) -> Dict[str, Any]:
        """
        获取完整统计信息 / Get complete statistics
        收集仓库的所有可用统计信息。
        Collects all available statistics of the repository.
        """
        stats: Dict[str, Any] = {"repo_path": os.path.abspath(self.repo_path)}

        # 基本统计 / Basic stats
        _, stdout, _ = run_git_command(["rev-list", "--count", "HEAD"], self.repo_path)
        stats["total_commits"] = int(stdout) if stdout.isdigit() else 0

        _, stdout, _ = run_git_command(["branch", "--format=%(refname:short)"], self.repo_path)
        stats["branches"] = stdout.splitlines() if stdout else []

        _, stdout, _ = run_git_command(["tag"], self.repo_path)
        stats["tags"] = stdout.splitlines() if stdout else []

        # 贡献者统计 / Contributor stats
        _, stdout, _ = run_git_command(
            ["shortlog", "-sn", "--all", "--no-merges"], self.repo_path
        )
        contributors = []
        if stdout:
            for line in stdout.splitlines():
                parts = line.strip().split("\t", 1)
                if len(parts) == 2:
                    contributors.append({"name": parts[1], "commits": int(parts[0])})
        stats["contributors"] = contributors

        # 文件统计 / File stats
        _, stdout, _ = run_git_command(["ls-files"], self.repo_path)
        tracked_files = stdout.splitlines() if stdout else []
        stats["tracked_files"] = len(tracked_files)

        # 代码行数统计 / Line count stats
        _, stdout, _ = run_git_command(["diff", "--stat", "HEAD~1", "HEAD"], self.repo_path)
        if stdout:
            stats["last_commit_changes"] = stdout.splitlines()[-1] if stdout else "N/A"
        else:
            stats["last_commit_changes"] = "N/A (first commit or no previous commit)"

        # 仓库大小 / Repository size
        git_dir = os.path.join(self.repo_path, ".git")
        if os.path.isdir(git_dir):
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(git_dir):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    try:
                        total_size += os.path.getsize(fp)
                    except OSError:
                        pass
            stats["repo_size_mb"] = round(total_size / (1024 * 1024), 2)

        return stats

    def display_stats(self) -> None:
        """
        显示统计信息 / Display statistics
        以格式化的方式在终端输出仓库统计信息。
        Outputs repository statistics in formatted way to the terminal.
        """
        stats = self.get_stats()

        print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}  {APP_NAME} - Repository Statistics{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        print(f"  Repository: {Colors.BOLD}{stats['repo_path']}{Colors.RESET}")
        print()

        print(f"  {Colors.BOLD}--- General ---{Colors.RESET}")
        print(f"  Total Commits:    {Colors.GREEN}{stats.get('total_commits', 0)}{Colors.RESET}")
        print(f"  Branches:         {Colors.CYAN}{len(stats.get('branches', []))}{Colors.RESET}")
        print(f"  Tags:             {Colors.MAGENTA}{len(stats.get('tags', []))}{Colors.RESET}")
        print(f"  Tracked Files:    {Colors.YELLOW}{stats.get('tracked_files', 0)}{Colors.RESET}")
        repo_size = stats.get("repo_size_mb", "N/A")
        print(f"  Repository Size:  {Colors.DIM}{repo_size} MB{Colors.RESET}")
        print()

        print(f"  {Colors.BOLD}--- Contributors ({len(stats.get('contributors', []))}) ---{Colors.RESET}")
        for i, c in enumerate(stats.get("contributors", [])[:10], 1):
            pct = (c["commits"] / stats.get("total_commits", 1)) * 100
            bar = "#" * int(pct / 5)
            print(f"  {i:>2}. {Colors.BOLD}{c['name']:<20}{Colors.RESET} "
                  f"{Colors.GREEN}{bar}{Colors.RESET} {c['commits']} ({pct:.1f}%)")
        print()

        print(f"  {Colors.BOLD}--- Last Commit ---{Colors.RESET}")
        print(f"  {Colors.DIM}{stats.get('last_commit_changes', 'N/A')}{Colors.RESET}")
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")


# ============================================================================
# 配置管理 / Configuration Management
# ============================================================================

class ConfigManager:
    """
    配置管理器 / Configuration manager
    加载和管理GitPulse的配置文件。
    Loads and manages GitPulse configuration files.
    """

    DEFAULT_CONFIG = {
        "poll_interval": DEFAULT_POLL_INTERVAL,
        "silence_period": DEFAULT_ALERT_SILENCE,
        "cache_size": DEFAULT_CACHE_SIZE,
        "heatmap_days": DEFAULT_HEATMAP_DAYS,
        "alerts": {
            "enabled": True,
            "whitelist": [],
            "blacklist": [],
            "keywords": {},
        },
        "github": {
            "token": "",
        },
    }

    def __init__(self, config_path: Optional[str] = None) -> None:
        """
        初始化配置管理器 / Initialize configuration manager

        Args:
            config_path: 配置文件路径 / Configuration file path
        """
        self.config_path = config_path or os.path.expanduser("~/.gitpulse/config.json")
        self.config: Dict[str, Any] = dict(self.DEFAULT_CONFIG)

    def load(self) -> Dict[str, Any]:
        """
        加载配置 / Load configuration
        从文件加载配置，如果文件不存在则使用默认配置。
        Loads configuration from file, uses defaults if file doesn't exist.
        """
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    self._deep_merge(self.config, loaded)
            except (json.JSONDecodeError, IOError) as e:
                print(f"{Colors.YELLOW}Warning: Failed to load config: {e}{Colors.RESET}")
        return self.config

    def save(self) -> None:
        """
        保存配置 / Save configuration
        将当前配置写入文件。
        Writes current configuration to file.
        """
        config_dir = os.path.dirname(self.config_path)
        if config_dir:
            os.makedirs(config_dir, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        print(f"{Colors.GREEN}Config saved to: {self.config_path}{Colors.RESET}")

    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """
        深度合并字典 / Deep merge dictionaries
        将override字典递归合并到base字典中。
        Recursively merges override dict into base dict.
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value


# ============================================================================
# CLI命令处理器 / CLI Command Handler
# ============================================================================

class CLIHandler:
    """
    CLI命令处理器 / CLI command handler
    解析命令行参数并执行对应的命令。
    Parses command-line arguments and executes corresponding commands.
    """

    def __init__(self) -> None:
        """初始化CLI处理器 / Initialize CLI handler"""
        self.parser = self._build_parser()

    def _build_parser(self) -> argparse.ArgumentParser:
        """
        构建命令行参数解析器 / Build command-line argument parser
        定义所有支持的命令和参数。
        Defines all supported commands and arguments.
        """
        parser = argparse.ArgumentParser(
            prog="gitpulse",
            description=f"{APP_NAME} - Git仓库实时活动监控与智能告警CLI引擎",
            epilog="Example: gitpulse watch --interval 10",
        )
        parser.add_argument("-v", "--version", action="version", version=f"{APP_NAME} v{VERSION}")

        subparsers = parser.add_subparsers(dest="command", help="Available commands")

        # watch 命令 / watch command
        watch_parser = subparsers.add_parser("watch", help="Monitor repository for real-time activity")
        watch_parser.add_argument(
            "-p", "--path", default=".",
            help="Repository path (default: current directory)"
        )
        watch_parser.add_argument(
            "-i", "--interval", type=int, default=DEFAULT_POLL_INTERVAL,
            help=f"Poll interval in seconds (default: {DEFAULT_POLL_INTERVAL})"
        )
        watch_parser.add_argument(
            "-d", "--duration", type=float, default=None,
            help="Duration to watch in seconds (default: infinite)"
        )

        # report 命令 / report command
        report_parser = subparsers.add_parser("report", help="Generate activity report")
        report_parser.add_argument(
            "-p", "--path", default=".",
            help="Repository path (default: current directory)"
        )
        report_parser.add_argument(
            "-f", "--format", choices=["terminal", "json", "markdown"], default="terminal",
            help="Output format (default: terminal)"
        )
        report_parser.add_argument(
            "-o", "--output", default=None,
            help="Output file path (required for json/markdown)"
        )
        report_parser.add_argument(
            "--days", type=int, default=DEFAULT_HEATMAP_DAYS,
            help=f"Number of days to analyze (default: {DEFAULT_HEATMAP_DAYS})"
        )

        # heatmap 命令 / heatmap command
        heatmap_parser = subparsers.add_parser("heatmap", help="Display activity heatmap")
        heatmap_parser.add_argument(
            "-p", "--path", default=".",
            help="Repository path (default: current directory)"
        )
        heatmap_parser.add_argument(
            "--type", choices=["hourly", "daily"], default="daily",
            help="Heatmap type (default: daily)"
        )
        heatmap_parser.add_argument(
            "--days", type=int, default=DEFAULT_HEATMAP_DAYS,
            help=f"Number of days to analyze (default: {DEFAULT_HEATMAP_DAYS})"
        )

        # alert 命令 / alert command
        alert_parser = subparsers.add_parser("alert", help="Configure and manage alert rules")
        alert_parser.add_argument(
            "-p", "--path", default=".",
            help="Repository path (default: current directory)"
        )
        alert_parser.add_argument(
            "--add-keyword", metavar="KEYWORD",
            help="Add a keyword alert rule"
        )
        alert_parser.add_argument(
            "--level", choices=["INFO", "WARNING", "CRITICAL"], default="WARNING",
            help="Alert level for keyword (default: WARNING)"
        )
        alert_parser.add_argument(
            "--whitelist", metavar="AUTHOR",
            help="Add author to whitelist"
        )
        alert_parser.add_argument(
            "--blacklist", metavar="AUTHOR",
            help="Add author to blacklist"
        )
        alert_parser.add_argument(
            "--show", action="store_true",
            help="Show current alert configuration"
        )
        alert_parser.add_argument(
            "--test", action="store_true",
            help="Run alert engine on recent commits"
        )

        # dashboard 命令 / dashboard command
        dash_parser = subparsers.add_parser("dashboard", help="Launch TUI dashboard")
        dash_parser.add_argument(
            "-p", "--path", default=".",
            help="Repository path (default: current directory)"
        )

        # stats 命令 / stats command
        stats_parser = subparsers.add_parser("stats", help="Display repository statistics")
        stats_parser.add_argument(
            "-p", "--path", default=".",
            help="Repository path (default: current directory)"
        )

        # remote 命令 / remote command
        remote_parser = subparsers.add_parser("remote", help="Monitor remote GitHub repository")
        remote_parser.add_argument(
            "repo", help="GitHub repository (format: owner/repo)"
        )
        remote_parser.add_argument(
            "--token", default=None,
            help="GitHub personal access token"
        )
        remote_parser.add_argument(
            "--watch", action="store_true",
            help="Continuously watch for new events"
        )
        remote_parser.add_argument(
            "-i", "--interval", type=int, default=60,
            help="Poll interval in seconds (default: 60)"
        )

        return parser

    def run(self, args: Optional[List[str]] = None) -> None:
        """
        执行CLI命令 / Execute CLI command
        解析参数并分发到对应的处理函数。
        Parses arguments and dispatches to the corresponding handler.
        """
        parsed = self.parser.parse_args(args)

        if not parsed.command:
            self.parser.print_help()
            return

        command_map = {
            "watch": self._cmd_watch,
            "report": self._cmd_report,
            "heatmap": self._cmd_heatmap,
            "alert": self._cmd_alert,
            "dashboard": self._cmd_dashboard,
            "stats": self._cmd_stats,
            "remote": self._cmd_remote,
        }

        handler = command_map.get(parsed.command)
        if handler:
            handler(parsed)
        else:
            self.parser.print_help()

    def _cmd_watch(self, args: argparse.Namespace) -> None:
        """处理watch命令 / Handle watch command"""
        monitor = GitEventMonitor(args.path, args.interval)
        monitor.watch(duration=args.duration)

    def _cmd_report(self, args: argparse.Namespace) -> None:
        """处理report命令 / Handle report command"""
        exporter = ReportExporter(args.path)

        if args.format == "terminal":
            exporter.export_terminal(args.days)
        elif args.format == "json":
            output = args.output or "gitpulse_report.json"
            exporter.export_json(output, args.days)
        elif args.format == "markdown":
            output = args.output or "gitpulse_report.md"
            exporter.export_markdown(output, args.days)

    def _cmd_heatmap(self, args: argparse.Namespace) -> None:
        """处理heatmap命令 / Handle heatmap command"""
        gen = HeatmapGenerator(args.path)

        if args.type == "hourly":
            print(gen.generate_hourly_heatmap(args.days))
        else:
            print(gen.generate_daily_heatmap(args.days))

    def _cmd_alert(self, args: argparse.Namespace) -> None:
        """处理alert命令 / Handle alert command"""
        config_mgr = ConfigManager()
        config = config_mgr.load()

        if args.show:
            self._show_alert_config(config)
            return

        alerts_config = config.get("alerts", {})

        if args.add_keyword:
            keywords = alerts_config.get("keywords", {})
            keywords[args.add_keyword] = args.level
            alerts_config["keywords"] = keywords
            config["alerts"] = alerts_config
            config_mgr.save()
            print(f"{Colors.GREEN}Added keyword alert: '{args.add_keyword}' (level: {args.level}){Colors.RESET}")

        if args.whitelist:
            whitelist = set(alerts_config.get("whitelist", []))
            whitelist.add(args.whitelist)
            alerts_config["whitelist"] = list(whitelist)
            config["alerts"] = alerts_config
            config_mgr.save()
            print(f"{Colors.GREEN}Added '{args.whitelist}' to whitelist{Colors.RESET}")

        if args.blacklist:
            blacklist = set(alerts_config.get("blacklist", []))
            blacklist.add(args.blacklist)
            alerts_config["blacklist"] = list(blacklist)
            config["alerts"] = alerts_config
            config_mgr.save()
            print(f"{Colors.GREEN}Added '{args.blacklist}' to blacklist{Colors.RESET}")

        if args.test:
            self._test_alerts(args.path, config)

    def _show_alert_config(self, config: Dict[str, Any]) -> None:
        """显示告警配置 / Show alert configuration"""
        alerts = config.get("alerts", {})
        print(f"\n{Colors.BOLD}{Colors.CYAN}--- Alert Configuration ---{Colors.RESET}")
        print(f"  Enabled: {alerts.get('enabled', True)}")
        print(f"  Silence Period: {config.get('silence_period', DEFAULT_ALERT_SILENCE)}s")

        whitelist = alerts.get("whitelist", [])
        print(f"\n  {Colors.BOLD}Whitelist ({len(whitelist)}):{Colors.RESET}")
        for author in whitelist:
            print(f"    {Colors.GREEN}+ {author}{Colors.RESET}")

        blacklist = alerts.get("blacklist", [])
        print(f"\n  {Colors.BOLD}Blacklist ({len(blacklist)}):{Colors.RESET}")
        for author in blacklist:
            print(f"    {Colors.RED}- {author}{Colors.RESET}")

        keywords = alerts.get("keywords", {})
        print(f"\n  {Colors.BOLD}Keywords ({len(keywords)}):{Colors.RESET}")
        for keyword, level in keywords.items():
            print(f"    {Colors.YELLOW}! {keyword}{Colors.RESET} -> {level}")
        print()

    def _test_alerts(self, repo_path: str, config: Dict[str, Any]) -> None:
        """
        测试告警引擎 / Test alert engine
        在最近的提交上运行告警引擎进行测试。
        Runs the alert engine on recent commits for testing.
        """
        engine = AlertEngine()

        # 加载配置 / Load configuration
        alerts_config = config.get("alerts", {})
        engine.set_whitelist(set(alerts_config.get("whitelist", [])))
        engine.set_blacklist(set(alerts_config.get("blacklist", [])))
        for keyword, level in alerts_config.get("keywords", {}).items():
            engine.add_keyword(keyword, AlertLevel(level))

        # 获取最近提交 / Get recent commits
        _, stdout, _ = run_git_command([
            "log", "-10", "--pretty=format:%H|%an|%aI|%s", "--no-merges"
        ], repo_path)

        if not stdout:
            print(f"{Colors.YELLOW}No commits found to test.{Colors.RESET}")
            return

        print(f"\n{Colors.BOLD}{Colors.CYAN}--- Testing Alert Engine ---{Colors.RESET}")
        all_alerts: List[Alert] = []
        for line in stdout.splitlines():
            parts = line.split("|", 3)
            if len(parts) < 4:
                continue
            try:
                timestamp = datetime.datetime.fromisoformat(parts[2])
            except (ValueError, TypeError):
                timestamp = datetime.datetime.now()

            event = GitEvent(
                event_type=EventType.COMMIT,
                event_id=parts[0][:12],
                author=parts[1],
                timestamp=timestamp,
                message=parts[3],
                repo_path=repo_path,
            )
            triggered = engine.evaluate(event)
            all_alerts.extend(triggered)

        if all_alerts:
            print(f"\n  {Colors.RED}{len(all_alerts)} alert(s) triggered:{Colors.RESET}")
            for alert in all_alerts:
                level_color = {
                    AlertLevel.INFO: Colors.CYAN,
                    AlertLevel.WARNING: Colors.YELLOW,
                    AlertLevel.CRITICAL: Colors.RED,
                }.get(alert.rule.level, Colors.WHITE)
                print(f"  {level_color}[{alert.rule.level.value}]{Colors.RESET} {alert.message}")
        else:
            print(f"  {Colors.GREEN}No alerts triggered.{Colors.RESET}")
        print()

    def _cmd_dashboard(self, args: argparse.Namespace) -> None:
        """处理dashboard命令 / Handle dashboard command"""
        dashboard = TUIDashboard(args.path)
        dashboard.run()

    def _cmd_stats(self, args: argparse.Namespace) -> None:
        """处理stats命令 / Handle stats command"""
        stats = RepoStats(args.path)
        stats.display_stats()

    def _cmd_remote(self, args: argparse.Namespace) -> None:
        """处理remote命令 / Handle remote command"""
        parsed = parse_github_repo(args.repo)
        if not parsed:
            print(f"{Colors.RED}Invalid repository format. Use: owner/repo{Colors.RESET}")
            return

        owner, repo = parsed
        token = args.token or os.environ.get("GITHUB_TOKEN", "")

        monitor = GitHubRemoteMonitor(token or None)

        if args.watch:
            print(f"{Colors.GREEN}{APP_NAME} watching remote: {owner}/{repo}{Colors.RESET}")
            print(f"{Colors.DIM}Poll interval: {args.interval}s | Press Ctrl+C to stop{Colors.RESET}")
            print("-" * 60)

            def signal_handler(signum: int, frame: Any) -> None:
                sys.exit(0)

            signal.signal(signal.SIGINT, signal_handler)

            try:
                while True:
                    events = monitor.fetch_events(owner, repo)
                    if events:
                        for event in events:
                            print(
                                f"{Colors.GREEN}[R]{Colors.RESET} "
                                f"{Colors.DIM}{event.timestamp.strftime('%H:%M:%S')}{Colors.RESET} "
                                f"{Colors.BOLD}{event.author:<15}{Colors.RESET} "
                                f"{truncate_text(event.message, 50)}"
                            )
                    else:
                        print(f"{Colors.DIM}  No new events{Colors.RESET}")
                    time.sleep(args.interval)
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}Stopped watching.{Colors.RESET}")
        else:
            events = monitor.fetch_events(owner, repo)
            if events:
                print(f"\n{Colors.BOLD}Recent events for {owner}/{repo}:{Colors.RESET}\n")
                for event in events[:20]:
                    print(
                        f"  {Colors.DIM}{event.timestamp.strftime('%Y-%m-%d %H:%M')}{Colors.RESET} "
                        f"{Colors.BOLD}{event.author:<15}{Colors.RESET} "
                        f"{truncate_text(event.message, 50)}"
                    )
                print(f"\n  Total: {len(events)} events")
            else:
                print(f"{Colors.YELLOW}No recent events found for {owner}/{repo}{Colors.RESET}")

            # 显示速率限制 / Show rate limit
            rate_limit = monitor.check_rate_limit()
            if rate_limit and "rate" in rate_limit:
                rate = rate_limit["rate"]
                remaining = rate.get("remaining", 0)
                limit = rate.get("limit", 0)
                reset_time = rate.get("reset", 0)
                reset_dt = datetime.datetime.fromtimestamp(reset_time) if reset_time else None
                print(f"\n  {Colors.DIM}API Rate Limit: {remaining}/{limit}")
                if reset_dt:
                    print(f"  Resets at: {reset_dt.strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}")


# ============================================================================
# 入口点 / Entry Point
# ============================================================================

def main() -> None:
    """
    主入口函数 / Main entry point
    解析命令行参数并执行对应命令。
    Parses command-line arguments and executes the corresponding command.
    """
    # 检测是否支持颜色 / Check color support
    if not sys.stdout.isatty():
        Colors.disable()

    handler = CLIHandler()
    handler.run()


if __name__ == "__main__":
    main()
