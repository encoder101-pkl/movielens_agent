#!/usr/bin/env python3
"""测试API连接和基本调用"""

import os
from openai import OpenAI
import config

print("=" * 60)
print("API连接测试")
print("=" * 60)

print(f"\nAPI Key: {config.DASHSCOPE_API_KEY[:20]}...")
print(f"Base URL: {config.BASE_URL}")
print(f"Model: {config.MODEL_NAME}")

try:
    client = OpenAI(
        api_key=config.DASHSCOPE_API_KEY,
        base_url=config.BASE_URL,
    )

    print("\n正在测试API调用...")

    response = client.chat.completions.create(
        model=config.MODEL_NAME,
        messages=[
            {'role': 'system', 'content': '你是一个JSON输出助手'},
            {'role': 'user', 'content': '请输出以下JSON格式: {"name": "test", "value": 123}，只输出JSON，不要有其他内容。'}
        ]
    )

    print("\n✓ API调用成功!")
    print(f"\n原始响应:")
    print(response.choices[0].message.content)

    import json
    # 尝试解析JSON
    result = json.loads(response.choices[0].message.content.strip())
    print(f"\n✓ JSON解析成功!")
    print(f"结果: {result}")

except Exception as e:
    import traceback
    print(f"\n✗ API调用失败!")
    print(f"错误: {e}")
    print("\n完整错误信息:")
    traceback.print_exc()

print("\n" + "=" * 60)
