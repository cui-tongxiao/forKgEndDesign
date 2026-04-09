"""
训练配置文件
"""
from pathlib import Path

class TrainingConfig:
    """训练配置"""
    
    # 数据路径
    DATA_DIR = Path("D:/code/EndDesign/training_data")
    MODEL_DIR = Path("D:/code/EndDesign/models")
    LOG_DIR = Path("D:/code/EndDesign/logs")
    
    # 模型参数
    BERT_MODEL = "bert-base-chinese"  # 使用中文BERT
    MAX_LENGTH = 512
    BATCH_SIZE = 16
    LEARNING_RATE = 2e-5
    NUM_EPOCHS = 10
    WARMUP_STEPS = 500
    
    # 实体识别参数
    NER_DROPOUT = 0.1
    NER_HIDDEN_SIZE = 768
    
    # 关系抽取参数
    RE_DROPOUT = 0.1
    RE_HIDDEN_SIZE = 768
    
    # 训练参数
    GRADIENT_ACCUMULATION_STEPS = 2
    MAX_GRAD_NORM = 1.0
    WEIGHT_DECAY = 0.01
    ADAM_EPSILON = 1e-8
    
    # 早停参数
    EARLY_STOPPING_PATIENCE = 3
    
    # 设备
    DEVICE = "cuda" if __import__("torch").cuda.is_available() else "cpu"
    
    # 随机种子
    SEED = 42
    
    @classmethod
    def create_dirs(cls):
        """创建必要的目录"""
        cls.DATA_DIR.mkdir(parents=True, exist_ok=True)
        cls.MODEL_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)
