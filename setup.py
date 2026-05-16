"""
setup.py
--------
Minimal setup for installing file-automator as a package / CLI tool.
"""

from setuptools import setup, find_packages

setup(
    name="file-automator",
    version="1.0.0",
    author="Your Name",
    author_email="you@example.com",
    description="A production-level Python tool to automatically organise files into categorised folders.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/file-automator",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[],  # zero runtime dependencies — stdlib only
    extras_require={
        "dev": ["pytest>=7.4.0", "pytest-cov>=4.1.0"],
    },
    entry_points={
        "console_scripts": [
            "file-automator=src.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Utilities",
        "Topic :: System :: Filesystems",
    ],
    keywords="file organizer automation productivity cli",
    include_package_data=True,
)
