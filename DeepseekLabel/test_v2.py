"""快速测试V2客户端"""
import asyncio
from annotator import BatchAnnotator

async def test():
    print("=" * 60)
    print("测试V2增强客户端")
    print("=" * 60)
    print()
    
    annotator = BatchAnnotator()
    
    print("开始测试单个文件...")
    await annotator.process_all_files(resume=True, test_mode=True)
    
    print()
    print("=" * 60)
    print("测试完成！")
    print("=" * 60)
    print()
    print("检查要点:")
    print("1. 日志中应该有 'V2增强版DeepSeek客户端初始化完成'")
    print("2. 日志中应该有 '文本分为X段'（如果文本>1500字符）")
    print("3. 日志中应该有 '分块标注成功'")
    print("4. WARNING日志应该大幅减少")
    print()
    print("如果测试成功，运行: python main.py")

if __name__ == "__main__":
    asyncio.run(test())
