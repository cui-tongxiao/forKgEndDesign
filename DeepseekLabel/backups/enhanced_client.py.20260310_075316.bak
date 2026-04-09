# enhanced_client.py
"""增强的DeepSeek API客户端"""
import aiohttp
import asyncio
import json
import hashlib
import random
from typing import Dict
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from config import Config, ENTITY_TYPES, RELATION_TYPES, RELATION_ALIASES
from text_preprocessor import TextPreprocessor
from json_fixer import JSONFixer

class EnhancedDeepSeekClient:
    """增强版DeepSeek API客户端"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or Config.DEEPSEEK_API_KEY
        self.base_url = Config.DEEPSEEK_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self.cache = {}
        self.preprocessor = TextPreprocessor()
        self.json_fixer = JSONFixer()
        
        logger.info(f"增强版DeepSeek客户端初始化完成")
    
    def _get_cache_key(self, text: str) -> str:
        """生成缓存键"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        entity_types_str = '\n'.join([f"  - {t}" for t in ENTITY_TYPES])
        
        relation_types_str = ''
        for category in range(1, 8):
            category_relations = [f"    {k}({v['name_cn']})" 
                                 for k, v in RELATION_TYPES.items() 
                                 if v['category'] == category]
            if category_relations:
                relation_types_str += f"\n类别{category}:\n" + '\n'.join(category_relations)
        
        return f"""你是专业的数据结构知识抽取助手。从文本中识别实体和关系。

实体类型（{len(ENTITY_TYPES)}种）：
{entity_types_str}

关系类型（{len(RELATION_TYPES)}种）：
{relation_types_str}

要求：
1. 实体类型从上述列表选择
2. 关系类型使用英文key（如is-a、contains）
3. 返回严格的JSON格式
4. 重点识别：概念定义、人物、著作、算法、数据结构

返回格式：
{{
    "entities": [
        {{"text": "二叉树", "type": "树形结构", "start": 0, "end": 3, "confidence": 0.95}}
    ],
    "relations": [
        {{"subject": "二叉树", "predicate": "is-a", "object": "树", "confidence": 0.9}}
    ]
}}"""
    
    def _build_user_prompt(self, text: str) -> str:
        """构建用户提示词"""
        return f"""请从以下数据结构教材文本中识别实体和关系：

{text}

请严格按照JSON格式返回结果。"""
    
    def _post_process(self, result: Dict) -> Dict:
        """后处理API返回结果"""
        if 'relations' in result:
            for rel in result['relations']:
                pred = rel.get('predicate', '')
                if pred in RELATION_ALIASES:
                    rel['predicate'] = RELATION_ALIASES[pred]
                elif pred not in RELATION_TYPES:
                    logger.debug(f"未知关系类型: {pred}")
        
        return result
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def annotate_text(self, session: aiohttp.ClientSession, text: str) -> Dict:
        """异步调用API标注文本"""
        
        # 检查缓存
        cache_key = self._get_cache_key(text)
        if cache_key in self.cache:
            logger.debug("使用缓存结果")
            return self.cache[cache_key]
        
        # 文本预处理
        cleaned_text, changes = self.preprocessor.clean_text(text)
        cleaned_text = self.preprocessor.truncate_if_needed(cleaned_text, max_length=5000)  # 降低到5000字符，提高成功率
        
        try:
            # 随机延迟，避免限流
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            async with session.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": self._build_system_prompt()},
                        {"role": "user", "content": self._build_user_prompt(cleaned_text)}
                    ],
                    "temperature": 0.0,  # 降低到0，提高JSON格式稳定性
                    "max_tokens": 1800,  # 进一步降低，加快速度
                    "top_p": 0.95,
                    "response_format": {"type": "json_object"}  # 强制JSON输出
                },
                timeout=aiohttp.ClientTimeout(total=300)  # 增加超时时间到5分钟（300秒）
            ) as response:
                
                if response.status == 200:
                    api_result = await response.json()
                    content = api_result['choices'][0]['message']['content']
                    
                    # 使用JSON修复器
                    result = self.json_fixer.extract_and_fix_json(content)
                    
                    if result and 'error' not in result:
                        # 后处理
                        result = self._post_process(result)
                        
                        # 缓存
                        if len(self.cache) < Config.CACHE_SIZE:
                            self.cache[cache_key] = result
                        
                        logger.info(f"标注成功: {len(result.get('entities', []))}实体, "
                                  f"{len(result.get('relations', []))}关系")
                        return result
                    else:
                        return result if result else {"entities": [], "relations": [], "error": "JSON解析失败"}
                
                elif response.status == 401:
                    logger.error("API密钥无效")
                    return {"entities": [], "relations": [], "error": "API密钥无效"}
                
                elif response.status == 429:
                    logger.warning("API限流，等待后重试")
                    await asyncio.sleep(5)
                    raise aiohttp.ClientError("API限流")
                
                else:
                    error_text = await response.text()
                    logger.error(f"API错误 {response.status}: {error_text[:200]}")
                    return {"entities": [], "relations": [], "error": f"API错误: {response.status}"}
                    
        except asyncio.TimeoutError:
            logger.error("API请求超时")
            return {"entities": [], "relations": [], "error": "请求超时"}
        except aiohttp.ClientError as e:
            logger.error(f"网络错误: {e}")
            return {"entities": [], "relations": [], "error": f"网络错误: {str(e)}"}
        except Exception as e:
            logger.error(f"未知错误: {e}")
            return {"entities": [], "relations": [], "error": str(e)}
