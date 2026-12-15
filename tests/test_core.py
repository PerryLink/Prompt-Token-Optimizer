"""测试核心功能"""
import pytest
from prompt_token_optimizer.core import (
    TokenCounter,
    PromptOptimizer,
    OptimizationResult,
)
from prompt_token_optimizer.utils import OptimizerMode


def test_token_counter_openai():
    """测试 OpenAI token 计数"""
    text = "Hello world"
    tokens = TokenCounter.count_openai(text, "gpt-4")
    assert tokens > 0
    assert tokens < 10  # "Hello world" 应该少于 10 tokens


def test_token_counter_anthropic():
    """测试 Anthropic token 计数"""
    text = "Hello world"
    tokens = TokenCounter.count_anthropic(text)
    assert tokens > 0


def test_preserve_negation():
    """测试保留否定词"""
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = "This is not a good idea"
    result = optimizer.optimize(text)
    assert "not" in result.optimized_text.lower()


def test_preserve_code_blocks():
    """测试保留代码块"""
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = "Use this code: ```print('hello')``` in your script"
    result = optimizer.optimize(text)
    assert "print('hello')" in result.optimized_text


def test_preserve_urls():
    """测试保留 URL"""
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = "Visit https://example.com for more information"
    result = optimizer.optimize(text)
    assert "https://example.com" in result.optimized_text


def test_remove_stopwords():
    """测试移除停用词"""
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = "Please help me to understand this concept"
    result = optimizer.optimize(text)
    assert result.optimized_tokens < result.original_tokens
    assert result.reduction_percentage > 0


def test_optimization_modes():
    """测试不同优化模式"""
    text = "Please help me to understand this concept carefully"

    conservative = PromptOptimizer(mode=OptimizerMode.CONSERVATIVE).optimize(text)
    balanced = PromptOptimizer(mode=OptimizerMode.BALANCED).optimize(text)
    aggressive = PromptOptimizer(mode=OptimizerMode.AGGRESSIVE).optimize(text)

    # 激进模式应该移除更多 tokens
    assert conservative.tokens_saved <= balanced.tokens_saved <= aggressive.tokens_saved


def test_empty_text():
    """测试空文本"""
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = ""
    result = optimizer.optimize(text)
    assert result.original_tokens == 0
    assert result.optimized_tokens == 0


def test_no_stopwords():
    """测试无停用词文本"""
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = "Calculate sum array elements"
    result = optimizer.optimize(text)
    # 应该几乎没有变化
    assert result.reduction_percentage < 20


def test_optimization_result_fields():
    """测试优化结果字段"""
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = "Please help me"
    result = optimizer.optimize(text, provider="openai", model="gpt-4")

    assert isinstance(result, OptimizationResult)
    assert result.original_text == text
    assert result.optimized_text != ""
    assert result.original_tokens > 0
    assert result.optimized_tokens > 0
    assert result.tokens_saved >= 0
    assert result.reduction_percentage >= 0
    assert result.original_cost > 0
    assert result.optimized_cost > 0
    assert result.mode == OptimizerMode.BALANCED
    assert result.provider == "openai"
    assert result.model == "gpt-4"


def test_stopwords_inside_url_are_preserved():
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    result = optimizer.optimize("Visit https://example.com/the/path for info")
    assert "https://example.com/the/path" in result.optimized_text


def test_stopwords_inside_code_block_are_preserved():
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    text = "Use this: ```python\nreturn the result\n``` end"
    result = optimizer.optimize(text)
    assert "```python\nreturn the result\n```" in result.optimized_text


def test_stopwords_inside_quotes_are_preserved():
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    result = optimizer.optimize('He said "the quick brown fox" to me')
    assert '"the quick brown fox"' in result.optimized_text


def test_stopwords_inside_inline_code_and_email_are_preserved():
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    result = optimizer.optimize("Call `the_func` or email the@example.com for info")
    assert "`the_func`" in result.optimized_text
    assert "the@example.com" in result.optimized_text


def test_first_and_last_words_are_preserved_even_with_leading_space():
    optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)
    result = optimizer.optimize("  the cat sat on the mat")
    assert result.optimized_text.startswith("the")
    assert result.optimized_text.endswith("mat")
