"""核心优化引擎：Token 计数、停用词移除、智能语义保留"""
from dataclasses import dataclass
from typing import List, Tuple, Optional
import re
import tiktoken

from .utils import (
    OptimizerMode,
    get_stopwords,
    calculate_cost,
    extract_code_blocks,
    extract_urls,
    extract_quoted_text,
    extract_emails,
    is_in_protected_region,
    PROTECTED_WORDS,
)


@dataclass
class ProtectedRegion:
    """保护区域"""
    start: int
    end: int
    content: str
    type: str  # 'code', 'url', 'quote', 'email'


@dataclass
class OptimizationResult:
    """优化结果"""
    original_text: str
    optimized_text: str
    original_tokens: int
    optimized_tokens: int
    tokens_saved: int
    reduction_percentage: float
    original_cost: float
    optimized_cost: float
    cost_saved: float
    mode: OptimizerMode
    provider: str
    model: str


class TokenCounter:
    """多提供商 Token 计数器"""

    @staticmethod
    def count_openai(text: str, model: str = "gpt-4") -> int:
        """使用 tiktoken 计算 OpenAI token 数量"""
        try:
            # 根据模型选择编码器
            if "gpt-4" in model.lower():
                encoding = tiktoken.encoding_for_model("gpt-4")
            elif "gpt-3.5" in model.lower():
                encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
            else:
                encoding = tiktoken.get_encoding("cl100k_base")

            return len(encoding.encode(text))
        except Exception:
            # 降级到估算方法
            return TokenCounter._estimate_tokens(text)

    @staticmethod
    def count_anthropic(text: str) -> int:
        """估算 Anthropic token 数量（1 token ≈ 4 字符）"""
        return TokenCounter._estimate_tokens(text)

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        """估算 token 数量（通用方法）"""
        # 简单估算：1 token ≈ 4 字符
        return len(text) // 4

    @staticmethod
    def count_tokens(text: str, provider: str = "openai", model: str = "gpt-4") -> int:
        """统一接口：计算 token 数量"""
        provider = provider.lower()
        if provider == "openai":
            return TokenCounter.count_openai(text, model)
        elif provider == "anthropic":
            return TokenCounter.count_anthropic(text)
        else:
            return TokenCounter._estimate_tokens(text)


class PromptOptimizer:
    """核心优化器"""

    def __init__(self, mode: OptimizerMode = OptimizerMode.BALANCED, preserve_code: bool = True):
        self.mode = mode
        self.preserve_code = preserve_code
        self.stopwords = get_stopwords(mode)

    def optimize(self, text: str, provider: str = "openai", model: str = "gpt-4") -> OptimizationResult:
        """优化文本"""
        # 1. 计算原始 token 数量
        original_tokens = TokenCounter.count_tokens(text, provider, model)
        original_cost = calculate_cost(original_tokens, provider, model, "input")

        # 2. 提取保护区域
        protected_regions = self._extract_protected_regions(text)

        # 3. 移除停用词
        optimized_text = self._remove_stopwords(text, protected_regions)

        # 4. 计算优化后 token 数量
        optimized_tokens = TokenCounter.count_tokens(optimized_text, provider, model)
        optimized_cost = calculate_cost(optimized_tokens, provider, model, "input")

        # 5. 计算节省
        tokens_saved = original_tokens - optimized_tokens
        reduction_percentage = (tokens_saved / original_tokens * 100) if original_tokens > 0 else 0
        cost_saved = original_cost - optimized_cost

        return OptimizationResult(
            original_text=text,
            optimized_text=optimized_text,
            original_tokens=original_tokens,
            optimized_tokens=optimized_tokens,
            tokens_saved=tokens_saved,
            reduction_percentage=reduction_percentage,
            original_cost=original_cost,
            optimized_cost=optimized_cost,
            cost_saved=cost_saved,
            mode=self.mode,
            provider=provider,
            model=model,
        )

    def _extract_protected_regions(self, text: str) -> List[ProtectedRegion]:
        """提取所有保护区域"""
        regions = []

        if self.preserve_code:
            for start, end, content in extract_code_blocks(text):
                regions.append(ProtectedRegion(start, end, content, "code"))

        for start, end, content in extract_urls(text):
            regions.append(ProtectedRegion(start, end, content, "url"))

        for start, end, content in extract_quoted_text(text):
            regions.append(ProtectedRegion(start, end, content, "quote"))

        for start, end, content in extract_emails(text):
            regions.append(ProtectedRegion(start, end, content, "email"))

        # 按位置排序
        regions.sort(key=lambda r: r.start)
        return regions

    def _remove_stopwords(self, text: str, protected_regions: List[ProtectedRegion]) -> str:
        """智能移除停用词

        先按保护区域把文本切成受保护/非受保护片段，只在非受保护片段里删除
        停用词；保护区（URL、代码、引号、邮箱）的内容原样保留。
        """
        merged_regions = self._merge_regions(protected_regions)

        # 分割成句子（保留分隔符），同时记录每段在原文中的绝对位置
        sentences = re.split(r'([.!?]+\s+)', text)
        optimized_sentences = []

        current_pos = 0
        for sentence in sentences:
            if not sentence:
                continue
            sentence_end = current_pos + len(sentence)

            if not sentence.strip():
                optimized_sentences.append(sentence)
                current_pos = sentence_end
                continue

            # 句首/句尾词按“真正的单词 token”判断，避免标点或空白占位
            alpha_positions = [
                current_pos + match.start()
                for match in re.finditer(r'\b\w+\b|\W+', sentence)
                if match.group().isalpha()
            ]
            first_alpha = alpha_positions[0] if alpha_positions else None
            last_alpha = alpha_positions[-1] if alpha_positions else None

            optimized_sentences.append(
                self._remove_stopwords_in_segment(
                    sentence,
                    current_pos,
                    merged_regions,
                    first_alpha,
                    last_alpha,
                )
            )
            current_pos = sentence_end

        return ''.join(optimized_sentences).strip()

    @staticmethod
    def _merge_regions(regions: List[ProtectedRegion]) -> List[ProtectedRegion]:
        """合并重叠/相邻的保护区域，按起始位置排序"""
        if not regions:
            return []
        merged: List[ProtectedRegion] = []
        for region in sorted(regions, key=lambda item: (item.start, item.end)):
            if merged and region.start <= merged[-1].end:
                last = merged[-1]
                last.end = max(last.end, region.end)
                last.content = last.content + region.content
            else:
                merged.append(
                    ProtectedRegion(
                        region.start, region.end, region.content, region.type
                    )
                )
        return merged

    def _remove_stopwords_in_segment(
        self,
        segment: str,
        segment_start: int,
        regions: List[ProtectedRegion],
        first_alpha: Optional[int],
        last_alpha: Optional[int],
    ) -> str:
        """在单个句块内保护受保护区域，并只处理其余片段"""
        segment_end = segment_start + len(segment)
        output = []
        cursor = segment_start

        for region in regions:
            if region.start >= segment_end:
                break
            if region.end <= segment_start:
                continue

            protected_start = max(region.start, segment_start)
            protected_end = min(region.end, segment_end)

            if protected_start > cursor:
                output.append(
                    self._strip_stopwords_from_fragment(
                        segment[cursor - segment_start:protected_start - segment_start],
                        cursor,
                        first_alpha,
                        last_alpha,
                    )
                )
            output.append(segment[protected_start - segment_start:protected_end - segment_start])
            cursor = protected_end

        if cursor < segment_end:
            output.append(
                self._strip_stopwords_from_fragment(
                    segment[cursor - segment_start:],
                    cursor,
                    first_alpha,
                    last_alpha,
                )
            )

        return ''.join(output)

    def _strip_stopwords_from_fragment(
        self,
        fragment: str,
        fragment_start: int,
        first_alpha: Optional[int],
        last_alpha: Optional[int],
    ) -> str:
        """从非保护片段中移除停用词"""
        optimized_words = []

        for match in re.finditer(r'\b\w+\b|\W+', fragment):
            word = match.group()

            # 保留非单词字符（标点、空格等）
            if not word.isalpha():
                optimized_words.append(word)
                continue

            word_lower = word.lower()
            absolute_start = fragment_start + match.start()

            should_preserve = (
                word_lower in PROTECTED_WORDS  # 保护词
                or word_lower not in self.stopwords  # 非停用词
                or absolute_start == first_alpha  # 句首词
                or absolute_start == last_alpha  # 句尾词
            )

            if should_preserve:
                optimized_words.append(word)

        result = ''.join(optimized_words)

        # 清理多余空格（只在非保护片段内）
        result = re.sub(r' +', ' ', result)
        result = re.sub(r' ([.,!?;:])', r'\1', result)
        return result
