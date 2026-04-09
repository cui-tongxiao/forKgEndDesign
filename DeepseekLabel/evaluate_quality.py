"""评估标注质量"""
import json
from pathlib import Path
from collections import Counter

def evaluate_quality():
    """评估标注质量"""
    
    # 读取annotations.json
    annotations_file = Path("annotations.json")
    if not annotations_file.exists():
        print("❌ annotations.json 不存在")
        return
    
    with open(annotations_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    annotations = data.get('annotations', {})
    
    print("=" * 70)
    print("标注质量评估报告")
    print("=" * 70)
    print()
    
    # 1. 基本统计
    print("1. 基本统计")
    print("-" * 70)
    total_files = len(annotations)
    success_files = [a for a in annotations.values() if a.get('status') == 'success' or len(a.get('entities', [])) > 0]
    failed_files = [a for a in annotations.values() if a.get('status') == 'failed']
    
    total_entities = sum(len(a.get('entities', [])) for a in annotations.values())
    total_relations = sum(len(a.get('relations', [])) for a in annotations.values())
    
    print(f"总文件数: {total_files}")
    print(f"成功文件: {len(success_files)} ({len(success_files)/total_files*100:.1f}%)")
    print(f"失败文件: {len(failed_files)} ({len(failed_files)/total_files*100:.1f}%)")
    print(f"总实体数: {total_entities}")
    print(f"总关系数: {total_relations}")
    print(f"平均实体/文件: {total_entities/total_files:.1f}")
    print(f"平均关系/文件: {total_relations/total_files:.1f}")
    print()
    
    # 2. 实体类型分布
    print("2. 实体类型分布 (Top 10)")
    print("-" * 70)
    entity_types = Counter()
    for ann in annotations.values():
        for e in ann.get('entities', []):
            entity_types[e.get('type', 'unknown')] += 1
    
    for etype, count in entity_types.most_common(10):
        percentage = count / total_entities * 100
        print(f"  {etype:20} {count:5} ({percentage:5.1f}%)")
    print()
    
    # 3. 关系类型分布
    print("3. 关系类型分布")
    print("-" * 70)
    relation_types = Counter()
    for ann in annotations.values():
        for r in ann.get('relations', []):
            relation_types[r.get('predicate', 'unknown')] += 1
    
    for rtype, count in relation_types.most_common():
        percentage = count / total_relations * 100 if total_relations > 0 else 0
        print(f"  {rtype:20} {count:5} ({percentage:5.1f}%)")
    print()
    
    # 4. 质量指标
    print("4. 质量指标")
    print("-" * 70)
    
    # 实体数量分布
    entity_counts = [len(a.get('entities', [])) for a in annotations.values()]
    relation_counts = [len(a.get('relations', [])) for a in annotations.values()]
    
    print(f"实体数量:")
    print(f"  最小: {min(entity_counts)}")
    print(f"  最大: {max(entity_counts)}")
    print(f"  中位数: {sorted(entity_counts)[len(entity_counts)//2]}")
    print()
    
    print(f"关系数量:")
    print(f"  最小: {min(relation_counts)}")
    print(f"  最大: {max(relation_counts)}")
    print(f"  中位数: {sorted(relation_counts)[len(relation_counts)//2]}")
    print()
    
    # 5. 问题文件
    print("5. 问题文件")
    print("-" * 70)
    
    # 无实体的文件
    no_entities = [fname for fname, ann in annotations.items() if len(ann.get('entities', [])) == 0]
    print(f"无实体文件: {len(no_entities)}")
    if no_entities:
        for fname in no_entities[:5]:
            print(f"  - {fname}")
        if len(no_entities) > 5:
            print(f"  ... 还有 {len(no_entities)-5} 个")
    print()
    
    # 无关系的文件
    no_relations = [fname for fname, ann in annotations.items() if len(ann.get('relations', [])) == 0]
    print(f"无关系文件: {len(no_relations)}")
    if no_relations:
        for fname in no_relations[:5]:
            entities_count = len(annotations[fname].get('entities', []))
            print(f"  - {fname} (有{entities_count}个实体)")
        if len(no_relations) > 5:
            print(f"  ... 还有 {len(no_relations)-5} 个")
    print()
    
    # 失败文件
    if failed_files:
        print(f"失败文件: {len(failed_files)}")
        for ann in failed_files[:5]:
            fname = [k for k, v in annotations.items() if v == ann][0]
            error = ann.get('error', 'unknown')
            print(f"  - {fname}: {error}")
        if len(failed_files) > 5:
            print(f"  ... 还有 {len(failed_files)-5} 个")
    print()
    
    # 6. 质量评分
    print("6. 质量评分")
    print("-" * 70)
    
    success_rate = len(success_files) / total_files * 100
    avg_entities = total_entities / total_files
    avg_relations = total_relations / total_files
    
    # 评分标准
    score = 0
    
    # 成功率 (40分)
    if success_rate >= 95:
        score += 40
    elif success_rate >= 90:
        score += 35
    elif success_rate >= 80:
        score += 30
    elif success_rate >= 70:
        score += 20
    else:
        score += 10
    
    # 实体数量 (30分)
    if avg_entities >= 30:
        score += 30
    elif avg_entities >= 25:
        score += 25
    elif avg_entities >= 20:
        score += 20
    elif avg_entities >= 15:
        score += 15
    else:
        score += 10
    
    # 关系数量 (30分)
    if avg_relations >= 20:
        score += 30
    elif avg_relations >= 15:
        score += 25
    elif avg_relations >= 10:
        score += 20
    elif avg_relations >= 5:
        score += 15
    else:
        score += 10
    
    print(f"成功率评分: {success_rate:.1f}% -> {40 if success_rate>=95 else 35 if success_rate>=90 else 30 if success_rate>=80 else 20 if success_rate>=70 else 10}/40")
    print(f"实体数量评分: {avg_entities:.1f}/文件 -> {30 if avg_entities>=30 else 25 if avg_entities>=25 else 20 if avg_entities>=20 else 15 if avg_entities>=15 else 10}/30")
    print(f"关系数量评分: {avg_relations:.1f}/文件 -> {30 if avg_relations>=20 else 25 if avg_relations>=15 else 20 if avg_relations>=10 else 15 if avg_relations>=5 else 10}/30")
    print()
    print(f"总分: {score}/100")
    print()
    
    # 评级
    if score >= 90:
        grade = "优秀 (A)"
    elif score >= 80:
        grade = "良好 (B)"
    elif score >= 70:
        grade = "中等 (C)"
    elif score >= 60:
        grade = "及格 (D)"
    else:
        grade = "不及格 (F)"
    
    print(f"质量评级: {grade}")
    print()
    
    # 7. 改进建议
    print("7. 改进建议")
    print("-" * 70)
    
    if success_rate < 95:
        print(f"⚠ 成功率({success_rate:.1f}%)低于目标(95%)，建议:")
        print("  - 检查失败文件的错误原因")
        print("  - 使用 retry_failed.py 重新处理失败文件")
    
    if avg_relations < 20:
        print(f"⚠ 平均关系数({avg_relations:.1f})低于目标(20)，建议:")
        print("  - 检查关系提取的Prompt是否足够明确")
        print("  - 增加max_tokens以容纳更多关系")
        print("  - 检查JSON修复器是否正确提取关系")
    
    if len(no_relations) > total_files * 0.2:
        print(f"⚠ 无关系文件过多({len(no_relations)}/{total_files})，建议:")
        print("  - 检查这些文件的文本内容")
        print("  - 优化关系提取的正则表达式")
    
    print()
    print("=" * 70)

if __name__ == "__main__":
    evaluate_quality()
