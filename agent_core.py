# agent_core.py
from openai import OpenAI
import json
import config
from prompts import *
from data_processor import OCCUPATION_MAP, AGE_MAP

# 配置OpenAI兼容客户端
client = OpenAI(
    api_key=config.DASHSCOPE_API_KEY,
    base_url=config.BASE_URL,
)

class MovieRecommendationAgent:
    """电影推荐Agent"""
    
    def __init__(self, data_processor):
        self.data_processor = data_processor
        self.conversation_history = []
        
    def call_qwen(self, prompt, system_prompt=SYSTEM_PROMPT):
        """调用Qwen模型 (使用OpenAI兼容接口)"""
        try:
            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': prompt}
            ]

            response = client.chat.completions.create(
                model=config.MODEL_NAME,
                messages=messages
            )

            return response.choices[0].message.content

        except Exception as e:
            print(f"调用Qwen出错: {e}")
            return None
    
    def extract_json(self, text):
        """从模型输出中提取JSON"""
        if not text:
            print("错误: 模型返回为空")
            return None

        # 清理文本，移除可能的前后空格和换行
        text = text.strip()

        # 尝试多种解析方式
        json_str = None

        # 方式1: 查找JSON代码块
        if '```json' in text:
            start = text.find('```json') + 7
            end = text.find('```', start)
            if end > start:
                json_str = text[start:end].strip()
        # 方式2: 查找普通代码块
        elif '```' in text:
            start = text.find('```') + 3
            end = text.find('```', start)
            if end > start:
                json_str = text[start:end].strip()
        # 方式3: 找到第一个{和最后一个}
        else:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end > start:
                json_str = text[start:end]

        if not json_str:
            print(f"错误: 未能从输出中提取JSON")
            print(f"原始输出: {text[:500]}")
            return None

        # 尝试解析JSON
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            print(f"JSON字符串: {json_str[:500]}")

            # 尝试修复常见的JSON格式问题
            try:
                # 移除可能被错误添加的引号(针对数字字段)
                import re
                fixed_json = re.sub(r'"(\d+\.?\d*)"', r'\1', json_str)
                return json.loads(fixed_json)
            except:
                pass

            return None
    
    def build_user_profile(self, user_id):
        """步骤1: 构建用户画像"""
        print(f"\n=== 步骤1: 分析用户{user_id}并构建画像 ===")

        # 获取用户基本信息
        user_info = self.data_processor.get_user_info(user_id)
        if not user_info:
            print(f"用户{user_id}不存在!")
            return None

        # 获取用户历史评分
        rating_history = self.data_processor.get_user_rating_history(user_id, limit=10)

        # 格式化历史记录
        history_text = ""
        for i, record in enumerate(rating_history, 1):
            history_text += f"{i}. 《{record['Title']}》- 类型:{record['Genres']} - 评分:{record['Rating']}星\n"

        if not history_text:
            history_text = "该用户暂无历史评分记录"

        # 构造prompt
        prompt = USER_PROFILE_PROMPT.format(
            user_id=user_id,
            gender="男性" if user_info['Gender'] == 'M' else "女性",
            age_group=AGE_MAP.get(user_info['Age'], "未知"),
            occupation=OCCUPATION_MAP.get(user_info['Occupation'], "未知"),
            rating_history=history_text
        )

        print("正在调用Qwen分析用户...")
        response = self.call_qwen(prompt)

        if response:
            # 添加调试信息
            print(f"\n[调试] 模型原始响应:")
            print(response[:500] if len(response) > 500 else response)

            profile = self.extract_json(response)
            if profile and isinstance(profile, dict):
                # 验证必需字段
                required_fields = ['user_portrait', 'preferred_genres', 'rating_threshold', 'exploration_willingness']
                missing_fields = [f for f in required_fields if f not in profile]

                if missing_fields:
                    print(f"\n✗ 解析的JSON缺少必需字段: {missing_fields}")
                    print(f"实际字段: {list(profile.keys())}")
                    return None

                print(f"\n✓ 用户画像生成成功!")
                print(f"画像: {profile.get('user_portrait', '')[:100]}...")
                print(f"偏好类型: {profile.get('preferred_genres', [])}")
                return profile
            else:
                print("\n✗ JSON解析失败或返回的不是字典")

        print("✗ 用户画像生成失败")
        return None
    
    def retrieve_candidates(self, user_profile):
        """步骤2: 检索候选电影"""
        print(f"\n=== 步骤2: 检索候选电影 ===")
        
        # 根据用户偏好类型检索
        preferred_genres = user_profile['preferred_genres']
        min_rating = user_profile.get('rating_threshold', config.MIN_RATING)
        
        print(f"检索条件: 类型={preferred_genres}, 最低评分={min_rating}")
        
        candidates = self.data_processor.search_movies_by_genres(
            preferred_genres,
            min_rating=min_rating,
            limit=config.CANDIDATE_SIZE
        )
        
        print(f"✓ 检索到{len(candidates)}部候选电影")
        return candidates
    
    def evaluate_and_rank(self, user_profile, candidates):
        """步骤3: 评估并排序候选电影"""
        print(f"\n=== 步骤3: 评估候选电影 ===")
        
        # 格式化候选电影列表
        candidates_text = ""
        for i, movie in enumerate(candidates[:30], 1):  # 只取前30部给模型评估
            candidates_text += f"{i}. ID:{movie['MovieID']} 《{movie['Title']}》\n"
            candidates_text += f"   类型:{movie['Genres']} | 评分:{movie['AvgRating']:.2f} | 评价数:{int(movie['RatingCount'])}\n"
        
        # 构造prompt
        prompt = MOVIE_EVALUATION_PROMPT.format(
            user_profile=json.dumps(user_profile, ensure_ascii=False, indent=2),
            candidate_movies=candidates_text
        )
        
        print("正在调用Qwen评估电影...")
        response = self.call_qwen(prompt)
        
        if response:
            result = self.extract_json(response)
            if result and 'ranked_movies' in result:
                ranked = result['ranked_movies']
                print(f"✓ 评估完成,排序了{len(ranked)}部电影")
                return ranked[:config.TOP_N]  # 返回Top N
        
        print("✗ 评估失败,使用默认排序")
        # 降级方案:按评分排序
        return candidates[:config.TOP_N]
    
    def generate_recommendations(self, user_profile, top_candidates):
        """步骤4: 生成最终推荐"""
        print(f"\n=== 步骤4: 生成最终推荐 ===")
        
        # 格式化Top候选
        candidates_text = json.dumps(top_candidates, ensure_ascii=False, indent=2)
        
        # 构造prompt
        prompt = FINAL_RECOMMENDATION_PROMPT.format(
            user_profile=json.dumps(user_profile, ensure_ascii=False, indent=2),
            top_candidates=candidates_text
        )
        
        print("正在生成推荐理由...")
        response = self.call_qwen(prompt)
        
        if response:
            result = self.extract_json(response)
            if result and 'recommendations' in result:
                print(f"✓ 推荐生成成功!")
                return result['recommendations']
        
        print("✗ 推荐生成失败")
        return None
    
    def recommend(self, user_id):
        """完整推荐流程"""
        print(f"\n{'='*60}")
        print(f"开始为用户 {user_id} 生成推荐")
        print(f"{'='*60}")
        
        # 步骤1: 构建用户画像
        user_profile = self.build_user_profile(user_id)
        if not user_profile:
            return None
        
        # 步骤2: 检索候选
        candidates = self.retrieve_candidates(user_profile)
        if not candidates:
            print("未找到合适的候选电影")
            return None
        
        # 步骤3: 评估排序
        top_candidates = self.evaluate_and_rank(user_profile, candidates)
        
        # 步骤4: 生成推荐
        recommendations = self.generate_recommendations(user_profile, top_candidates)
        
        return {
            'user_profile': user_profile,
            'recommendations': recommendations
        }