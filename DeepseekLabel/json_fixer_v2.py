# json_fixer_v2.py
"""增强版JSON修复器 - 专门处理截断的JSON"""
import re
import json
from typing import Dict, List, Any, Optional
from loguru import logger

class JSONFixerV2:
    """增强版JSON修复器，专门处理截断的JSON"""
    
    @staticmethod
    def extract_entities_from_truncated(text: str) -> List[Dict]:
        """从截断的文本中提取实体数组"""
        entities = []
        
        # 方法1: 匹配完整的实体对象（包含所有字段）
        pattern1 = r'\{\s*"text"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*,\s*"type"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*(?:,\s*"start"\s*:\s*(\d+))?\s*(?:,\s*"end"\s*:\s*(\d+))?\s*(?:,\s*"confidence"\s*:\s*([\d.]+))?\s*\}'
        
        for match in re.finditer(pattern1, text, re.DOTALL):
            entity = {
                "text": match.group(1).replace('\\"', '"').strip(),
                "type": match.group(2).replace('\\"', '"').strip(),
                "start": int(match.group(3)) if match.group(3) else 0,
                "end": int(match.group(4)) if match.group(4) else 0,
                "confidence": float(match.group(5)) if match.group(5) else 0.9
            }
            if entity["text"] and entity["type"]:
                entities.append(entity)
        
        # 方法2: 如果方法1没找到，尝试更宽松的匹配（只要求text和type）
        if not entities:
            pattern2 = r'"text"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*,\s*"type"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"'
            for match in re.finditer(pattern2, text, re.DOTALL):
                entity = {
                    "text": match.group(1).replace('\\"', '"').strip(),
                    "type": match.group(2).replace('\\"', '"').strip(),
                    "start": 0,
                    "end": 0,
                    "confidence": 0.9
                }
                if entity["text"] and entity["type"]:
                    entities.append(entity)
        
        logger.debug(f"从截断文本中提取到 {len(entities)} 个实体")
        return entities
    
    @staticmethod
    def extract_relations_from_truncated(text: str) -> List[Dict]:
        """从截断的文本中提取关系数组"""
        relations = []
        
        # 方法1: 匹配完整的关系对象
        pattern1 = r'\{\s*"subject"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*,\s*"predicate"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*,\s*"object"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*(?:,\s*"confidence"\s*:\s*([\d.]+))?\s*\}'
        
        for match in re.finditer(pattern1, text, re.DOTALL):
            relation = {
                "subject": match.group(1).replace('\\"', '"').strip(),
                "predicate": match.group(2).replace('\\"', '"').strip(),
                "object": match.group(3).replace('\\"', '"').strip(),
                "confidence": float(match.group(4)) if match.group(4) else 0.9
            }
            if relation["subject"] and relation["predicate"] and relation["object"]:
                relations.append(relation)
        
        # 方法2: 尝试不同的字段顺序
        if not relations:
            pattern2 = r'"subject"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*,\s*"predicate"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"\s*,\s*"object"\s*:\s*"([^"\\]*(?:\\.[^"\\]*)*)"'
            for match in re.finditer(pattern2, text, re.DOTALL):
                relation = {
                    "subject": match.group(1).replace('\\"', '"').strip(),
                    "predicate": match.group(2).replace('\\"', '"').strip(),
                    "object": match.group(3).replace('\\"', '"').strip(),
                    "confidence": 0.9
                }
                if relation["subject"] and relation["predicate"] and relation["object"]:
                    relations.append(relation)
        
        logger.debug(f"从截断文本中提取到 {len(relations)} 个关系")
        return relations
    
    @classmethod
    def fix(cls, content: str) -> Dict[str, Any]:
        """主修复方法，返回包含 entities 和 relations 的字典"""
        if not content or not content.strip():
            logger.warning("内容为空")
            return {"entities": [], "relations": []}
        
        # 首先尝试完整解析
        try:
            result = json.loads(content)
            if isinstance(result, dict):
                # 验证并清理结果
                entities = result.get("entities", [])
                relations = result.get("relations", [])
                
                if not isinstance(entities, list):
                    entities = []
                if not isinstance(relations, list):
                    relations = []
                
                logger.debug(f"JSON解析成功: {len(entities)}实体, {len(relations)}关系")
                return {"entities": entities, "relations": relations}
        except json.JSONDecodeError as e:
            logger.debug(f"JSON解析失败: {e}，尝试修复")
        
        # 尝试修复截断的JSON
        result = {"entities": [], "relations": []}
        
        # 提取 entities
        entities = cls.extract_entities_from_truncated(content)
        if entities:
            result["entities"] = entities
            logger.info(f"修复提取到 {len(entities)} 个实体")
        
        # 提取 relations
        relations = cls.extract_relations_from_truncated(content)
        if relations:
            result["relations"] = relations
            logger.info(f"修复提取到 {len(relations)} 个关系")
        
        if not entities and not relations:
            logger.warning("无法从截断的JSON中提取任何数据")
        
        return result
