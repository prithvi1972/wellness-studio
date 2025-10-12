#!/usr/bin/env python3
"""
Setup script for Screen Time Tracker
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_path.exists():
    requirements = requirements_path.read_text().strip().split('\n')
    requirements = [req.strip() for req in requirements if req.strip() and not req.startswith('#')]

setup(
    name="screen-time-tracker",
    version="1.0.0",
    author="Prithvi Anand",
    author_email="prithvi1972@gmail.com",
    description="A comprehensive screen time tracking system with web dashboard and daemon service",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/prithvi1972/wellness-studio",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Desktop Environment",
        "Topic :: System :: Monitoring",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
    },
    entry_points={
        "console_scripts": [
            "screen-time=screen_time.cli.main:main",
            "screen-time-daemon=screen_time.daemon.daemon:main",
            "screen-time-web=screen_time.web.server:main",
        ],
    },
    include_package_data=True,
    package_data={
        "screen_time": [
            "web/templates/*.html",
            "web/static/css/*.css",
            "web/static/js/*.js",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/prithvi1972/wellness-studio/issues",
        "Source": "https://github.com/prithvi1972/wellness-studio",
        "Documentation": "https://github.com/prithvi1972/wellness-studio/tree/main/screen-time/.knowledge",
    },
)
