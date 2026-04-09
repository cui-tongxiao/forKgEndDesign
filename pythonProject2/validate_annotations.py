import json

# 读取并验证annotations.json
with open('experimentData/annotations.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("=" * 60)
print("JSON格式验证成功！")
print("=" * 60)
print(f"版本: {data['metadata']['version']}")
print(f"数据集名称: {data['metadata']['dataset_name']}")
print(f"关系类型数: {data['metadata']['relation_types']}")
print(f"文本文件数: {len(data['annotations'])}")
print()

# 统计每个文件的实体和关系数
total_entities = 0
total_relations = 0

print("各文件标注统计:")
print("-" * 60)
for filename, content in data['annotations'].items():
    entity_count = len(content['entities'])
    relation_count = len(content['relations'])
    total_entities += entity_count
    total_relations += relation_count
    print(f"{filename:15s} - 实体: {entity_count:3d}, 关系: {relation_count:3d}")

print("-" * 60)
print(f"{'总计':15s} - 实体: {total_entities:3d}, 关系: {total_relations:3d}")
print("=" * 60)

# 验证关系类型
relation_types = set()
for filename, content in data['annotations'].items():
    for rel in content['relations']:
        relation_types.add(rel['predicate'])

print(f"\n使用的关系类型数: {len(relation_types)}")
print("关系类型列表:")
for rt in sorted(relation_types):
    print(f"  - {rt}")

print("\n✓ 标注数据验证完成，准备运行实验！")
