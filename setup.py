#!/usr/bin/env python3
"""
Setup script for Yui AI Companion
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "Yui AI Companion - A cheerful, empathetic desktop AI companion"

# Read requirements
def read_requirements():
    req_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(req_path):
        with open(req_path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name="yui-ai-companion",
    version="1.0.0",
    description="A cheerful, empathetic desktop AI companion inspired by Marin Kitagawa",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    author="Yui Development Team",
    author_email="yui@example.com",
    url="https://github.com/yourusername/yui-ai-companion",
    
    packages=find_packages(),
    include_package_data=True,
    
    install_requires=read_requirements(),
    
    extras_require={
        'dev': [
            'pytest>=7.4.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
            'mypy>=1.0.0'
        ],
        'advanced': [
            'ultralytics>=8.0.0',  # YOLO for object detection
            'sentence-transformers>=2.2.0',  # For semantic search
        ]
    },
    
    python_requires=">=3.8",
    
    entry_points={
        'console_scripts': [
            'yui=main:main',
        ],
    },
    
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
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Multimedia :: Sound/Audio :: Speech",
        "Topic :: Desktop Environment",
    ],
    
    keywords="ai companion chatbot voice assistant desktop empathy emotional-intelligence",
    
    project_urls={
        "Bug Reports": "https://github.com/yourusername/yui-ai-companion/issues",
        "Source": "https://github.com/yourusername/yui-ai-companion",
        "Documentation": "https://github.com/yourusername/yui-ai-companion/wiki",
    },
)