"""重新处理失败的文件"""
import json
import asyncio
from pathlib import Path
from annotator import DeepSeekAnnotator
from loguru import logger

async def main():
    # 读取当前的annotations.json
    annotations_file = Path("annotations.json")
    
    if not annotations_file.exists():
        print("annotations.json 不存在")
        return
    
    with open(annotations_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 找出失败的文件
    failed_files = []
    for filename, result in data.get('annotations', {}).items():
        if result.get('status') == 'failed':
            failed_files.append(filename)
    
    print(f"找到 {len(failed_files)} 个失败的文件:")
    for f in failed_files:
        print(f"  - {f}: {data['annotations'][f].get('error', 'unknown')}")
    
    if not failed_files:
        print("没有失败的文件需要重试")
        return
    
    # 询问是否重试
    response = input(f"\n是否重新处理这 {len(failed_files)} 个文件? (y/n): ")
    if response.lower() != 'y':
        print("取消操作")
        return
    
    # 从annotations中删除这些失败的文件
    for filename in failed_files:
        del data['annotations'][filename]
    
    # 保存更新后的annotations.json
    with open(annotations_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n已从annotations.json中删除 {len(failed_files)} 个失败记录")
    print("现在运行标注器重新处理这些文件...\n")
    
    # 重新运行标注器（断点续传模式）
    annotator = DeepSeekAnnotator()
    await annotator.batch_annotate(resume=True)

if __name__ == "__main__":
    asyncio.run(main())
