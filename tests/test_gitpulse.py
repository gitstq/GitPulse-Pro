#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitPulse 单元测试 / GitPulse unit tests
使用标准库 unittest 框架，零外部依赖。
Uses standard library unittest framework, zero external dependencies.
"""

import datetime
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch, MagicMock

# 将父目录加入路径以便导入 / Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gitpulse import (
    GitEvent,
    EventType,
    AlertLevel,
    AlertRule,
    Alert,
    EventCache,
    AlertEngine,
    HeatmapGenerator,
    ReportExporter,
    RepoStats,
    ConfigManager,
    CLIHandler,
    Colors,
    generate_event_id,
    run_git_command,
    is_git_repo,
    format_duration,
    truncate_text,
    parse_github_repo,
    VERSION,
    APP_NAME,
)


class TestGitEvent(unittest.TestCase):
    """GitEvent 数据模型测试 / GitEvent data model tests"""

    def test_create_commit_event(self) -> None:
        """测试创建提交事件 / Test creating a commit event"""
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="abc123",
            author="testuser",
            timestamp=datetime.datetime(2024, 1, 15, 10, 30, 0),
            message="Add new feature",
            branch="main",
            repo_path="/tmp/test",
        )
        self.assertEqual(event.event_type, EventType.COMMIT)
        self.assertEqual(event.event_id, "abc123")
        self.assertEqual(event.author, "testuser")
        self.assertEqual(event.message, "Add new feature")
        self.assertEqual(event.branch, "main")

    def test_event_to_dict(self) -> None:
        """测试事件序列化为字典 / Test event serialization to dict"""
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="def456",
            author="dev",
            timestamp=datetime.datetime(2024, 6, 1, 12, 0, 0),
            message="Fix bug",
        )
        d = event.to_dict()
        self.assertEqual(d["event_type"], "commit")
        self.assertEqual(d["event_id"], "def456")
        self.assertEqual(d["author"], "dev")
        self.assertEqual(d["message"], "Fix bug")
        self.assertIn("timestamp", d)

    def test_event_from_dict(self) -> None:
        """测试从字典创建事件 / Test creating event from dict"""
        data = {
            "event_type": "pull_request",
            "event_id": "pr001",
            "author": "contributor",
            "timestamp": "2024-03-20T08:00:00",
            "message": "Merge feature branch",
            "branch": "feature-x",
        }
        event = GitEvent.from_dict(data)
        self.assertEqual(event.event_type, EventType.PULL_REQUEST)
        self.assertEqual(event.author, "contributor")
        self.assertEqual(event.branch, "feature-x")

    def test_event_roundtrip(self) -> None:
        """测试事件序列化和反序列化的往返一致性 / Test event serialization roundtrip"""
        original = GitEvent(
            event_type=EventType.TAG,
            event_id="tag-v1",
            author="releaser",
            timestamp=datetime.datetime(2024, 7, 4, 0, 0, 0),
            message="Release v1.0.0",
            metadata={"tag": "v1.0.0"},
        )
        d = original.to_dict()
        restored = GitEvent.from_dict(d)
        self.assertEqual(restored.event_type, original.event_type)
        self.assertEqual(restored.event_id, original.event_id)
        self.assertEqual(restored.author, original.author)
        self.assertEqual(restored.message, original.message)
        self.assertEqual(restored.metadata, original.metadata)


class TestEventCache(unittest.TestCase):
    """事件缓存测试 / Event cache tests"""

    def test_add_and_contains(self) -> None:
        """测试添加和查询事件 / Test adding and querying events"""
        cache = EventCache(max_size=10)
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="unique1",
            author="user1",
            timestamp=datetime.datetime.now(),
            message="Test commit",
        )
        self.assertTrue(cache.add(event))
        self.assertTrue(cache.contains("unique1"))
        self.assertFalse(cache.contains("nonexistent"))

    def test_deduplication(self) -> None:
        """测试事件去重 / Test event deduplication"""
        cache = EventCache()
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="dup1",
            author="user1",
            timestamp=datetime.datetime.now(),
            message="Duplicate",
        )
        self.assertTrue(cache.add(event))
        self.assertFalse(cache.add(event))  # 第二次添加应返回 False / Second add should return False
        self.assertEqual(cache.size(), 1)

    def test_lru_eviction(self) -> None:
        """测试LRU淘汰策略 / Test LRU eviction strategy"""
        cache = EventCache(max_size=3)
        for i in range(5):
            event = GitEvent(
                event_type=EventType.COMMIT,
                event_id=f"evt{i}",
                author="user",
                timestamp=datetime.datetime.now(),
                message=f"Commit {i}",
            )
            cache.add(event)
        # 缓存大小不应超过 max_size / Cache size should not exceed max_size
        self.assertEqual(cache.size(), 3)
        # 最早的事件应被淘汰 / Earliest events should be evicted
        self.assertFalse(cache.contains("evt0"))
        self.assertFalse(cache.contains("evt1"))
        self.assertTrue(cache.contains("evt4"))

    def test_clear(self) -> None:
        """测试清空缓存 / Test clearing cache"""
        cache = EventCache()
        for i in range(5):
            event = GitEvent(
                event_type=EventType.COMMIT,
                event_id=f"clear{i}",
                author="user",
                timestamp=datetime.datetime.now(),
            )
            cache.add(event)
        cache.clear()
        self.assertEqual(cache.size(), 0)


class TestAlertEngine(unittest.TestCase):
    """告警引擎测试 / Alert engine tests"""

    def setUp(self) -> None:
        """设置测试环境 / Set up test environment"""
        self.engine = AlertEngine(silence_period=0)  # 禁用静默期 / Disable silence period

    def test_blacklist_alert(self) -> None:
        """测试黑名单告警 / Test blacklist alert"""
        self.engine.set_blacklist({"suspicious-user"})
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="bl1",
            author="suspicious-user",
            timestamp=datetime.datetime.now(),
            message="Test commit",
        )
        alerts = self.engine.evaluate(event)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0].rule.level, AlertLevel.CRITICAL)

    def test_whitelist_skip(self) -> None:
        """测试白名单跳过 / Test whitelist skip"""
        self.engine.set_whitelist({"trusted-bot"})
        self.engine.set_blacklist({"trusted-bot"})  # 同时在黑名单中 / Also in blacklist
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="wl1",
            author="trusted-bot",
            timestamp=datetime.datetime.now(),
            message="Automated commit",
        )
        alerts = self.engine.evaluate(event)
        self.assertEqual(len(alerts), 0)  # 白名单优先 / Whitelist takes priority

    def test_keyword_alert(self) -> None:
        """测试关键词告警 / Test keyword alert"""
        self.engine.add_keyword("security", AlertLevel.CRITICAL)
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="kw1",
            author="dev",
            timestamp=datetime.datetime.now(),
            message="Fix security vulnerability in auth module",
        )
        alerts = self.engine.evaluate(event)
        self.assertTrue(len(alerts) >= 1)
        self.assertEqual(alerts[0].rule.level, AlertLevel.CRITICAL)

    def test_custom_rule(self) -> None:
        """测试自定义规则 / Test custom rule"""
        rule = AlertRule(
            name="test_rule",
            level=AlertLevel.WARNING,
            condition="author:testuser",
            description="Test rule for specific author",
        )
        self.engine.add_rule(rule)
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="cr1",
            author="testuser",
            timestamp=datetime.datetime.now(),
            message="Some commit",
        )
        alerts = self.engine.evaluate(event)
        self.assertTrue(any(a.rule.name == "test_rule" for a in alerts))

    def test_silence_period(self) -> None:
        """测试告警静默期 / Test alert silence period"""
        engine = AlertEngine(silence_period=60)  # 60秒静默期 / 60s silence period
        engine.set_blacklist({"noisy-user"})
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="sp1",
            author="noisy-user",
            timestamp=datetime.datetime.now(),
            message="Commit 1",
        )
        # 第一次应触发 / First should trigger
        alerts1 = engine.evaluate(event)
        self.assertEqual(len(alerts1), 1)
        # 第二次应在静默期内 / Second should be in silence period
        alerts2 = engine.evaluate(event)
        self.assertEqual(len(alerts2), 0)


class TestUtilityFunctions(unittest.TestCase):
    """工具函数测试 / Utility function tests"""

    def test_generate_event_id(self) -> None:
        """测试事件ID生成 / Test event ID generation"""
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="test",
            author="user",
            timestamp=datetime.datetime(2024, 1, 1, 0, 0, 0),
            message="Test message",
        )
        eid = generate_event_id(event)
        self.assertIsInstance(eid, str)
        self.assertEqual(len(eid), 16)

    def test_generate_event_id_deterministic(self) -> None:
        """测试事件ID生成的确定性 / Test event ID generation determinism"""
        event1 = GitEvent(
            event_type=EventType.COMMIT,
            event_id="test",
            author="user",
            timestamp=datetime.datetime(2024, 1, 1, 0, 0, 0),
            message="Same message",
        )
        event2 = GitEvent(
            event_type=EventType.COMMIT,
            event_id="test",
            author="user",
            timestamp=datetime.datetime(2024, 1, 1, 0, 0, 0),
            message="Same message",
        )
        self.assertEqual(generate_event_id(event1), generate_event_id(event2))

    def test_format_duration(self) -> None:
        """测试持续时间格式化 / Test duration formatting"""
        self.assertEqual(format_duration(30), "30s")
        self.assertEqual(format_duration(90), "1m 30s")
        self.assertEqual(format_duration(3700), "1h 1m")

    def test_truncate_text(self) -> None:
        """测试文本截断 / Test text truncation"""
        self.assertEqual(truncate_text("short", 10), "short")
        self.assertEqual(truncate_text("a" * 60, 50), "a" * 47 + "...")
        self.assertEqual(truncate_text("exact", 5), "exact")

    def test_parse_github_repo(self) -> None:
        """测试GitHub仓库标识解析 / Test GitHub repo identifier parsing"""
        self.assertEqual(parse_github_repo("owner/repo"), ("owner", "repo"))
        self.assertEqual(parse_github_repo("https://github.com/org/project"), ("org", "project"))
        self.assertEqual(parse_github_repo("https://github.com/org/project/"), ("org", "project"))
        self.assertIsNone(parse_github_repo("invalid"))
        self.assertIsNone(parse_github_repo(""))


class TestConfigManager(unittest.TestCase):
    """配置管理器测试 / Config manager tests"""

    def test_default_config(self) -> None:
        """测试默认配置 / Test default configuration"""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w") as f:
            config_path = f.name
        try:
            mgr = ConfigManager(config_path)
            config = mgr.load()
            self.assertIn("poll_interval", config)
            self.assertIn("alerts", config)
            self.assertIn("github", config)
            self.assertEqual(config["poll_interval"], 5)
        finally:
            os.unlink(config_path)

    def test_save_and_load(self) -> None:
        """测试配置保存和加载 / Test config save and load"""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w") as f:
            config_path = f.name
        try:
            mgr = ConfigManager(config_path)
            mgr.config["poll_interval"] = 10
            mgr.config["alerts"]["whitelist"] = ["bot1", "bot2"]
            mgr.save()

            mgr2 = ConfigManager(config_path)
            config = mgr2.load()
            self.assertEqual(config["poll_interval"], 10)
            self.assertEqual(config["alerts"]["whitelist"], ["bot1", "bot2"])
        finally:
            os.unlink(config_path)


class TestColors(unittest.TestCase):
    """颜色常量测试 / Color constants tests"""

    def test_disable_colors(self) -> None:
        """测试禁用颜色 / Test disabling colors"""
        Colors.disable()
        self.assertEqual(Colors.RED, "")
        self.assertEqual(Colors.GREEN, "")
        self.assertEqual(Colors.RESET, "")
        # 恢复颜色以避免影响其他测试 / Restore colors to avoid affecting other tests
        Colors.RED = "\033[91m"
        Colors.GREEN = "\033[92m"
        Colors.RESET = "\033[0m"


class TestCLIHandler(unittest.TestCase):
    """CLI处理器测试 / CLI handler tests"""

    def test_version(self) -> None:
        """测试版本号 / Test version number"""
        self.assertEqual(VERSION, "1.0.0")

    def test_app_name(self) -> None:
        """测试应用名称 / Test app name"""
        self.assertEqual(APP_NAME, "GitPulse")

    def test_parser_creation(self) -> None:
        """测试参数解析器创建 / Test parser creation"""
        handler = CLIHandler()
        self.assertIsNotNone(handler.parser)

    def test_parse_watch_command(self) -> None:
        """测试解析 watch 命令 / Test parsing watch command"""
        handler = CLIHandler()
        parsed = handler.parser.parse_args(["watch", "-i", "10"])
        self.assertEqual(parsed.command, "watch")
        self.assertEqual(parsed.interval, 10)

    def test_parse_report_command(self) -> None:
        """测试解析 report 命令 / Test parsing report command"""
        handler = CLIHandler()
        parsed = handler.parser.parse_args(["report", "-f", "json", "-o", "out.json"])
        self.assertEqual(parsed.command, "report")
        self.assertEqual(parsed.format, "json")
        self.assertEqual(parsed.output, "out.json")

    def test_parse_stats_command(self) -> None:
        """测试解析 stats 命令 / Test parsing stats command"""
        handler = CLIHandler()
        parsed = handler.parser.parse_args(["stats"])
        self.assertEqual(parsed.command, "stats")

    def test_parse_no_command(self) -> None:
        """测试无命令时解析 / Test parsing with no command"""
        handler = CLIHandler()
        parsed = handler.parser.parse_args([])
        self.assertIsNone(parsed.command)


class TestAlertDataModels(unittest.TestCase):
    """告警数据模型测试 / Alert data model tests"""

    def test_alert_rule_to_dict(self) -> None:
        """测试告警规则序列化 / Test alert rule serialization"""
        rule = AlertRule(
            name="test_rule",
            level=AlertLevel.WARNING,
            condition="contains:fix",
            description="Test description",
        )
        d = rule.to_dict()
        self.assertEqual(d["name"], "test_rule")
        self.assertEqual(d["level"], "WARNING")
        self.assertEqual(d["condition"], "contains:fix")
        self.assertTrue(d["enabled"])

    def test_alert_to_dict(self) -> None:
        """测试告警序列化 / Test alert serialization"""
        rule = AlertRule(
            name="kw_alert",
            level=AlertLevel.CRITICAL,
            condition="keyword:secret",
        )
        event = GitEvent(
            event_type=EventType.COMMIT,
            event_id="a1",
            author="dev",
            timestamp=datetime.datetime(2024, 1, 1),
            message="Fixed secret leak",
        )
        alert = Alert(rule=rule, event=event, message="Secret keyword found")
        d = alert.to_dict()
        self.assertEqual(d["rule_name"], "kw_alert")
        self.assertEqual(d["level"], "CRITICAL")
        self.assertEqual(d["message"], "Secret keyword found")


class TestEventType(unittest.TestCase):
    """事件类型枚举测试 / Event type enum tests"""

    def test_event_type_values(self) -> None:
        """测试事件类型值 / Test event type values"""
        self.assertEqual(EventType.COMMIT.value, "commit")
        self.assertEqual(EventType.BRANCH.value, "branch")
        self.assertEqual(EventType.TAG.value, "tag")
        self.assertEqual(EventType.PULL_REQUEST.value, "pull_request")
        self.assertEqual(EventType.ISSUE.value, "issue")
        self.assertEqual(EventType.RELEASE.value, "release")
        self.assertEqual(EventType.UNKNOWN.value, "unknown")

    def test_event_type_from_string(self) -> None:
        """测试从字符串创建事件类型 / Test creating event type from string"""
        self.assertEqual(EventType("commit"), EventType.COMMIT)
        self.assertEqual(EventType("pull_request"), EventType.PULL_REQUEST)


if __name__ == "__main__":
    unittest.main()
