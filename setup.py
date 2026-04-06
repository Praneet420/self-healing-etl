"""
setup.py
Installation script for the Self-Healing ETL project.

Enables:
- pip install -e .
- CLI accessibility
- Optional dev + test dependencies

Author: Praneet Patnaik
"""

from setuptools import setup, find_packages

setup(
    name="self_healing_etl",
    version="1.0.0",
    author="Praneet Patnaik",
    description="AI-powered self-healing ETL pipeline (Master's thesis implementation)",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "pandas",
        "numpy",
        "scikit-learn",
        "matplotlib",
        "seaborn",
        "joblib",
        "streamlit",
        "transformers",
        "PyPDF2",
        "python-docx",
        "fastapi",
        "uvicorn",
        "graphviz",
        "nbconvert",
        "torch",
        "stable-baselines3",
        "faiss-cpu",
        "langchain",
        "chromadb"
    ],
    extras_require={
        "dev": ["black", "flake8", "ipython"],
        "test": ["pytest", "unittest"],
        "latex": ["pylatexenc"]
    },
    entry_points={
        "console_scripts": [
            "etl-cli=run:main",
        ]
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Topic :: Scientific/Engineering :: Information Analysis",
    ],
)
