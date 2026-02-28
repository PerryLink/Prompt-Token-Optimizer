"""Prompt Token Optimizer - 通过移除停用词优化 Prompt，减少 Token 使用和 API 成本

Copyright 2026 Chance Dean (novelnexusai@outlook.com)
Licensed under the Apache License 2.0
"""

__version__ = "0.1.0"
__author__ = "Chance Dean"
__email__ = "novelnexusai@outlook.com"
__license__ = "Apache-2.0"

from .core import PromptOptimizer, TokenCounter, OptimizationResult
from .utils import OptimizerMode

__all__ = ["PromptOptimizer", "TokenCounter", "OptimizationResult", "OptimizerMode"]
