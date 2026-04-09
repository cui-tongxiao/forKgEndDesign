# config.py
import os
from dotenv import load_dotenv
from pathlib import Path

# 加载环境变量
load_dotenv()

class Config:
    # API配置
    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', '')
    DEEPSEEK_BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
    
    # 路径配置 - 调整为实际路径
    INPUT_DIR = Path(r'D:\code\EndDesign\pythonProject2\output\txt')
    OUTPUT_FILE = Path(r'D:\code\EndDesign\DeepseekLabel\annotations.json')
    
    # 性能配置
    MAX_CONCURRENT = int(os.getenv('MAX_CONCURRENT', 3))
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', 60))
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    CACHE_SIZE = int(os.getenv('CACHE_SIZE', 100))
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = Path('./logs/annotator.log')
    
    # 验证API密钥
    @classmethod
    def validate(cls):
        if not cls.DEEPSEEK_API_KEY:
            raise ValueError("请在.env文件中设置DEEPSEEK_API_KEY")
        if cls.DEEPSEEK_API_KEY == 'your_api_key_here':
            raise ValueError("请修改.env文件中的API密钥为真实值")
        return True

# 实体类型（基于现有标注）
ENTITY_TYPES = [
    "树形结构", "线性结构", "图结构", "查找算法", "排序算法", "遍历算法",
    "核心概念", "性能指标", "存储结构", "算法策略", "基本操作", "数据类型",
    "数据结构", "应用系统", "课程", "复杂度", "算法"
]

# 关系类型映射
RELATION_TYPES = {
    # 分类关系 (category 1)
    "is-a": {"id": 1, "name_cn": "属于", "category": 1, 
             "description": "表示某概念在更高层概念之下，是其一种具体形式"},
    "contains": {"id": 2, "name_cn": "包含", "category": 1,
                 "description": "表示某概念由若干子概念组成，或作为子概念的集合"},
    "derived-from": {"id": 3, "name_cn": "衍生自", "category": 1,
                     "description": "表示某算法或结构是在已有算法/结构基础上的变体或改进版本"},
    "refines-to": {"id": 4, "name_cn": "细化为", "category": 1,
                   "description": "表示对抽象概念进行更细粒度的分类或具体化"},
    
    # 依赖关系 (category 2)
    "based-on": {"id": 5, "name_cn": "基于", "category": 2,
                 "description": "表示某结构或算法在实现上以另一种结构为基础"},
    "depends-on": {"id": 6, "name_cn": "依赖", "category": 2,
                   "description": "表示某算法的定义或实现依赖于另一概念或结构"},
    "uses": {"id": 7, "name_cn": "使用", "category": 2,
             "description": "表示某算法在实现过程中会调用或利用另一结构/算法"},
    "implemented-by": {"id": 8, "name_cn": "实现于", "category": 2,
                       "description": "表示某抽象数据类型由具体结构实现"},
    
    # 性能比较 (category 3)
    "time-complexity-compare": {"id": 9, "name_cn": "时间复杂度对比", "category": 3},
    "space-complexity-compare": {"id": 10, "name_cn": "空间复杂度对比", "category": 3},
    "stability-compare": {"id": 11, "name_cn": "稳定性对比", "category": 3},
    "optimizes": {"id": 12, "name_cn": "优化", "category": 3},
    "alternative-to": {"id": 13, "name_cn": "替代", "category": 3},
    "applicable-to": {"id": 14, "name_cn": "适用场景", "category": 3},
    
    # 教学关系 (category 4)
    "prerequisite-for": {"id": 15, "name_cn": "前置支撑", "category": 4},
    "post-dependency": {"id": 16, "name_cn": "后置依赖", "category": 4},
    "applied-in": {"id": 17, "name_cn": "应用于", "category": 4},
    
    # 演变关系 (category 5)
    "proposed-in": {"id": 18, "name_cn": "提出于", "category": 5},
    "improves": {"id": 19, "name_cn": "改进", "category": 5},
    "extended-to": {"id": 20, "name_cn": "扩展为", "category": 5},
    "evolves-to": {"id": 21, "name_cn": "衍生为", "category": 5},
    
    # 应用关系 (category 6)
    "solves": {"id": 22, "name_cn": "解决", "category": 6},
    "abstracts-to": {"id": 23, "name_cn": "抽象为", "category": 6},
    "equivalent-to": {"id": 24, "name_cn": "等价于", "category": 6},
    
    # 元知识 (category 7)
    "cites": {"id": 25, "name_cn": "引用", "category": 7},
    "research-hotness": {"id": 26, "name_cn": "研究热度", "category": 7},
    "difficulty": {"id": 27, "name_cn": "难度", "category": 7},
    "learning-order": {"id": 28, "name_cn": "推荐学习顺序", "category": 7}
}

# 关系别名映射（用于API返回结果的后处理）
RELATION_ALIASES = {
    "属于": "is-a",
    "是": "is-a",
    "是一种": "is-a",
    "包含": "contains",
    "包括": "contains",
    "有": "contains",
    "衍生": "derived-from",
    "派生": "derived-from",
    "细化": "refines-to",
    "具体化": "refines-to",
    "基于": "based-on",
    "依赖": "depends-on",
    "使用": "uses",
    "利用": "uses",
    "实现": "implemented-by",
    "通过": "implemented-by",
    "时间复杂度": "time-complexity-compare",
    "空间复杂度": "space-complexity-compare",
    "稳定性": "stability-compare",
    "优化": "optimizes",
    "优于": "optimizes",
    "替代": "alternative-to",
    "代替": "alternative-to",
    "适用于": "applicable-to",
    "应用": "applied-in",
    "前置": "prerequisite-for",
    "前提": "prerequisite-for",
    "后置": "post-dependency",
    "改进": "improves",
    "扩展": "extended-to",
    "解决": "solves",
    "抽象": "abstracts-to",
    "等价": "equivalent-to",
    "同义词": "equivalent-to"
}
