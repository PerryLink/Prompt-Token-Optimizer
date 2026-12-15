"""工具函数：停用词列表、成本计算、保护区域提取"""
import re
import warnings
from typing import Set, List, Tuple, Dict
from enum import Enum


class OptimizerMode(Enum):
    """优化模式"""
    CONSERVATIVE = "conservative"
    BALANCED = "balanced"
    AGGRESSIVE = "aggressive"


# 永不移除的保护词
PROTECTED_WORDS = {
    # 否定词
    "not", "no", "never", "neither", "nor", "none", "nothing", "nobody", "nowhere",
    # 强调词
    "very", "too", "so", "such", "most", "much", "many", "more", "less",
    # 条件词
    "if", "when", "while", "unless", "until", "before", "after", "though", "although",
    # 疑问词
    "what", "where", "when", "why", "how", "who", "which", "whose", "whom",
    # 重要连接词
    "but", "however", "therefore", "thus", "hence", "because", "since",
}

# 保守模式停用词（~50个最常见的）
CONSERVATIVE_STOPWORDS = {
    "the", "a", "an", "and", "or", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "as", "is", "was", "are", "were", "be",
    "been", "being", "have", "has", "had", "do", "does", "did", "will",
    "would", "could", "should", "may", "might", "can", "this", "that",
    "these", "those", "i", "you", "he", "she", "it", "we", "they",
    "me", "him", "her", "us", "them", "my", "your",
}

# 平衡模式停用词（~150个）
BALANCED_STOPWORDS = CONSERVATIVE_STOPWORDS | {
    "about", "above", "across", "after", "against", "all", "along", "also",
    "am", "among", "any", "around", "both", "during", "each", "either",
    "enough", "even", "every", "few", "get", "got", "into", "just",
    "like", "made", "make", "more", "most", "must", "need", "now",
    "off", "once", "one", "only", "other", "our", "out", "over",
    "own", "said", "same", "see", "seem", "seems", "several", "shall",
    "some", "still", "such", "take", "than", "their", "then", "there",
    "thing", "things", "think", "through", "too", "two", "under", "up",
    "upon", "use", "used", "using", "want", "way", "well", "went",
    "what", "where", "whether", "which", "who", "whom", "whose", "why",
    "within", "without", "work", "year", "yes", "yet",
    "please", "basically", "actually", "really", "simply", "just",
    "quite", "rather", "somewhat", "perhaps", "maybe", "probably",
}

# 激进模式停用词（~300个）
AGGRESSIVE_STOPWORDS = BALANCED_STOPWORDS | {
    "able", "according", "accordingly", "across", "actually", "afterwards",
    "again", "ago", "ahead", "almost", "alone", "already", "always",
    "another", "anybody", "anyhow", "anyone", "anything", "anyway", "anywhere",
    "apart", "appear", "appreciate", "appropriate", "aside", "ask", "asking",
    "associated", "available", "away", "awfully", "back", "became", "become",
    "becomes", "becoming", "beforehand", "behind", "believe", "below", "beside",
    "besides", "best", "better", "between", "beyond", "both", "brief", "but",
    "came", "cannot", "cant", "cause", "causes", "certain", "certainly",
    "changes", "clearly", "come", "comes", "concerning", "consequently",
    "consider", "considering", "contain", "containing", "contains",
    "corresponding", "course", "currently", "definitely", "described",
    "despite", "different", "done", "down", "downwards", "due", "e.g.",
    "each", "edu", "eight", "either", "else", "elsewhere", "entirely",
    "especially", "et", "etc", "ever", "every", "everybody", "everyone",
    "everything", "everywhere", "ex", "exactly", "example", "except",
    "far", "fifth", "first", "five", "followed", "following", "follows",
    "former", "formerly", "forth", "four", "furthermore", "given", "gives",
    "goes", "going", "gone", "gotten", "greetings", "happens", "hardly",
    "hello", "help", "hence", "here", "hereafter", "hereby", "herein",
    "hereupon", "hi", "hopefully", "i.e.", "ignored", "immediate",
    "inasmuch", "inc", "indeed", "indicate", "indicated", "indicates",
    "inner", "insofar", "instead", "keeps", "kept", "know", "known",
    "knows", "last", "lately", "later", "latter", "latterly", "least",
    "let", "lets", "likely", "little", "look", "looking", "looks",
    "mainly", "mean", "meanwhile", "merely", "might", "moreover",
    "mostly", "name", "namely", "near", "nearly", "necessary", "needs",
    "neither", "nevertheless", "new", "next", "nine", "nobody", "non",
    "none", "noone", "normally", "novel", "obviously", "often", "oh",
    "ok", "okay", "old", "onto", "otherwise", "outside", "overall",
    "particular", "particularly", "per", "placed", "possible", "presumably",
    "provides", "que", "quite", "qv", "reasonably", "regarding",
    "regardless", "regards", "relatively", "respectively", "right",
    "saw", "saying", "says", "second", "secondly", "seeing", "self",
    "selves", "sensible", "sent", "serious", "seriously", "seven",
    "since", "six", "somebody", "somehow", "someone", "something",
    "sometime", "sometimes", "somewhat", "somewhere", "soon", "sorry",
    "specified", "specify", "specifying", "sub", "sure", "tell",
    "tends", "th", "thank", "thanks", "thanx", "thats", "thence",
    "thereafter", "thereby", "therefore", "therein", "theres", "thereupon",
    "thorough", "thoroughly", "three", "throughout", "thru", "thus",
    "together", "took", "toward", "towards", "tried", "tries", "truly",
    "try", "trying", "twice", "undo", "unfortunately", "unless",
    "unlikely", "unto", "uses", "usually", "value", "various", "via",
    "viz", "vs", "welcome", "whatever", "whenever", "whereafter",
    "whereas", "whereby", "wherein", "whereupon", "wherever", "whither",
    "whoever", "whole", "willing", "wish", "wonder", "zero",
}

# 模型定价（每百万 token，单位：美元）
MODEL_PRICING = {
    "gpt-4": {"input": 30.0, "output": 60.0},
    "gpt-4-turbo": {"input": 10.0, "output": 30.0},
    "gpt-4o": {"input": 5.0, "output": 15.0},
    "gpt-4o-mini": {"input": 0.15, "output": 0.6},
    "gpt-3.5-turbo": {"input": 0.5, "output": 1.5},
    "claude-3-opus": {"input": 15.0, "output": 75.0},
    "claude-3-sonnet": {"input": 3.0, "output": 15.0},
    "claude-3-haiku": {"input": 0.25, "output": 1.25},
    "claude-3-5-sonnet": {"input": 3.0, "output": 15.0},
    "claude-3-5-haiku": {"input": 0.8, "output": 4.0},
    "claude-opus-4": {"input": 15.0, "output": 75.0},
    "claude-sonnet-4": {"input": 3.0, "output": 15.0},
}


def get_stopwords(mode: OptimizerMode) -> Set[str]:
    """根据模式获取停用词列表"""
    if mode == OptimizerMode.CONSERVATIVE:
        return CONSERVATIVE_STOPWORDS - PROTECTED_WORDS
    elif mode == OptimizerMode.BALANCED:
        return BALANCED_STOPWORDS - PROTECTED_WORDS
    elif mode == OptimizerMode.AGGRESSIVE:
        return AGGRESSIVE_STOPWORDS - PROTECTED_WORDS
    return BALANCED_STOPWORDS - PROTECTED_WORDS


def calculate_cost(tokens: int, provider: str, model: str, token_type: str = "input") -> float:
    """计算 token 成本（美元）"""
    model_key = model.lower()

    # 精确匹配优先；否则只在“模型名以定价键开头”的键中取最长匹配，
    # 以正确处理带日期/子版本后缀的模型名（如 gpt-4-turbo-preview）。
    if model_key not in MODEL_PRICING:
        prefix_matches = [
            key for key in MODEL_PRICING if model_key.startswith(key)
        ]
        if prefix_matches:
            model_key = max(prefix_matches, key=len)
        else:
            warnings.warn(
                f"未知模型 '{model}' 的定价，暂按 gpt-4 价格估算",
                UserWarning,
                stacklevel=2,
            )
            model_key = "gpt-4"

    pricing = MODEL_PRICING[model_key]
    price_per_million = pricing.get(token_type, pricing["input"])
    return (tokens / 1_000_000) * price_per_million


def extract_code_blocks(text: str) -> List[Tuple[int, int, str]]:
    """提取代码块位置（包括 ``` 和 ` 包裹的内容）"""
    regions = []

    # 提取 ``` 代码块
    pattern = r'```[\s\S]*?```'
    for match in re.finditer(pattern, text):
        regions.append((match.start(), match.end(), match.group()))

    # 提取单个 ` 包裹的代码
    pattern = r'`[^`\n]+`'
    for match in re.finditer(pattern, text):
        # 检查是否已在 ``` 块中
        in_block = any(start <= match.start() < end for start, end, _ in regions)
        if not in_block:
            regions.append((match.start(), match.end(), match.group()))

    return regions


def extract_urls(text: str) -> List[Tuple[int, int, str]]:
    """提取 URL 位置"""
    pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    return [(m.start(), m.end(), m.group()) for m in re.finditer(pattern, text)]


def extract_quoted_text(text: str) -> List[Tuple[int, int, str]]:
    """提取引号内容位置"""
    regions = []

    # 双引号
    pattern = r'"[^"]*"'
    for match in re.finditer(pattern, text):
        regions.append((match.start(), match.end(), match.group()))

    # 单引号
    pattern = r"'[^']*'"
    for match in re.finditer(pattern, text):
        regions.append((match.start(), match.end(), match.group()))

    return regions


def extract_emails(text: str) -> List[Tuple[int, int, str]]:
    """提取邮箱地址位置"""
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return [(m.start(), m.end(), m.group()) for m in re.finditer(pattern, text)]


def is_in_protected_region(pos: int, regions: List[Tuple[int, int, str]]) -> bool:
    """检查位置是否在保护区域内"""
    return any(start <= pos < end for start, end, _ in regions)
