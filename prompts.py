# prompts.py
# Prompt模板库

SYSTEM_PROMPT = """你是一个专业的电影推荐专家Agent,精通MovieLens数据集中的电影。

【核心能力】
1. 深入理解用户的年龄、性别、职业对观影偏好的影响
2. 能够从历史行为模式中推断用户潜在兴趣
3. 提供多样化且精准的推荐
4. 为每个推荐提供清晰的理由

【工作原则】
- 始终以用户体验为中心
- 推荐要兼顾精准度和探索性
- 解释要具体、个性化、有说服力
- 输出格式必须严格遵循要求
"""

# Prompt 1: 用户画像构建
USER_PROFILE_PROMPT = """【任务】分析用户特征并构建用户画像

【用户信息】
- 用户ID: {user_id}
- 性别: {gender}
- 年龄段: {age_group}
- 职业: {occupation}

【历史评分记录】(最近高分电影)
{rating_history}

【分析要求】
请从以下三个维度分析:

1. 人口统计学特征推断:
   - 这个年龄段和职业的人通常喜欢什么类型的电影?
   - 性别在电影偏好上可能有什么影响?

2. 历史行为分析:
   - 用户给高分的电影有什么共同特点?
   - 偏好哪些电影类型、风格?
   - 评分风格是严格还是宽松?

3. 潜在兴趣预测:
   - 基于已有信息,用户可能还喜欢什么?

【输出格式】
请严格按照以下JSON格式输出(注意:数字不要加引号):
```json
{{
  "user_portrait": "一段150-200字的用户画像描述",
  "preferred_genres": ["类型1", "类型2", "类型3", "类型4", "类型5"],
  "rating_threshold": 3.5,
  "exploration_willingness": "high"
}}
```

重要提示:
- rating_threshold 必须是数字(如 3.5 或 4.0),不要加引号
- preferred_genres 是数组,包含5个电影类型
- exploration_willingness 只能是 "high"、"medium" 或 "low" 之一
- 只输出JSON代码块,不要有任何额外文字说明
"""

# Prompt 2: 候选电影评估
MOVIE_EVALUATION_PROMPT = """【任务】评估候选电影并排序

【用户画像】
{user_profile}

【候选电影列表】
{candidate_movies}

【评估维度】
请对每部电影从以下维度打分(0-1):
1. 类型匹配度: 电影类型与用户偏好的重合度
2. 质量分数: 综合评分和评价人数
3. 新颖性: 既不能太大众,也不能太冷门
4. 吸引力: 对这个特定用户的整体吸引力

【输出格式】
请严格按照以下JSON格式输出排序后的电影:
```json
{{
  "ranked_movies": [
    {{
      "movie_id": 电影ID,
      "title": "电影标题",
      "genres": "电影类型",
      "avg_rating": 平均评分,
      "scores": {{
        "genre_match": 0.0-1.0,
        "quality": 0.0-1.0,
        "novelty": 0.0-1.0,
        "appeal": 0.0-1.0
      }},
      "total_score": 总分(0-1),
      "brief_analysis": "20字以内的简短分析"
    }}
  ]
}}
```

按total_score从高到低排序,只输出JSON,不要有其他内容。
"""

# Prompt 3: 生成最终推荐
FINAL_RECOMMENDATION_PROMPT = """【任务】生成最终推荐列表和个性化理由

【用户画像】
{user_profile}

【Top候选电影】
{top_candidates}

【要求】
为每部电影撰写50-80字的个性化推荐理由,要求:
1. 明确说明为什么这部电影适合"这个"用户
2. 引用电影的具体特点
3. 语言要有感染力,能引起共鸣
4. 避免套话,每条理由都要独特

【推荐理由参考风格】
- "作为{{职业}}的您,这部{{类型}}电影对{{主题}}的探讨会特别有共鸣..."
- "这部经典之作获得{{评分}}高分,{{特色}}的风格正是您喜欢的..."
- "虽然{{类型}}可能不是常规选择,但它的{{独特点}}值得一试..."

【输出格式】
```json
{{
  "recommendations": [
    {{
      "rank": 排名(1-10),
      "movie_id": 电影ID,
      "title": "电影标题",
      "genres": "类型",
      "avg_rating": 评分,
      "recommendation_reason": "个性化推荐理由(50-80字)"
    }}
  ]
}}
```

只输出JSON,不要有其他内容。
"""
