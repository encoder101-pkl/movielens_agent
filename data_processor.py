# data_processor.py
import pandas as pd
import numpy as np
from collections import defaultdict

class MovieLensDataProcessor:
    """MovieLens数据处理器"""
    
    def __init__(self, data_path='./data/'):
        self.data_path = data_path
        self.movies = None
        self.users = None
        self.ratings = None
        self.movie_stats = None
        
    def load_data(self):
        """加载所有数据"""
        print("正在加载数据...")
        
        # 加载电影数据
        self.movies = pd.read_csv(
            f'{self.data_path}movies.dat',
            sep='::',
            engine='python',
            encoding='latin-1',
            names=['MovieID', 'Title', 'Genres'],
            dtype={'MovieID': int, 'Title': str, 'Genres': str}
        )
        
        # 加载用户数据
        self.users = pd.read_csv(
            f'{self.data_path}users.dat',
            sep='::',
            engine='python',
            names=['UserID', 'Gender', 'Age', 'Occupation', 'Zip-code'],
            dtype={'UserID': int, 'Gender': str, 'Age': int, 'Occupation': int}
        )
        
        # 加载评分数据
        self.ratings = pd.read_csv(
            f'{self.data_path}ratings.dat',
            sep='::',
            engine='python',
            names=['UserID', 'MovieID', 'Rating', 'Timestamp'],
            dtype={'UserID': int, 'MovieID': int, 'Rating': int}
        )
        
        print(f"加载完成: {len(self.movies)}部电影, {len(self.users)}个用户, {len(self.ratings)}条评分")
        
    def compute_movie_stats(self):
        """计算电影统计信息"""
        print("计算电影统计信息...")
        
        stats = self.ratings.groupby('MovieID').agg({
            'Rating': ['mean', 'count']
        }).reset_index()
        
        stats.columns = ['MovieID', 'AvgRating', 'RatingCount']
        
        # 合并电影基本信息
        self.movie_stats = pd.merge(self.movies, stats, on='MovieID', how='left')
        self.movie_stats['AvgRating'] = self.movie_stats['AvgRating'].fillna(0)
        self.movie_stats['RatingCount'] = self.movie_stats['RatingCount'].fillna(0)
        
        print("统计完成!")
        
    def get_user_info(self, user_id):
        """获取用户信息"""
        user = self.users[self.users['UserID'] == user_id]
        if user.empty:
            return None
        return user.iloc[0].to_dict()
    
    def get_user_rating_history(self, user_id, limit=20):
        """获取用户历史评分"""
        user_ratings = self.ratings[self.ratings['UserID'] == user_id]
        user_ratings = user_ratings.sort_values('Rating', ascending=False).head(limit)
        
        # 合并电影信息
        history = pd.merge(user_ratings, self.movies, on='MovieID')
        return history[['MovieID', 'Title', 'Genres', 'Rating']].to_dict('records')
    
    def search_movies_by_genres(self, genres_list, min_rating=3.5, limit=50):
        """根据类型搜索电影"""
        # 筛选包含指定类型的电影
        mask = self.movie_stats['Genres'].apply(
            lambda x: any(g in x for g in genres_list)
        )
        
        filtered = self.movie_stats[mask & (self.movie_stats['AvgRating'] >= min_rating)]
        
        # 按评分和评价数排序
        filtered = filtered.sort_values(['AvgRating', 'RatingCount'], ascending=False)
        
        return filtered.head(limit).to_dict('records')
    
    def get_movie_details(self, movie_id):
        """获取电影详细信息"""
        movie = self.movie_stats[self.movie_stats['MovieID'] == movie_id]
        if movie.empty:
            return None
        return movie.iloc[0].to_dict()

# 职业映射(用于生成用户画像)
OCCUPATION_MAP = {
    0: "其他/未指定",
    1: "学术/教育工作者",
    2: "艺术家",
    3: "文职/行政人员",
    4: "大学生/研究生",
    5: "客户服务",
    6: "医生/医疗工作者",
    7: "高管/管理层",
    8: "农民",
    9: "在家待业",
    10: "高中生",
    11: "律师",
    12: "程序员/工程师",
    13: "退休人员",
    14: "销售/市场",
    15: "科学家",
    16: "自由职业者",
    17: "技术工人/工匠",
    18: "作家",
    19: "其他",
    20: "其他"
}

AGE_MAP = {
    1: "18岁以下",
    18: "18-24岁",
    25: "25-34岁",
    35: "35-44岁",
    45: "45-49岁",
    50: "50-55岁",
    56: "56岁以上"
}