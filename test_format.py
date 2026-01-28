#!/usr/bin/env python3
"""测试prompts格式化"""

from prompts import USER_PROFILE_PROMPT

# 测试格式化
try:
    prompt = USER_PROFILE_PROMPT.format(
        user_id=1,
        gender="男性",
        age_group="25-34岁",
        occupation="程序员/工程师",
        rating_history="测试历史记录"
    )
    print("✓ Prompts格式化成功!")
    print(f"\n提示词长度: {len(prompt)} 字符")
    print(f"\n前500字符:\n{prompt[:500]}")

    # 检查是否还有未替换的占位符
    if '{' in prompt and '}' in prompt:
        # 检查是否是JSON示例的花括号
        if '{{' not in prompt:
            print("\n⚠️ 警告: prompt中可能存在未转义的花括号")
        else:
            print("\n✓ JSON花括号已正确转义")

except Exception as e:
    import traceback
    print(f"✗ 格式化失败: {e}")
    traceback.print_exc()
