# config.py
# 配置文件

# 阿里云API配置 (OpenAI兼容模式)
DASHSCOPE_API_KEY = "sk-5549b12675dd422e9208c5029346d6e3"  # 替换成你的真实API Key
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"  # OpenAI兼容接口地址

# 模型配置
MODEL_NAME = "qwen-plus"  # 或 "qwen-turbo" (更便宜) / "qwen-max" (更强大)

# 推荐配置
TOP_N = 10  # 最终推荐电影数量
CANDIDATE_SIZE = 50  # 候选集大小
MIN_RATING = 3.5  # 最低评分阈值