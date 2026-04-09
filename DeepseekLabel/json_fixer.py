# json_fixer.py
"""JSON修复模块 - 处理API返回的不规范JSON - 增强版"""
import re
import json
from typing import Optional, Dict, Any
from loguru import logger

class JSONFixer:
    """JSON修复器 - 增强版"""
    
    def extract_and_fix_json(self, text: str) -> Dict[str, Any]:
        """从文本中提取并修复JSON - 永不返回None"""
        
        if not text or not text.strip():
            logger.warning("API返回空文本")
            return {"entities": [], "relations": [], "error": "空文本"}
        
        # 方法1: 查找完整的JSON对象
        json_str = self._extract_json_brackets(text)
        
        if not json_str:
            logger.warning(f"无法提取JSON对象，尝试正则提取。文本前200字符: {text[:200]}")
            # 直接尝试正则提取
            return self._regex_extract(text)
        
        # 清理和修复
        json_str = self._clean_json(json_str)
        
        # 尝试解析
        for attempt in range(3):
            try:
                result = json.loads(json_str)
                
                # 验证结果格式
                if not isinstance(result, dict):
                    result = {"entities": [], "relations": []}
                
                if 'entities' not in result:
                    result['entities'] = []
                if 'relations' not in result:
                    result['relations'] = []
                
                # 过滤掉无效的实体和关系
                result['entities'] = [e for e in result['entities'] 
                                     if isinstance(e, dict) and e.get('text') and e.get('type')]
                result['relations'] = [r for r in result['relations'] 
                                      if isinstance(r, dict) and r.get('subject') and 
                                      r.get('predicate') and r.get('object')]
                
                logger.debug(f"JSON解析成功: {len(result['entities'])}实体, {len(result['relations'])}关系")
                return result
                
            except json.JSONDecodeError as e:
                logger.warning(f"JSON解析失败 (尝试 {attempt + 1}/3): {e}")
                
                if attempt < 2:
                    # 应用更激进的修复
                    json_str = self._aggressive_fix(json_str, e)
                else:
                    # 最后尝试：正则提取
                    logger.warning(f"JSON修复失败，尝试正则提取")
                    return self._regex_extract(text)
        
        return {"entities": [], "relations": [], "error": "JSON解析失败"}
    
    def _extract_json_brackets(self, text: str) -> Optional[str]:
        """提取最外层的{}或[] - 增强版（支持截断修复）"""
        # 查找第一个 { 或 [
        start_brace = text.find('{')
        start_bracket = text.find('[')
        
        if start_brace == -1 and start_bracket == -1:
            logger.debug("未找到JSON起始标记")
            return None
        
        # 确定起始位置和类型
        if start_brace == -1:
            start = start_bracket
            open_char, close_char = '[', ']'
        elif start_bracket == -1:
            start = start_brace
            open_char, close_char = '{', '}'
        else:
            start = min(start_brace, start_bracket)
            open_char = text[start]
            close_char = '}' if open_char == '{' else ']'
        
        # 使用栈匹配括号
        stack = []
        for i in range(start, len(text)):
            char = text[i]
            
            if char in '{[':
                stack.append(char)
            elif char in '}]':
                if stack:
                    last = stack.pop()
                    # 检查括号匹配
                    if (last == '{' and char == '}') or (last == '[' and char == ']'):
                        if not stack:
                            return text[start:i+1]
                    else:
                        # 括号不匹配，继续
                        pass
        
        # 如果没找到完整的JSON，尝试修复截断的JSON
        if stack:
            logger.warning(f"JSON可能被截断，尝试修复。未闭合的括号数: {len(stack)}")
            json_str = text[start:]
            # 补全缺失的闭合括号
            for bracket in reversed(stack):
                if bracket == '{':
                    json_str += '}'
                elif bracket == '[':
                    json_str += ']'
            logger.debug(f"修复后的JSON长度: {len(json_str)}")
            return json_str
        
        logger.debug("未找到匹配的JSON结束标记")
        return None
    
    def _regex_extract(self, text: str) -> Dict[str, Any]:
        """使用正则表达式强制提取entities和relations - 增强版（支持截断）"""
        result = {"entities": [], "relations": []}
        
        try:
            # 提取entities数组（支持多行和截断）
            # 方法1: 尝试找到完整的数组
            entities_pattern = r'"entities"\s*:\s*\[(.*?)\]'
            entities_match = re.search(entities_pattern, text, re.DOTALL)
            
            if not entities_match:
                # 方法2: 如果没有闭合的]，尝试提取到文本末尾或下一个主要字段
                entities_pattern_truncated = r'"entities"\s*:\s*\[(.*?)(?:"relations"|$)'
                entities_match = re.search(entities_pattern_truncated, text, re.DOTALL)
            
            if entities_match:
                entities_content = entities_match.group(1)
                
                # 尝试标准JSON解析
                entities_str = '[' + entities_content + ']'
                try:
                    entities = json.loads(entities_str)
                    if isinstance(entities, list):
                        result['entities'] = entities
                        logger.debug(f"正则提取entities成功: {len(entities)}个")
                except:
                    logger.debug("正则提取entities失败，尝试逐个解析")
                    # 逐个提取entity对象（支持不完整的最后一个对象）
                    entities = []
                    
                    # 完整的entity对象
                    entity_pattern = r'\{\s*"text"\s*:\s*"([^"]+)"\s*,\s*"type"\s*:\s*"([^"]+)"[^}]*?\}'
                    for match in re.finditer(entity_pattern, entities_content):
                        entities.append({
                            "text": match.group(1),
                            "type": match.group(2),
                            "start": 0,
                            "end": 0,
                            "confidence": 0.9
                        })
                    
                    # 如果没找到，尝试更宽松的模式
                    if not entities:
                        entity_pattern2 = r'"text"\s*:\s*"([^"]+)"\s*,\s*"type"\s*:\s*"([^"]+)"'
                        for match in re.finditer(entity_pattern2, entities_content):
                            entities.append({
                                "text": match.group(1),
                                "type": match.group(2),
                                "start": 0,
                                "end": 0,
                                "confidence": 0.9
                            })
                    
                    result['entities'] = entities
                    logger.debug(f"逐个提取entities成功: {len(entities)}个")
            
            # 提取relations数组（支持多行和截断）
            # 方法1: 尝试找到完整的数组
            relations_pattern = r'"relations"\s*:\s*\[(.*?)\]'
            relations_match = re.search(relations_pattern, text, re.DOTALL)
            
            if not relations_match:
                # 方法2: 如果没有闭合的]，尝试提取到文本末尾
                relations_pattern_truncated = r'"relations"\s*:\s*\[(.*?)$'
                relations_match = re.search(relations_pattern_truncated, text, re.DOTALL)
            
            if relations_match:
                relations_str = '[' + relations_match.group(1) + ']'
                try:
                    relations = json.loads(relations_str)
                    if isinstance(relations, list):
                        result['relations'] = relations
                        logger.debug(f"正则提取relations成功: {len(relations)}个")
                except:
                    logger.debug("正则提取relations失败，尝试逐个解析")
                    # 逐个提取relation对象（支持多种格式和截断）
                    relations = []
                    relations_content = relations_match.group(1)
                    
                    # 格式1: 完整的relation对象
                    relation_pattern1 = r'\{\s*"subject"\s*:\s*"([^"]+)"\s*,\s*"predicate"\s*:\s*"([^"]+)"\s*,\s*"object"\s*:\s*"([^"]+)"[^}]*?\}'
                    for match in re.finditer(relation_pattern1, relations_content):
                        relations.append({
                            "subject": match.group(1),
                            "predicate": match.group(2),
                            "object": match.group(3),
                            "confidence": 0.9
                        })
                    
                    # 格式2: 顺序不同的完整对象
                    if not relations:
                        relation_pattern2 = r'\{\s*"subject"\s*:\s*"([^"]+)"\s*,\s*"object"\s*:\s*"([^"]+)"\s*,\s*"predicate"\s*:\s*"([^"]+)"[^}]*?\}'
                        for match in re.finditer(relation_pattern2, relations_content):
                            relations.append({
                                "subject": match.group(1),
                                "predicate": match.group(3),
                                "object": match.group(2),
                                "confidence": 0.9
                            })
                    
                    # 格式3: 更宽松的模式（不要求完整的{}）
                    if not relations:
                        # 查找所有包含subject/predicate/object的片段
                        relation_pattern3 = r'"subject"\s*:\s*"([^"]+)"\s*,\s*"predicate"\s*:\s*"([^"]+)"\s*,\s*"object"\s*:\s*"([^"]+)"'
                        for match in re.finditer(relation_pattern3, relations_content):
                            relations.append({
                                "subject": match.group(1),
                                "predicate": match.group(2),
                                "object": match.group(3),
                                "confidence": 0.9
                            })
                    
                    result['relations'] = relations
                    logger.debug(f"逐个提取relations成功: {len(relations)}个")
            
            if result['entities'] or result['relations']:
                logger.info(f"正则提取成功: {len(result['entities'])}实体, {len(result['relations'])}关系")
                return result
            else:
                logger.warning("正则提取失败，返回空结果")
                return {"entities": [], "relations": [], "error": "正则提取失败"}
                
        except Exception as e:
            logger.error(f"正则提取异常: {e}")
            return {"entities": [], "relations": [], "error": f"正则提取异常: {str(e)}"}
    
    def _clean_json(self, json_str: str) -> str:
        """清理JSON字符串"""
        # 移除控制字符（保留空格、换行、制表符）
        json_str = ''.join(char for char in json_str 
                          if ord(char) >= 32 or char in '\n\r\t')
        
        # 修复常见错误
        # 1. 多余的逗号
        json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
        
        # 2. 缺少逗号（对象之间）
        json_str = re.sub(r'\}(\s*)\{', r'},\1{', json_str)
        
        # 3. 缺少逗号（数组元素之间）
        json_str = re.sub(r'\](\s*)\[', r'],\1[', json_str)
        
        return json_str
    
    def _aggressive_fix(self, json_str: str, error: json.JSONDecodeError) -> str:
        """激进的修复方法"""
        
        # 根据错误类型进行修复
        error_msg = str(error)
        
        if 'Expecting property name' in error_msg:
            # 属性名缺少引号
            json_str = re.sub(r'([{,]\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', json_str)
        
        elif 'Expecting value' in error_msg:
            # 值缺失，尝试添加null
            json_str = re.sub(r':\s*,', ': null,', json_str)
            json_str = re.sub(r':\s*\}', ': null}', json_str)
        
        elif 'Expecting' in error_msg and 'delimiter' in error_msg:
            # 分隔符问题
            if ':' in error_msg:
                # 缺少冒号
                json_str = re.sub(r'"([^"]+)"\s+(["\d\[\{])', r'"\1": \2', json_str)
            elif ',' in error_msg:
                # 缺少逗号
                json_str = re.sub(r'(["\d\}\]])(\s*)(["\{])', r'\1,\2\3', json_str)
        
        elif 'Invalid control character' in error_msg:
            # 无效的控制字符
            json_str = ''.join(char for char in json_str if ord(char) >= 32 or char in '\n\r\t')
        
        return json_str
