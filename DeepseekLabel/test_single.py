"""
快速测试脚本 - 测试单个文件的标注效果
"""
import asyncio
import aiohttp
import json
from pathlib import Path
from loguru import logger
import sys

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from enhanced_client import EnhancedDeepSeekClient
from models import Annotation, Entity, Relation

async def test_single_file(file_path: str):
    """测试单个文件"""
    
    file_path = Path(file_path)
    
    if not file_path.exists():
        logger.error(f"文件不存在: {file_path}")
        return
    
    logger.info(f"测试文件: {file_path.name}")
    
    # 读取文件
    try:
        text = file_path.read_text(encoding='utf-8')
        logger.info(f"文件大小: {len(text)} 字符")
    except Exception as e:
        logger.error(f"读取文件失败: {e}")
        return
    
    # 创建客户端
    client = EnhancedDeepSeekClient()
    
    # 测试API
    async with aiohttp.ClientSession() as session:
        try:
            logger.info("开始调用API...")
            result = await client.annotate_text(session, text)
            
            logger.info("=" * 60)
            logger.info("API返回结果:")
            logger.info("=" * 60)
            logger.info(f"实体数: {len(result.get('entities', []))}")
            logger.info(f"关系数: {len(result.get('relations', []))}")
            
            if 'error' in result:
                logger.error(f"错误: {result['error']}")
            else:
                # 显示实体
                logger.info("\n实体列表:")
                for i, e in enumerate(result.get('entities', [])[:10], 1):
                    logger.info(f"  {i}. {e.get('text')} ({e.get('type')}) - 置信度: {e.get('confidence', 0):.2f}")
                
                if len(result.get('entities', [])) > 10:
                    logger.info(f"  ... 还有 {len(result.get('entities', [])) - 10} 个实体")
                
                # 显示关系
                logger.info("\n关系列表:")
                for i, r in enumerate(result.get('relations', [])[:10], 1):
                    logger.info(f"  {i}. {r.get('subject')} --[{r.get('predicate')}]--> {r.get('object')}")
                
                if len(result.get('relations', [])) > 10:
                    logger.info(f"  ... 还有 {len(result.get('relations', [])) - 10} 个关系")
            
            # 保存调试信息
            debug_file = Path('debug_output.json')
            with open(debug_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            logger.info(f"\n调试信息已保存到: {debug_file}")
            
        except Exception as e:
            logger.error(f"测试失败: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        asyncio.run(test_single_file(sys.argv[1]))
    else:
        # 默认测试第一个文件
        test_file = Path(r"D:\code\EndDesign\pythonProject2\output\txt\page_041_045.txt")
        if test_file.exists():
            asyncio.run(test_single_file(str(test_file)))
        else:
            logger.error("请指定要测试的文件: python test_single.py <文件路径>")
