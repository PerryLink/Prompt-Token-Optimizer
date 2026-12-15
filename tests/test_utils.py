"""测试工具函数"""
import pytest
from prompt_token_optimizer.utils import (
    OptimizerMode,
    get_stopwords,
    calculate_cost,
    extract_code_blocks,
    extract_urls,
    extract_quoted_text,
    extract_emails,
    PROTECTED_WORDS,
)


def test_get_stopwords():
    """测试获取停用词列表"""
    conservative = get_stopwords(OptimizerMode.CONSERVATIVE)
    balanced = get_stopwords(OptimizerMode.BALANCED)
    aggressive = get_stopwords(OptimizerMode.AGGRESSIVE)

    assert len(conservative) < len(balanced) < len(aggressive)
    assert "the" in conservative
    assert "not" not in conservative  # 保护词不应在停用词中


def test_protected_words():
    """测试保护词不在停用词中"""
    for mode in OptimizerMode:
        stopwords = get_stopwords(mode)
        for word in PROTECTED_WORDS:
            assert word not in stopwords


def test_calculate_cost():
    """测试成本计算"""
    cost = calculate_cost(1000, "openai", "gpt-4", "input")
    assert cost > 0
    assert cost == 0.03  # 1000 tokens * $30/1M = $0.03


def test_extract_code_blocks():
    """测试提取代码块"""
    text = "Use this code: ```python\nprint('hello')\n``` in your script"
    regions = extract_code_blocks(text)
    assert len(regions) == 1
    assert "print('hello')" in regions[0][2]


def test_extract_inline_code():
    """测试提取行内代码"""
    text = "Use `print('hello')` function"
    regions = extract_code_blocks(text)
    assert len(regions) == 1
    assert "`print('hello')`" in regions[0][2]


def test_extract_urls():
    """测试提取 URL"""
    text = "Visit https://example.com for more info"
    regions = extract_urls(text)
    assert len(regions) == 1
    assert "https://example.com" in regions[0][2]


def test_extract_quoted_text():
    """测试提取引号内容"""
    text = 'He said "hello world" to me'
    regions = extract_quoted_text(text)
    assert len(regions) == 1
    assert '"hello world"' in regions[0][2]


def test_extract_emails():
    """测试提取邮箱"""
    text = "Contact me at test@example.com"
    regions = extract_emails(text)
    assert len(regions) == 1
    assert "test@example.com" in regions[0][2]


def test_calculate_cost_uses_longest_model_prefix():
    assert calculate_cost(1000, "openai", "gpt-4-turbo-preview", "input") == pytest.approx(0.01)
    assert calculate_cost(
        1000, "anthropic", "claude-3-5-sonnet-20241022", "input"
    ) == pytest.approx(0.003)
    assert calculate_cost(1000, "openai", "gpt-4o", "input") == pytest.approx(0.005)


def test_calculate_cost_warns_for_unknown_model():
    with pytest.warns(UserWarning, match="未知模型"):
        cost = calculate_cost(1000, "openai", "totally-new-model", "input")
    assert cost == pytest.approx(0.03)
