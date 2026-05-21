#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitPulse 安装配置 / GitPulse setup configuration
用于通过 pip install 安装 GitPulse。
Used to install GitPulse via pip install.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read() if fh else ""

setup(
    name="gitpulse",
    version="1.0.0",
    author="GitPulse Team",
    author_email="gitpulse@example.com",
    description="Git仓库实时活动监控与智能告警CLI引擎",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitpulse/gitpulse",
    packages=find_packages(),
    py_modules=["gitpulse"],
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Version Control",
        "Topic :: System :: Monitoring",
        "Environment :: Console",
        "Operating System :: OS Independent",
        "Natural Language :: English",
        "Natural Language :: Chinese (Simplified)",
    ],
    keywords="git, monitoring, alerting, dashboard, cli, github",
    entry_points={
        "console_scripts": [
            "gitpulse=gitpulse:main",
        ],
    },
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
        ],
    },
)
