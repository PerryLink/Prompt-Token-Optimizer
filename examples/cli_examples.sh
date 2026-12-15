#!/bin/bash
# CLI 使用示例

# 1. 从 stdin 读取
echo "Please help me to understand this concept carefully" | prompt-token-optimizer optimize

# 2. 从文件读取
prompt-token-optimizer optimize -i input.txt -o output.txt

# 3. 指定优化模式
prompt-token-optimizer optimize -i prompt.txt -m aggressive

# 4. 指定模型和提供商
prompt-token-optimizer optimize -i prompt.txt --model gpt-4 --provider openai

# 5. 不显示对比
prompt-token-optimizer optimize -i prompt.txt --no-diff

# 6. 不显示动画
prompt-token-optimizer optimize -i prompt.txt --no-animate

# 7. 组合使用
prompt-token-optimizer optimize -i prompt.txt -o output.txt -m conservative --model gpt-3.5-turbo
