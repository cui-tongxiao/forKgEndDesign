# client.py
import aiohttp
import asyncio
import json
import hashlib
from typing import Dict, Optional, List
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from config import Config, ENTITY_TYPES, RELATION_TYPES, RELATION_ALIASES

class DeepSeekClient:
    """DeepSeek API客户端"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or Config.DEEPSEEK_API_KEY
        self.base_url = Config.DEEPSEEK_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self.cache = {}  # 简单内存缓存
        logger.info(f"DeepSeek客户端初始化完成，API地址: {self.base_url}")
    
    def _get_cache_key(self, text: str) -> str:
        """生成缓存键"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        # 格式化实体类型
        entity_types_str = '\n'.join([f"  - {t}" for t in ENTITY_TYPES])
        
        # 格式化关系类型
        relation_types_str = ''
        for category in range(1, 8):
            category_relations = [f"    {k}({v['name_cn']})" for k, v in RELATION_TYPES.items() 
                                 if v['category'] == category]
            if category_relations:
                relation_types_str += f"\n类别{category}:\n" + '\n'.join(category_relations)
        
        return f"""你是一个专业的数据结构知识抽取助手。你的任务是从文本中识别实体和关系，严格按照给定的类型体系进行标注。

实体类型（共{len(ENTITY_TYPES)}种）：
{entity_types_str}

关系类型（共{len(RELATION_TYPES)}种，使用英文key）：
{relation_types_str}

要求：
1. 实体类型必须从上述列表中选择
2. 关系类型必须使用英文key（如is-a、contains等）
3. 识别实体在文本中的准确位置（start/end索引）
4. 为每个识别结果添加置信度（0-1之间）
5. 返回严格的JSON格式

示例输出格式：
{{
    "entities": [
        {{"text": "二叉树", "type": "树形结构", "start": 0, "end": 3, "confidence": 0.95}}
    ],
    "relations": [
        {{"subject": "二叉树", "predicate": "is-a", "object": "树", 
          "confidence": 0.9}}
    ]
}}"""
    
    def _build_user_prompt(self, text: str) -> str:
        """构建用户提示词"""
        return f"""请从以下文本中识别实体和关系：

{text}

请严格按照系统提示的格式返回JSON结果。"""
    
    def _post_process(self, result: Dict) -> Dict:
        """后处理API返回结果"""
        # 处理关系类型别名
        if 'relations' in result:
            for rel in result['relations']:
                pred = rel.get('predicate', '')
                # 如果是中文，映射为英文key
                if pred in RELATION_ALIASES:
                    rel['original_predicate'] = pred
                    rel['predicate'] = RELATION_ALIASES[pred]
                    logger.debug(f"关系类型映射: {pred} -> {rel['predicate']}")
                # 验证关系类型有效性
                elif pred not in RELATION_TYPES:
                    logger.warning(f"未知关系类型: {pred}")
        
        return result
    
    @retry(
        stop=stop_after_attempt(Config.MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError))
    )
    async def annotate_text(self, session: aiohttp.ClientSession, text: str) -> Dict:
        """异步调用API标注单条文本"""
        
        # 检查缓存
        cache_key = self._get_cache_key(text)
        if cache_key in self.cache:
            logger.debug("使用缓存结果")
            return self.cache[cache_key]
        
        try:
            async with session.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": self._build_system_prompt()},
                        {"role": "user", "content": self._build_user_prompt(text)}
                    ],
                    "temperature": 0.1,  # 降低随机性
                    "max_tokens": 3000,
                    "top_p": 0.9,
                    "frequency_penalty": 0.1,
                    "presence_penalty": 0.1
                },
                timeout=aiohttp.ClientTimeout(total=Config.REQUEST_TIMEOUT)
            ) as response:
                
                if response.status == 200:
                    api_result = await response.json()
                    
                    # 解析返回内容
                    content = api_result['choices'][0]['message']['content']
                    
                    # 提取JSON
                    json_start = content.find('{')
                    json_end = content.rfind('}') + 1
                    
                    if json_start != -1 and json_end > json_start:
                        json_str = content[json_start:json_end]
                        result = json.loads(json_str)
                        
                        # 后处理
                        result = self._post_process(result)
                        
                        # 缓存结果
                        if len(self.cache) < Config.CACHE_SIZE:
                            self.cache[cache_key] = result
                        
                        logger.debug(f"API标注成功，找到 {len(result.get('entities', []))} 个实体，"
                                   f"{len(result.get('relations', []))} 个关系")
                        return result
                    else:
                        logger.error(f"无法提取JSON: {content[:200]}")
                        return {"entities": [], "relations": [], "error": "无法提取JSON"}
                
                elif response.status == 401:
                    logger.error("API密钥无效，请检查.env文件中的DEEPSEEK_API_KEY")
                    raise ValueError("API密钥无效")
                
                elif response.status == 429:
                    logger.warning("API限流，等待后重试")
                    raise aiohttp.ClientError("API限流")
                
                else:
                    error_text = await response.text()
                    logger.error(f"API返回错误 {response.status}: {error_text[:200]}")
                    return {"entities": [], "relations": [], "error": f"API错误: {response.status}"}
                    
        except asyncio.TimeoutError:
            logger.error(f"API请求超时 (>{Config.REQUEST_TIMEOUT}秒)")
            raise
        except aiohttp.ClientError as e:
            logger.error(f"API请求失败: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
            return {"entities": [], "relations": [], "error": f"JSON解析失败: {e}"}
        except Exception as e:
            logger.error(f"未知错误: {e}")
            return {"entities": [], "relations": [], "error": str(e)}
