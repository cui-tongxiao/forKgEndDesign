# annotator.py
import asyncio
import aiohttp
import json
import random
from pathlib import Path
from typing import Dict, List, Optional
from loguru import logger
from tqdm import tqdm
import time
from datetime import datetime

from config import Config, ENTITY_TYPES, RELATION_TYPES
from models import Annotation, Entity, Relation
try:
    from enhanced_client_v2 import EnhancedDeepSeekClientV2 as DeepSeekClient
except ImportError:
    try:
        from enhanced_client import EnhancedDeepSeekClient as DeepSeekClient
    except ImportError:
        from client import DeepSeekClient

class BatchAnnotator:
    """批量标注器"""
    
    def __init__(self, api_key: str = None):
        self.client = DeepSeekClient(api_key)
        self.input_dir = Config.INPUT_DIR
        self.output_file = Config.OUTPUT_FILE
        self.max_concurrent = Config.MAX_CONCURRENT
        self.semaphore = asyncio.Semaphore(self.max_concurrent)
        
        # 统计信息
        self.stats = {
            'total_files': 0,
            'processed': 0,
            'failed': 0,
            'skipped': 0,
            'total_entities': 0,
            'total_relations': 0,
            'start_time': None,
            'end_time': None
        }
        
        # 确保输出目录存在
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 设置日志
        logger.add(Config.LOG_FILE, rotation="500 MB", level=Config.LOG_LEVEL)
        logger.info(f"标注器初始化完成，输入目录: {self.input_dir}")
        logger.info(f"输出文件: {self.output_file}")
        logger.info(f"最大并发数: {self.max_concurrent}")
    
    async def process_file(self, session: aiohttp.ClientSession, file_path: Path) -> Optional[Annotation]:
        """处理单个文件"""
        async with self.semaphore:
            try:
                # 读取文件
                text = file_path.read_text(encoding='utf-8').strip()
                if not text:
                    logger.warning(f"文件 {file_path.name} 为空")
                    self.stats['skipped'] += 1
                    return None
                
                logger.debug(f"开始处理文件: {file_path.name} (大小: {len(text)}字符)")
                
                # 调用API
                result = await self.client.annotate_text(session, text)
                
                if 'error' in result:
                    logger.error(f"文件 {file_path.name} 处理失败: {result['error']}")
                    self.stats['failed'] += 1
                    return Annotation(
                        file_name=file_path.name,
                        text=text[:500],
                        error=result['error']
                    )
                
                # 创建实体对象
                entities = []
                for e in result.get('entities', []):
                    try:
                        # 验证必需字段
                        if not isinstance(e, dict):
                            logger.debug(f"跳过非字典类型的实体: {type(e)}")
                            continue
                        
                        text = e.get('text', '').strip()
                        entity_type = e.get('type', '').strip()
                        
                        if not text or not entity_type:
                            logger.debug(f"跳过缺少必需字段的实体: text={text}, type={entity_type}")
                            continue
                        
                        entity = Entity(
                            text=text,
                            type=entity_type,
                            start=e.get('start', 0),
                            end=e.get('end', len(text)),
                            confidence=e.get('confidence', 0.9)
                        )
                        entities.append(entity)
                    except KeyError as ex:
                        logger.debug(f"实体缺少字段 {ex}: {e}")
                        continue
                    except Exception as ex:
                        logger.warning(f"实体创建异常: {ex}, 数据: {e}")
                        continue
                
                # 创建关系对象
                relations = []
                for r in result.get('relations', []):
                    try:
                        # 验证必需字段
                        if not isinstance(r, dict):
                            logger.debug(f"跳过非字典类型的关系: {type(r)}")
                            continue
                        
                        subject = r.get('subject', '').strip()
                        predicate = r.get('predicate', '').strip()
                        obj = r.get('object', '').strip()
                        
                        if not subject or not predicate or not obj:
                            logger.debug(f"跳过缺少必需字段的关系: subject={subject}, predicate={predicate}, object={obj}")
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
                    except KeyError as ex:
                        logger.debug(f"关系缺少字段 {ex}: {r}")
                        continue
                    except Exception as ex:
                        logger.warning(f"关系创建异常: {ex}, 数据: {r}")
                        continue
                
                # 创建标注对象
                annotation = Annotation(
                    file_name=file_path.name,
                    text=text,
                    entities=entities,
                    relations=relations
                )
                
                # 更新统计
                self.stats['processed'] += 1
                self.stats['total_entities'] += len(entities)
                self.stats['total_relations'] += len(relations)
                
                logger.info(f"成功 {file_path.name}: {len(entities)}实体, {len(relations)}关系")
                
                return annotation
                
            except asyncio.CancelledError:
                # 任务被取消（通常是超时或用户中断）
                logger.info(f"文件 {file_path.name} 处理被中断")
                self.stats['failed'] += 1
                raise  # 重新抛出，让上层处理
            except asyncio.TimeoutError:
                # 超时
                logger.error(f"文件 {file_path.name} 处理超时")
                self.stats['failed'] += 1
                return Annotation(
                    file_name=file_path.name,
                    text=text[:500] if 'text' in locals() else "",
                    error="处理超时"
                )
            except Exception as e:
                logger.error(f"处理文件 {file_path.name} 时发生未知错误: {e}")
                self.stats['failed'] += 1
                return Annotation(
                    file_name=file_path.name,
                    text=text[:500] if 'text' in locals() else "",
                    error=str(e)
                )
    
    async def process_all_files(self, resume: bool = True, test_mode: bool = False):
        """处理所有文件"""
        self.stats['start_time'] = time.time()
        
        # 获取所有txt文件
        all_files = sorted(list(self.input_dir.glob("*.txt")))
        
        # 过滤空文件和annotations.json
        txt_files = []
        for f in all_files:
            if f.name == 'annotations.json':
                continue
            try:
                file_size = f.stat().st_size
                if file_size > 0:
                    txt_files.append(f)
                else:
                    logger.debug(f"跳过空文件: {f.name}")
                    self.stats['skipped'] += 1
            except Exception as e:
                logger.error(f"检查文件 {f.name} 失败: {e}")
                self.stats['skipped'] += 1
        
        self.stats['total_files'] = len(txt_files)
        
        logger.info(f"找到 {len(txt_files)} 个有效txt文件")
        
        if not txt_files:
            logger.warning("没有找到有效的txt文件")
            return
        
        # 测试模式
        if test_mode:
            txt_files = txt_files[:1]
            logger.info(f"测试模式，只处理1个文件")
        
        # 加载已有标注
        existing_data = self._load_existing()
        existing_annotations = existing_data.get('annotations', {})
        
        # 决定要处理的文件
        files_to_process = []
        if resume:
            processed_files = set(existing_annotations.keys())
            files_to_process = [f for f in txt_files if f.name not in processed_files]
            logger.info(f"断点续传模式，跳过 {len(processed_files)} 个已处理文件")
        else:
            files_to_process = txt_files
            existing_annotations = {}
        
        logger.info(f"需要处理 {len(files_to_process)} 个文件")
        
        if not files_to_process:
            logger.info("所有文件都已处理，无需操作")
            self._print_stats()
            return
        
        # 分批处理，避免超时和限流
        batch_size = 3  # 每批3个文件
        all_new_annotations = {}
        
        connector = aiohttp.TCPConnector(
            limit=10,
            force_close=True,
            enable_cleanup_closed=True
        )
        timeout = aiohttp.ClientTimeout(total=330, connect=30, sock_read=300)  # 最大超时时间：5.5分钟
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            for i in range(0, len(files_to_process), batch_size):
                batch = files_to_process[i:i+batch_size]
                batch_num = i // batch_size + 1
                total_batches = (len(files_to_process) - 1) // batch_size + 1
                
                logger.info(f"处理第 {batch_num}/{total_batches} 批，共 {len(batch)} 个文件")
                
                tasks = []
                for file_path in batch:
                    task = asyncio.create_task(self.process_file(session, file_path))
                    tasks.append(task)
                
                # 等待所有任务完成
                new_annotations = {}
                completed = 0
                for task in asyncio.as_completed(tasks):
                    try:
                        annotation = await task
                        completed += 1
                        logger.info(f"批次进度: {completed}/{len(tasks)}")
                        if annotation:
                            new_annotations[annotation.file_name] = annotation
                    except asyncio.CancelledError:
                        completed += 1
                        logger.info(f"批次进度: {completed}/{len(tasks)} (任务被取消)")
                        # 不中断整个批次，继续处理其他任务
                        continue
                    except asyncio.TimeoutError:
                        completed += 1
                        logger.error(f"批次进度: {completed}/{len(tasks)} (任务超时)")
                        continue
                    except Exception as e:
                        completed += 1
                        logger.error(f"批次进度: {completed}/{len(tasks)} (任务异常: {e})")
                        continue
                
                # 合并当前批次结果 - 确保全部转换为字典
                for fname, ann in new_annotations.items():
                    if ann:
                        # 将Annotation对象转换为字典
                        if hasattr(ann, 'to_dict'):
                            all_new_annotations[fname] = ann.to_dict()
                        elif isinstance(ann, dict):
                            all_new_annotations[fname] = ann
                        else:
                            logger.warning(f"未知类型的标注对象: {type(ann)}")
                
                # 每批处理后保存 - 确保所有值都是字典
                temp_annotations = {**existing_annotations, **all_new_annotations}
                self._save(temp_annotations)
                logger.info(f"批次 {batch_num} 完成，已保存 {len(temp_annotations)} 个文件")
                
                # 批次间延迟
                if i + batch_size < len(files_to_process):
                    delay = random.uniform(3, 5)
                    logger.info(f"等待 {delay:.1f} 秒后继续...")
                    await asyncio.sleep(delay)
        
        # 合并所有结果
        all_annotations = {**existing_annotations}
        for fname, ann in all_new_annotations.items():
            all_annotations[fname] = ann.to_dict() if hasattr(ann, 'to_dict') else ann
        
        # 最终保存
        self._save(all_annotations)
        
        # 完成统计
        self.stats['end_time'] = time.time()
        self._print_stats()
        
        # 生成报告
        self._generate_report(all_annotations)
    
    def _load_existing(self) -> Dict:
        """加载已有标注"""
        if not self.output_file.exists():
            return {
                'metadata': self._create_metadata(),
                'annotations': {}
            }
        
        try:
            with open(self.output_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"加载已有标注: {len(data.get('annotations', {}))} 个文件")
            return data
        except Exception as e:
            logger.error(f"加载已有标注失败: {e}")
            return {
                'metadata': self._create_metadata(),
                'annotations': {}
            }
    
    def _save(self, annotations: Dict):
        """保存标注结果"""
        data = {
            'metadata': self._create_metadata(),
            'annotations': annotations,
            'stats': {
                'total_files': len(annotations),
                'total_entities': sum(len(a.get('entities', [])) for a in annotations.values()),
                'total_relations': sum(len(a.get('relations', [])) for a in annotations.values()),
                'last_updated': datetime.now().isoformat()
            }
        }
        
        # 保存主文件
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"结果已保存到: {self.output_file}")
    
    def _create_metadata(self) -> Dict:
        """创建元数据"""
        return {
            "dataset_name": "数据结构知识图谱数据集",
            "description": "数据结构课程相关知识标注数据",
            "created_date": datetime.now().strftime("%Y-%m-%d"),
            "annotator": "DeepSeek API",
            "version": "3.0",
            "entity_types": ENTITY_TYPES,
            "relation_types": {k: v['name_cn'] for k, v in RELATION_TYPES.items()}
        }
    
    def _generate_report(self, annotations: Dict):
        """生成统计报告"""
        report_file = self.output_file.parent / 'annotation_report.txt'
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("数据结构知识图谱标注报告\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"总文件数: {len(annotations)}\n")
            f.write(f"总实体数: {self.stats['total_entities']}\n")
            f.write(f"总关系数: {self.stats['total_relations']}\n\n")
            
            # 实体类型分布
            f.write("实体类型分布:\n")
            entity_types = {}
            for ann in annotations.values():
                for e in ann.get('entities', []):
                    entity_types[e['type']] = entity_types.get(e['type'], 0) + 1
            
            for etype, count in sorted(entity_types.items(), key=lambda x: x[1], reverse=True):
                f.write(f"  {etype}: {count}\n")
            
            f.write("\n关系类型分布:\n")
            relation_types = {}
            for ann in annotations.values():
                for r in ann.get('relations', []):
                    rel_name = RELATION_TYPES.get(r['predicate'], {}).get('name_cn', r['predicate'])
                    relation_types[rel_name] = relation_types.get(rel_name, 0) + 1
            
            for rtype, count in sorted(relation_types.items(), key=lambda x: x[1], reverse=True):
                f.write(f"  {rtype}: {count}\n")
        
        logger.info(f"报告已生成: {report_file}")
    
    def _print_stats(self):
        """打印统计信息"""
        elapsed = self.stats['end_time'] - self.stats['start_time'] if self.stats['end_time'] else 0
        
        logger.info("=" * 50)
        logger.info("处理统计")
        logger.info("=" * 50)
        logger.info(f"总文件数: {self.stats['total_files']}")
        logger.info(f"成功处理: {self.stats['processed']}")
        logger.info(f"处理失败: {self.stats['failed']}")
        logger.info(f"跳过文件: {self.stats['skipped']}")
        logger.info(f"总实体数: {self.stats['total_entities']}")
        logger.info(f"总关系数: {self.stats['total_relations']}")
        if self.stats['processed'] > 0:
            logger.info(f"平均实体/文件: {self.stats['total_entities']/self.stats['processed']:.1f}")
            logger.info(f"平均关系/文件: {self.stats['total_relations']/self.stats['processed']:.1f}")
        if elapsed > 0:
            logger.info(f"处理时间: {elapsed:.1f} 秒")
            logger.info(f"处理速度: {self.stats['processed']/elapsed:.1f} 文件/秒")
        logger.info("=" * 50)
