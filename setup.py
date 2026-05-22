#!/usr/bin/env python3
"""
SYNTHIA DNA COM IA - SETUP
Configuração inicial da fundação
"""

from setuptools import setup, find_packages

setup(
    name="synthia-dna-ai",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.21.0",
        "scikit-learn>=1.0.0",
        "tensorflow>=2.8.0",  # Para IA real
        "torch>=1.12.0",      # Alternativa PyTorch
        "pandas>=1.4.0",
        "scipy>=1.8.0",
        "click>=8.0.0",       # CLI elegante
        "rich>=12.0.0",       # Console bonito
        "pathlib>=1.0.0",
        "tqdm>=4.64.0",       # Progress bars
    ],
    entry_points={
        "console_scripts": [
            "synthia=synthia_cli:main",
        ],
    },
)