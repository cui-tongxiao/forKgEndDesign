# enhanced_client_v2.py
"""从源头解决warning的增强客户端"""
import aiohttp
import asyncio
import json
import hashlib
import random
from typing import Dict, List
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from config import Config, ENTITY_TYPES, RELATION_TYPES, RELATION_ALIASES
from text_preprocessor import TextPreprocessor
from json_fixer_v2 import JSONFixerV2

class EnhancedDeepSeekClientV2:
    """从源头解决问题的增强版客户端"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or Config.DEEPSEEK_API_KEY
        self.base_url = Config.DEEPSEEK_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self.cache = {}
        self.preprocessor = TextPreprocessor()
        self.json_fixer = JSONFixerV2()
        self.max_text_length = 3000  # 超过此长度则分块处理
        
        logger.info(f"V2增强版DeepSeek客户端初始化完成")
    
    def _build_system_prompt(self) -> str:
        """精简的系统提示 - 减少token消耗，强制完整JSON"""
        return """你是专业的数据结构知识抽取助手。从文本中识别实体和关系，只输出JSON，不要任何解释。

实体类型：数据结构、算法、核心概念、性能指标、树形结构、图结构、线性结构、人物、著作
关系类型：is-a、contains、has-property、used-in、invented-by、defined-in、proposed-by、example-of

输出格式必须严格如下（确保JSON完整有效）：
{
    "entities": [{"text": "实体名", "type": "实体类型", "start": 0, "end": 0, "confidence": 0.9}],
    "relations": [{"subject": "源实体", "predicate": "关系类型", "object": "目标实体", "confidence": 0.9}]
}

注意：必须输出完整且有效的JSON，不要截断。"""
    
    def _build_user_prompt(self, text: str) -> str:
        """精简的用户提示"""
        return f"""文本：
{text}

JSON："""
    
    def split_text_intelligently(self, text: str, chunk_size: int = 1200, overlap: int = 200) -> List[str]:
        """智能分段：按段落边界分割，支持重叠"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        paragraphs = text.split('\n')
        
        current_chunk = ""
        for para in paragraphs:
            if len(current_chunk) + len(para) + 1 <= chunk_size:
                current_chunk += para + "\n"
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                    # 保留最后overlap字符作为重叠
                    if overlap > 0 and len(current_chunk) > overlap:
                        current_chunk = current_chunk[-overlap:] + para + "\n"
                    else:
                        current_chunk = para + "\n"
                else:
                    current_chunk = para + "\n"
        
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _deduplicate_entities(self, entities: List[Dict]) -> List[Dict]:
        """实体去重"""
        seen = set()
        unique = []
        for e in entities:
            key = (e['text'], e['type'])
            if key not in seen:
                seen.add(key)
                unique.append(e)
        return unique
    
    def _deduplicate_relations(self, relations: List[Dict]) -> List[Dict]:
        """关系去重"""
        seen = set()
        unique = []
        for r in relations:
            key = (r['subject'], r['predicate'], r['object'])
            if key not in seen:
                seen.add(key)
                unique.append(r)
        return unique
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def _annotate_chunk(self, session: aiohttp.ClientSession, text: str) -> Dict:
        """标注单个文本块 - 核心优化"""
        
        try:
            # 随机延迟
            await asyncio.sleep(random.uniform(0.3, 0.8))
            
            async with session.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": self._build_system_prompt()},
                        {"role": "user", "content": self._build_user_prompt(text)},
                        {"role": "assistant", "content": '{"entities": ['}  # 预填充JSON开头
                    ],
                    "temperature": 0.0,  # 完全确定性
                    "max_tokens": 1200,  # 增加到1200，确保有足够空间返回完整JSON
                    "top_p": 0.95,
                    "response_format": {"type": "json_object"}
                },
                timeout=aiohttp.ClientTimeout(total=180)  # 3分钟超时
            ) as response:
                
                if response.status == 200:
                    api_result = await response.json()
                    content = api_result['choices'][0]['message']['content']
                    
                    # 补全预填充的部分
                    if not content.startswith('{'):
                        content = '{"entities": [' + content
                    
                    # 使用V2 JSON修复器
                    result = self.json_fixer.fix(content)
                    
                    if result and 'error' not in result:
                        logger.debug(f"分块标注成功: {len(result.get('entities', []))}实体, "
                                   f"{len(result.get('relations', []))}关系")
                        return result
                    else:
                        logger.warning(f"分块JSON解析失败")
                        return {"entities": [], "relations": []}
                
                elif response.status == 429:
                    logger.warning("API限流")
                    await asyncio.sleep(5)
                    raise aiohttp.ClientError("API限流")
                
                else:
                    logger.error(f"API错误 {response.status}")
                    return {"entities": [], "relations": []}
                    
        except asyncio.TimeoutError:
            logger.error("分块请求超时")
            return {"entities": [], "relations": []}
        except Exception as e:
            logger.error(f"分块处理错误: {e}")
            return {"entities": [], "relations": []}
    
    def _merge_chunk_results(self, chunk_results: List) -> Dict:
        """合并分块结果，处理None和异常"""
        merged = {"entities": [], "relations": []}
        
        for i, res in enumerate(chunk_results):
            if isinstance(res, Exception):
                logger.error(f"分块 {i+1} 处理异常: {res}")
                continue
            if res is None:
                logger.warning(f"分块 {i+1} 返回None")
                continue
            if not isinstance(res, dict):
                logger.warning(f"分块 {i+1} 返回类型错误: {type(res)}")
                continue
            
            # 安全地获取entities和relations
            entities = res.get("entities")
            if entities is None:
                entities = []
            elif not isinstance(entities, list):
                logger.warning(f"分块 {i+1} entities不是列表: {type(entities)}")
                entities = []
            
            relations = res.get("relations")
            if relations is None:
                relations = []
            elif not isinstance(relations, list):
                logger.warning(f"分块 {i+1} relations不是列表: {type(relations)}")
                relations = []
            
            merged["entities"].extend(entities)
            merged["relations"].extend(relations)
        
        return merged
    
    async def annotate_text(self, session: aiohttp.ClientSession, text: str) -> Dict:
        """标注文本 - 自动分段处理"""
        
        # 检查缓存
        cache_key = hashlib.md5(text.encode()).hexdigest()
        if cache_key in self.cache:
            logger.debug("使用缓存结果")
            return self.cache[cache_key]
        
        # 文本预处理
        cleaned_text, changes = self.preprocessor.clean_text(text)
        
        # 根据文本长度决定是否分块
        if len(cleaned_text) > self.max_text_length:
            # 智能分段（带重叠）
            chunks = self.split_text_intelligently(cleaned_text, chunk_size=1200, overlap=200)
            logger.debug(f"文本过长({len(cleaned_text)}字符)，分为 {len(chunks)} 段")
            
            # 多段并发处理
            tasks = [self._annotate_chunk(session, chunk) for chunk in chunks]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 合并结果（安全处理None和异常）
            merged = self._merge_chunk_results(results)
            
            # 去重
            merged['entities'] = self._deduplicate_entities(merged['entities'])
            merged['relations'] = self._deduplicate_relations(merged['relations'])
            
            result = merged
        else:
            # 单段直接处理
            logger.debug(f"文本长度适中({len(cleaned_text)}字符)，单次处理")
            result = await self._annotate_chunk(session, cleaned_text)
        
        # 后处理关系类型
        if 'relations' in result:
            for rel in result['relations']:
                pred = rel.get('predicate', '')
                if pred in RELATION_ALIASES:
                    rel['predicate'] = RELATION_ALIASES[pred]
        
        # 缓存
        if len(self.cache) < Config.CACHE_SIZE:
            self.cache[cache_key] = result
        
        logger.info(f"标注成功: {len(result.get('entities', []))}实体, "
                   f"{len(result.get('relations', []))}关系")
        
        return result
