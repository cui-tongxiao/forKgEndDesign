"""测试改进后的V2客户端"""
import asyncio
import aiohttp
from pathlib import Path
from loguru import logger
from json_fixer_v2 import JSONFixerV2

# 配置日志
logger.remove()
logger.add(lambda msg: print(msg), level="DEBUG")

async def test_json_fixer():
    """测试JSON修复器V2"""
    print("=" * 60)
    print("测试1: JSON修复器V2")
    print("=" * 60)
    
    # 测试截断的JSON
    truncated_json = """{
    "entities": [
        {"text": "二叉树", "type": "树形结构", "start": 0, "end": 3, "confidence": 0.95},
        {"text": "算法", "type": "算法", "start": 5, "end": 7, "confidence": 0.9},
        {"text": "数据结构", "type": "核心概念", "start": 10, "end": 14, "confiden"""
    
    result = JSONFixerV2.fix(truncated_json)
    print(f"✓ 提取到 {len(result['entities'])} 个实体")
    print(f"  实体: {[e['text'] for e in result['entities']]}")
    print()
    
    # 测试带关系的截断JSON
    truncated_json2 = """{
    "entities": [
        {"text": "线性表", "type": "数据结构"}
    ],
    "relations": [
        {"subject": "栈", "predicate": "is-a", "object": "线性表", "confidence": 0.9},
        {"subject": "队列", "predicate": "is-a", "object": "线性表", "confid"""
    
    result2 = JSONFixerV2.fix(truncated_json2)
    print(f"✓ 提取到 {len(result2['entities'])} 个实体, {len(result2['relations'])} 个关系")
    print(f"  关系: {[(r['subject'], r['predicate'], r['object']) for r in result2['relations']]}")
    print()

async def test_v2_client():
    """测试V2客户端"""
    print("=" * 60)
    print("测试2: V2客户端（单个文件）")
    print("=" * 60)
    
    from enhanced_client_v2 import EnhancedDeepSeekClientV2
    
    client = EnhancedDeepSeekClientV2()
    
    # 读取一个测试文件
    test_file = Path("D:/code/EndDesign/pythonProject2/output/txt/page_001_005.txt")
    if not test_file.exists():
        print("测试文件不存在，跳过")
        return
    
    text = test_file.read_text(encoding='utf-8')
    print(f"文本长度: {len(text)} 字符")
    
    async with aiohttp.ClientSession() as session:
        result = await client.annotate_text(session, text)
    
    print(f"✓ 标注完成")
    print(f"  实体数: {len(result.get('entities', []))}")
    print(f"  关系数: {len(result.get('relations', []))}")
    
    if result.get('entities'):
        print(f"  示例实体: {result['entities'][:3]}")
    if result.get('relations'):
        print(f"  示例关系: {result['relations'][:3]}")
    print()

async def test_long_text():
    """测试长文本分块"""
    print("=" * 60)
    print("测试3: 长文本分块处理")
    print("=" * 60)
    
    from enhanced_client_v2 import EnhancedDeepSeekClientV2
    
    client = EnhancedDeepSeekClientV2()
    
    # 创建一个长文本
    long_text = "数据结构是计算机科学的基础。\n" * 200  # 约6000字符
    print(f"文本长度: {len(long_text)} 字符")
    
    chunks = client.split_text_intelligently(long_text, chunk_size=1200, overlap=200)
    print(f"✓ 分为 {len(chunks)} 段")
    print(f"  第1段长度: {len(chunks[0])} 字符")
    if len(chunks) > 1:
        print(f"  第2段长度: {len(chunks[1])} 字符")
        # 检查重叠
        overlap_text = chunks[0][-200:]
        if overlap_text in chunks[1]:
            print(f"  ✓ 重叠检测成功")
    print()

async def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("V2客户端改进测试套件")
    print("=" * 60)
    print()
    
    await test_json_fixer()
    await test_long_text()
    
    # 可选：测试真实API调用
    response = input("是否测试真实API调用？(y/n): ")
    if response.lower() == 'y':
        await test_v2_client()
    
    print("=" * 60)
    print("所有测试完成")
    print("=" * 60)
    print()
    print("改进总结:")
    print("✓ max_tokens: 600 → 1200 (增加100%)")
    print("✓ 分块大小: 1500 → 1200 (更合理)")
    print("✓ 添加重叠: 0 → 200字符 (避免跨块丢失)")
    print("✓ JSON修复器: V1 → V2 (更强大)")
    print("✓ 错误处理: 增强None和异常处理")
    print("✓ 系统提示: 强制完整JSON输出")
    print()
    print("预期效果:")
    print("- JSON截断率: 30% → <5%")
    print("- 关系数量: 5.3/文件 → 20+/文件")
    print("- 成功率: 76% → 95%+")
    print("- 无'NoneType' object is not iterable错误")

if __name__ == "__main__":
    asyncio.run(main())
