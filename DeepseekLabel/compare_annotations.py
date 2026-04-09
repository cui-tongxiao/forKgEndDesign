import json

# 读取两个标注文件
with open(r'D:\code\EndDesign\pythonProject2\experimentData\annotations.json', encoding='utf-8') as f:
    manual = json.load(f)

with open(r'D:\code\EndDesign\DeepseekLabel\annotations.json', encoding='utf-8') as f:
    deepseek = json.load(f)

# 统计手工标注
manual_entities = sum(len(a['entities']) for a in manual['annotations'].values())
manual_relations = sum(len(a['relations']) for a in manual['annotations'].values())

print("=" * 60)
print("标注数据对比")
print("=" * 60)
print("\n手工标注 (experimentData):")
print(f"  文件数: {len(manual['annotations'])}")
print(f"  实体数: {manual_entities}")
print(f"  关系数: {manual_relations}")
print(f"  平均实体/文件: {manual_entities/len(manual['annotations']):.1f}")

print("\nDeepSeek标注 (当前):")
print(f"  文件数: {len(deepseek['annotations'])}")
print(f"  实体数: {deepseek['stats']['total_entities']}")
print(f"  关系数: {deepseek['stats']['total_relations']}")
print(f"  平均实体/文件: {deepseek['stats']['total_entities']/len(deepseek['annotations']):.1f}")

print("\n" + "=" * 60)
print("结论:")
print("=" * 60)
if manual_entities > deepseek['stats']['total_entities']:
    print(f"⚠️  DeepSeek标注遗漏了 {manual_entities - deepseek['stats']['total_entities']} 个实体")
    print(f"⚠️  DeepSeek标注遗漏了 {manual_relations - deepseek['stats']['total_relations']} 个关系")
    print("\n建议: 需要优化提示词和参数，重新标注")
else:
    print("✓ DeepSeek标注质量良好")

# 查看示例文件对比
print("\n" + "=" * 60)
print("示例文件对比 (text1.txt):")
print("=" * 60)
if 'text1.txt' in manual['annotations']:
    manual_sample = manual['annotations']['text1.txt']
    print(f"\n手工标注:")
    print(f"  实体数: {len(manual_sample['entities'])}")
    print(f"  前5个实体: {[e['text'] for e in manual_sample['entities'][:5]]}")
    print(f"  关系数: {len(manual_sample['relations'])}")
