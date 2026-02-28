"""基础使用示例"""
from prompt_token_optimizer import PromptOptimizer, OptimizerMode

# 创建优化器
optimizer = PromptOptimizer(mode=OptimizerMode.BALANCED)

# 示例文本
text = """
Please help me to understand this concept carefully and thoroughly.
I think it would be very helpful if you could explain it in detail.
"""

# 执行优化
result = optimizer.optimize(text, provider="openai", model="gpt-4")

# 输出结果
print(f"原始 tokens: {result.original_tokens}")
print(f"优化后 tokens: {result.optimized_tokens}")
print(f"节省: {result.reduction_percentage:.1f}%")
print(f"成本节省: ${result.cost_saved:.6f}")
print(f"\n优化后文本:\n{result.optimized_text}")
