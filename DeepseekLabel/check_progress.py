import json
from pathlib import Path

# 检查标注进度
annotation_file = Path("annotations.json")

if annotation_file.exists():
    with open(annotation_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    total_files = len(data['annotations'])
    total_entities = data['stats']['total_entities']
    total_relations = data['stats']['total_relations']
    
    # 计算成功文件数
    success_files = len([a for a in data['annotations'].values() 
                        if len(a.get('entities', [])) > 0])
    
    print("=" * 60)
    print("标注进度报告")
    print("=" * 60)
    print(f"已处理文件: {total_files}/55")
    print(f"成功文件: {success_files}")
    print(f"成功率: {success_files*100/total_files:.1f}%")
    print(f"总实体数: {total_entities}")
    print(f"总关系数: {total_relations}")
    print(f"平均实体/文件: {total_entities/total_files:.1f}")
    print(f"平均关系/文件: {total_relations/total_files:.1f}")
    print("=" * 60)
    
    # 显示最近处理的文件
    print("\n最近处理的5个文件:")
    recent_files = list(data['annotations'].items())[-5:]
    for fname, ann in recent_files:
        entities_count = len(ann.get('entities', []))
        relations_count = len(ann.get('relations', []))
        status = "成功" if entities_count > 0 else "失败"
        print(f"  {fname}: {entities_count}实体, {relations_count}关系 [{status}]")
else:
    print("标注文件不存在，程序可能还未开始或刚开始运行")
