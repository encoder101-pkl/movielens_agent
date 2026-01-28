#!/usr/bin/env python3
"""测试所有prompts格式化"""

from prompts import USER_PROFILE_PROMPT, MOVIE_EVALUATION_PROMPT, FINAL_RECOMMENDATION_PROMPT
import json

print("=" * 60)
print("测试所有 Prompts 格式化")
print("=" * 60)

# 测试 1: USER_PROFILE_PROMPT
print("\n[1] 测试 USER_PROFILE_PROMPT...")
try:
    prompt1 = USER_PROFILE_PROMPT.format(
        user_id=1,
        gender="男性",
        age_group="25-34岁",
        occupation="程序员",
        rating_history="测试历史"
    )
    print("✓ USER_PROFILE_PROMPT 格式化成功")
except Exception as e:
    print(f"✗ USER_PROFILE_PROMPT 失败: {e}")

# 测试 2: MOVIE_EVALUATION_PROMPT
print("\n[2] 测试 MOVIE_EVALUATION_PROMPT...")
try:
    test_profile = json.dumps({"test": "value"}, ensure_ascii=False)
    test_movies = "测试电影列表"
    prompt2 = MOVIE_EVALUATION_PROMPT.format(
        user_profile=test_profile,
        candidate_movies=test_movies
    )
    print("✓ MOVIE_EVALUATION_PROMPT 格式化成功")
except Exception as e:
    print(f"✗ MOVIE_EVALUATION_PROMPT 失败: {e}")

# 测试 3: FINAL_RECOMMENDATION_PROMPT
print("\n[3] 测试 FINAL_RECOMMENDATION_PROMPT...")
try:
    test_profile = json.dumps({"test": "value"}, ensure_ascii=False)
    test_candidates = json.dumps([{"test": "value"}], ensure_ascii=False)
    prompt3 = FINAL_RECOMMENDATION_PROMPT.format(
        user_profile=test_profile,
        top_candidates=test_candidates
    )
    print("✓ FINAL_RECOMMENDATION_PROMPT 格式化成功")
except Exception as e:
    print(f"✗ FINAL_RECOMMENDATION_PROMPT 失败: {e}")

print("\n" + "=" * 60)
print("所有测试完成!")
print("=" * 60)
