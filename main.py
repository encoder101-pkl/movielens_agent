# main.py
from data_processor import MovieLensDataProcessor
from agent_core import MovieRecommendationAgent
import json

def print_recommendations(result):
    """美化打印推荐结果"""
    if not result or not result['recommendations']:
        print("\n推荐生成失败")
        return
    
    print("\n" + "="*60)
    print("【用户画像】")
    print("="*60)
    print(result['user_profile']['user_portrait'])
    print(f"\n偏好类型: {', '.join(result['user_profile']['preferred_genres'])}")
    
    print("\n" + "="*60)
    print("【推荐列表】")
    print("="*60)
    
    for rec in result['recommendations']:
        print(f"\n{rec['rank']}. 《{rec['title']}》")
        print(f"   类型: {rec['genres']}")
        print(f"   评分: {rec['avg_rating']:.2f}★")
        print(f"   推荐理由: {rec['recommendation_reason']}")
        print("-" * 60)

def main():
    print("="*60)
    print("MovieLens 智能推荐系统")
    print("基于Qwen大模型的Agent系统")
    print("="*60)
    
    # 步骤1: 加载数据
    print("\n正在初始化数据处理器...")
    processor = MovieLensDataProcessor(data_path='./data/')
    processor.load_data()
    processor.compute_movie_stats()
    
    # 步骤2: 创建Agent
    print("\n正在初始化推荐Agent...")
    agent = MovieRecommendationAgent(processor)
    
    # 步骤3: 开始推荐循环
    while True:
        print("\n" + "="*60)
        user_input = input("请输入用户ID (输入q退出): ").strip()
        
        if user_input.lower() == 'q':
            print("感谢使用,再见!")
            break
        
        try:
            user_id = int(user_input)
            
            # 执行推荐
            result = agent.recommend(user_id)
            
            # 打印结果
            print_recommendations(result)
            
            # 可选:保存结果
            save = input("\n是否保存推荐结果到文件? (y/n): ").strip()
            if save.lower() == 'y':
                filename = f"recommendation_user_{user_id}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)
                print(f"✓ 结果已保存到 {filename}")
                
        except ValueError:
            print("❌ 请输入有效的用户ID数字")
        except Exception as e:
            import traceback
            print(f"❌ 发生错误: {e}")
            print("\n完整错误信息:")
            traceback.print_exc()

if __name__ == "__main__":
    main()