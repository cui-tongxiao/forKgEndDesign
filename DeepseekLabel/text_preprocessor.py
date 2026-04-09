# text_preprocessor.py
"""文本预处理模块 - 处理教材中的特殊字符和格式"""
import re
import unicodedata
from typing import Tuple, List
from loguru import logger

class TextPreprocessor:
    """文本预处理器"""
    
    def __init__(self):
        # 中文标点符号映射
        self.punctuation_map = {
            '，': ',', '。': '.', '！': '!', '？': '?',
            '：': ':', '；': ';', '"': '"', '"': '"',
            ''': "'", ''': "'", '（': '(', '）': ')',
            '【': '[', '】': ']', '《': '<', '》': '>',
            '、': ','
        }
    
    def clean_text(self, text: str) -> Tuple[str, dict]:
        """清理文本"""
        original_length = len(text)
        
        # 1. 规范化Unicode
        text = unicodedata.normalize('NFKC', text)
        
        # 2. 移除控制字符（保留换行、制表符）
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')
        
        # 3. 规范化空白
        text = re.sub(r' +', ' ', text)  # 多个空格合并
        text = re.sub(r'\n{3,}', '\n\n', text)  # 多个换行合并
        
        # 4. 去除行首行尾空白
        text = '\n'.join(line.strip() for line in text.split('\n'))
        
        changes = {
            'original_length': original_length,
            'new_length': len(text),
            'chars_removed': original_length - len(text)
        }
        
        return text, changes
    
    def truncate_if_needed(self, text: str, max_length: int = 5000) -> str:
        """如果文本过长则截断"""
        if len(text) <= max_length:
            return text
        
        logger.debug(f"文本过长 ({len(text)}字符)，截断到 {max_length} 字符")
        
        # 尝试在段落边界截断
        truncated = text[:max_length]
        last_newline = truncated.rfind('\n\n')
        
        if last_newline > max_length * 0.8:  # 如果在后80%找到段落边界
            return truncated[:last_newline]
        
        return truncated
