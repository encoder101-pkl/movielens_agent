#!/usr/bin/env python3
"""测试Agent用户画像生成"""

from data_processor import MovieLensDataProcessor
from agent_core import MovieRecommendationAgent

print("=" * 60)
print("Agent用户画像生成测试")
print("=" * 60)

# 初始化数据处理器
print("\n正在初始化数据处理器...")
processor = MovieLensDataProcessor(data_path='./data/')
processor.load_data()
processor.compute_movie_stats()

# 创建Agent
print("\n正在初始化推荐Agent...")
agent = MovieRecommendationAgent(processor)

# 测试用户1
test_user_id = 1
print(f"\n{'='*60}")
print(f"开始为用户 {test_user_id} 生成画像")
print(f"{'='*60}")

try:
    profile = agent.build_user_profile(test_user_id)

    if profile:
        print(f"\n✓ 测试成功!")
        print(f"完整用户画像:")
        import json
        print(json.dumps(profile, ensure_ascii=False, indent=2))
    else:
        print(f"\n✗ 用户画像生成失败")

except Exception as e:
    import traceback
    print(f"\n✗ 发生错误!")
    print(f"错误: {e}")
    print("\n完整错误信息:")
    traceback.print_exc()

print("\n" + "=" * 60)
