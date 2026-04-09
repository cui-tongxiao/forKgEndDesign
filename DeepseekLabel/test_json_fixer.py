"""测试JSON修复器对截断JSON的处理"""
from json_fixer import JSONFixer
from loguru import logger

# 配置日志
logger.remove()
logger.add(lambda msg: print(msg), level="DEBUG")

fixer = JSONFixer()

# 测试用例1: 截断的entities（从日志中提取的真实案例）
test_case_1 = """{
    "entities": [
        {"text": "数据结构", "type": "数据结构", "start": 0, "end": 4, "confidence": 0.95},
        {"text": "算法", "type": "算法", "start": 0, "end": 2, "confidence": 0.95},
        {"text":"""

print("=" * 60)
print("测试用例1: 截断的entities（最后一个对象不完整）")
print("=" * 60)
result1 = fixer.extract_and_fix_json(test_case_1)
print(f"结果: {len(result1.get('entities', []))} 个实体, {len(result1.get('relations', []))} 个关系")
print(f"实体: {result1.get('entities', [])}")
print()

# 测试用例2: 截断的entities（缺少闭合括号）
test_case_2 = """{
    "entities": [
        {"text": "图结构", "type": "图结构", "start": 4, "end": 7, "confidence": 0.95},
        {"text": "最短路问题", "type": "核心概念", "start": 0, "end": 5, "confidence": 0.9},
        {"text"""

print("=" * 60)
print("测试用例2: 截断的entities（缺少闭合括号）")
print("=" * 60)
result2 = fixer.extract_and_fix_json(test_case_2)
print(f"结果: {len(result2.get('entities', []))} 个实体, {len(result2.get('relations', []))} 个关系")
print(f"实体: {result2.get('entities', [])}")
print()

# 测试用例3: 完整的JSON（确保不会破坏正常情况）
test_case_3 = """{
    "entities": [
        {"text": "线性表", "type": "数据结构", "start": 0, "end": 3, "confidence": 0.95},
        {"text": "栈", "type": "数据结构", "start": 0, "end": 1, "confidence": 0.95}
    ],
    "relations": [
        {"subject": "线性表", "predicate": "包含", "object": "栈", "confidence": 0.9}
    ]
}"""

print("=" * 60)
print("测试用例3: 完整的JSON（正常情况）")
print("=" * 60)
result3 = fixer.extract_and_fix_json(test_case_3)
print(f"结果: {len(result3.get('entities', []))} 个实体, {len(result3.get('relations', []))} 个关系")
print(f"实体: {result3.get('entities', [])}")
print(f"关系: {result3.get('relations', [])}")
print()

# 测试用例4: 截断的relations
test_case_4 = """{
    "entities": [
        {"text": "线性表", "type": "数据结构", "start": 0, "end": 3, "confidence": 0.95}
    ],
    "relations": [
        {"subject": "线性表", "predicate": "包含", "object": "栈", "confidence": 0.9},
        {"subject": "栈", "predicate":"""

print("=" * 60)
print("测试用例4: 截断的relations")
print("=" * 60)
result4 = fixer.extract_and_fix_json(test_case_4)
print(f"结果: {len(result4.get('entities', []))} 个实体, {len(result4.get('relations', []))} 个关系")
print(f"实体: {result4.get('entities', [])}")
print(f"关系: {result4.get('relations', [])}")
