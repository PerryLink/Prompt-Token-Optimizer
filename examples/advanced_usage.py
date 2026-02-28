"""高级使用示例"""
from prompt_token_optimizer import PromptOptimizer, OptimizerMode, TokenCounter

# 示例1: 比较不同优化模式
text = "Please help me understand this concept very carefully and thoroughly."

for mode in [OptimizerMode.CONSERVATIVE, OptimizerMode.BALANCED, OptimizerMode.AGGRESSIVE]:
    optimizer = PromptOptimizer(mode=mode)
    result = optimizer.optimize(text, provider="openai", model="gpt-4")
    print(f"{mode.value}: {result.reduction_percentage:.1f}% 节省")

# 示例2: 保护代码块
code_text = """
Please explain this code:
```python
def hello():
    print("Hello World")
```
"""

optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED, preserve_code=True)
result = optimizer.optimize(code_text)
print(f"\n代码保护示例:\n{result.optimized_text}")

# 示例3: 直接使用 TokenCounter
tokens_openai = TokenCounter.count_openai("Hello World", model="gpt-4")
tokens_anthropic = TokenCounter.count_anthropic("Hello World")
print(f"\nOpenAI tokens: {tokens_openai}")
print(f"Anthropic tokens: {tokens_anthropic}")

# 示例4: 成本计算
from prompt_token_optimizer.utils import calculate_cost

cost_gpt4 = calculate_cost(1000, "openai", "gpt-4", "input")
cost_gpt35 = calculate_cost(1000, "openai", "gpt-3.5-turbo", "input")
print(f"\n1000 tokens 成本:")
print(f"GPT-4: ${cost_gpt4:.6f}")
print(f"GPT-3.5: ${cost_gpt35:.6f}")
