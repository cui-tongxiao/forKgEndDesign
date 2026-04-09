"""测试warning修复效果"""
import asyncio
import aiohttp
from pathlib import Path
from loguru import logger
from annotator import BatchAnnotator

# 配置日志显示所有级别
logger.remove()
logger.add(
    lambda msg: print(msg),
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="DEBUG"
)

async def test_entity_validation():
    """测试实体验证逻辑"""
    print("\n" + "="*60)
    print("测试1: 实体数据验证")
    print("="*60)
    
    from models import Entity
    
    test_cases = [
        # 正常数据
        {"text": "数据结构", "type": "核心概念", "start": 0, "end": 4},
        # 缺少type
        {"text": "算法"},
        # 空text
        {"text": "", "type": "核心概念"},
        # 非字典类型
        "invalid_data",
        # None值
        {"text": None, "type": "核心概念"},
    ]
    
    entities = []
    for i, e in enumerate(test_cases):
        try:
            if not isinstance(e, dict):
                logger.debug(f"测试{i+1}: 跳过非字典类型的实体: {type(e)}")
                continue
            
            text = e.get('text', '').strip()
            entity_type = e.get('type', '').strip()
            
            if not text or not entity_type:
                logger.debug(f"测试{i+1}: 跳过缺少必需字段的实体: text={text}, type={entity_type}")
                continue
            
            entity = Entity(
                text=text,
                type=entity_type,
                start=e.get('start', 0),
                end=e.get('end', len(text)),
                confidence=e.get('confidence', 0.9)
            )
            entities.append(entity)
            logger.info(f"测试{i+1}: 成功创建实体: {text}")
        except Exception as ex:
            logger.warning(f"测试{i+1}: 实体创建异常: {ex}")
    
    print(f"\n结果: 成功创建 {len(entities)}/5 个实体")

async def test_relation_validation():
    """测试关系验证逻辑"""
    print("\n" + "="*60)
    print("测试2: 关系数据验证")
    print("="*60)
    
    from models import Relation
    
    test_cases = [
        # 正常数据
        {"subject": "数据结构", "predicate": "包含", "object": "算法"},
        # 缺少predicate
        {"subject": "数据结构", "object": "算法"},
        # 空subject
        {"subject": "", "predicate": "包含", "object": "算法"},
        # 非字典类型
        ["数据结构", "包含", "算法"],
        # None值
        {"subject": "数据结构", "predicate": None, "object": "算法"},
    ]
    
    relations = []
    for i, r in enumerate(test_cases):
        try:
            if not isinstance(r, dict):
                logger.debug(f"测试{i+1}: 跳过非字典类型的关系: {type(r)}")
                continue
            
            subject = r.get('subject', '').strip()
            predicate = r.get('predicate', '').strip()
            obj = r.get('object', '').strip()
            
            if not subject or not predicate or not obj:
                logger.debug(f"测试{i+1}: 跳过缺少必需字段的关系: subject={subject}, predicate={predicate}, object={obj}")
                continue
            
            relation = Relation(
                subject=subject,
                predicate=predicate,
                object=obj,
                subject_entity=r.get('subject_entity', subject),
                object_entity=r.get('object_entity', obj),
                confidence=r.get('confidence', 0.9)
            )
            relations.append(relation)
            logger.info(f"测试{i+1}: 成功创建关系: {subject} -> {predicate} -> {obj}")
        except Exception as ex:
            logger.warning(f"测试{i+1}: 关系创建异常: {ex}")
    
    print(f"\n结果: 成功创建 {len(relations)}/5 个关系")

async def test_exception_handling():
    """测试异常处理"""
    print("\n" + "="*60)
    print("测试3: 异常处理")
    print("="*60)
    
    async def mock_task(task_id, should_fail=False, fail_type='normal'):
        """模拟任务"""
        await asyncio.sleep(0.1)
        if should_fail:
            if fail_type == 'cancel':
                raise asyncio.CancelledError()
            elif fail_type == 'timeout':
                raise asyncio.TimeoutError()
            else:
                raise Exception(f"任务{task_id}失败")
        return f"任务{task_id}成功"
    
    tasks = [
        asyncio.create_task(mock_task(1)),
        asyncio.create_task(mock_task(2, True, 'cancel')),
        asyncio.create_task(mock_task(3)),
        asyncio.create_task(mock_task(4, True, 'timeout')),
        asyncio.create_task(mock_task(5, True, 'normal')),
    ]
    
    results = []
    completed = 0
    for task in asyncio.as_completed(tasks):
        try:
            result = await task
            completed += 1
            logger.info(f"进度: {completed}/5 - {result}")
            results.append(result)
        except asyncio.CancelledError:
            completed += 1
            logger.info(f"进度: {completed}/5 (任务被取消)")
            continue
        except asyncio.TimeoutError:
            completed += 1
            logger.error(f"进度: {completed}/5 (任务超时)")
            continue
        except Exception as e:
            completed += 1
            logger.error(f"进度: {completed}/5 (任务异常: {e})")
            continue
    
    print(f"\n结果: 成功完成 {len(results)}/5 个任务")

async def test_file_processing():
    """测试文件处理（如果有测试文件）"""
    print("\n" + "="*60)
    print("测试4: 文件处理（测试模式）")
    print("="*60)
    
    annotator = BatchAnnotator()
    
    # 检查是否有文件可以处理
    txt_files = list(annotator.input_dir.glob("*.txt"))
    if not txt_files:
        print("没有找到txt文件，跳过此测试")
        return
    
    print(f"找到 {len(txt_files)} 个文件，测试模式只处理1个")
    
    try:
        await annotator.process_all_files(resume=True, test_mode=True)
        print("\n文件处理测试完成")
    except Exception as e:
        logger.error(f"文件处理测试失败: {e}")

async def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("Warning修复效果测试")
    print("="*60)
    
    await test_entity_validation()
    await test_relation_validation()
    await test_exception_handling()
    await test_file_processing()
    
    print("\n" + "="*60)
    print("所有测试完成")
    print("="*60)
    print("\n检查点:")
    print("[OK] DEBUG级别日志应该显示数据验证的跳过信息")
    print("[OK] INFO级别日志应该显示正常的进度和取消信息")
    print("[OK] WARNING级别日志应该只显示真正的异常")
    print("[OK] ERROR级别日志应该显示超时和失败")

if __name__ == "__main__":
    asyncio.run(main())
