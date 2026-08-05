"""Setup configuration for fam-redline."""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="fam-redline",
    version="0.1.0",
    author="Ben Gardner",
    description="Generate tracked-change redlines for Foreign Affairs Manual policy documents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/fam-redline",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "python-docx>=0.8.11",
        "beautifulsoup4>=4.12.0",
        "lxml>=4.9.0",
        "openpyxl>=3.10.0",
    ],
    entry_points={
        "console_scripts": [
            "fam-redline=fam_redline.cli:main",
        ],
    },
)
