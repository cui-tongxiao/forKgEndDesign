"""
知识图谱构建系统评估脚本
计算实体识别、关系抽取的准确率、召回率、F1值
"""

import json
import os
from typing import List, Dict

class Evaluator:
    """评估器类"""
    
    def __init__(self, ground_truth_path: str):
        """初始化评估器"""
        with open(ground_truth_path, 'r', encoding='utf-8') as f:
            self.ground_truth = json.load(f)
    
    def evaluate_entities(self, predicted_entities: List[Dict], 
                         ground_truth_entities: List[Dict],
                         match_type: str = 'exact') -> Dict:
        """评估实体识别"""
        if match_type == 'exact':
            # 精确匹配：文本和类型都要匹配
            pred_set = {(e['text'], e.get('entity_type', e.get('type', ''))) for e in predicted_entities}
            true_set = {(e['text'], e.get('entity_type', e.get('type', ''))) for e in ground_truth_entities}
        else:
            # 部分匹配：只要文本匹配即可
            pred_set = {e['text'] for e in predicted_entities}
            true_set = {e['text'] for e in ground_truth_entities}
        
        tp = len(pred_set & true_set)  # 正确识别
        fp = len(pred_set - true_set)  # 误报
        fn = len(true_set - pred_set)  # 漏报
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'tp': tp,
            'fp': fp,
            'fn': fn,
            'predicted_count': len(pred_set),
            'ground_truth_count': len(true_set),
            'fp_items': list(pred_set - true_set),
            'fn_items': list(true_set - pred_set)
        }
    
    def evaluate_relations(self, predicted_relations: List[Dict],
                          ground_truth_relations: List[Dict]) -> Dict:
        """评估关系抽取"""
        pred_set = {(r['subject'], r['predicate'], r['object']) 
                   for r in predicted_relations}
        true_set = {(r['subject'], r['predicate'], r['object']) 
                   for r in ground_truth_relations}
        
        tp = len(pred_set & true_set)
        fp = len(pred_set - true_set)
        fn = len(true_set - pred_set)
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'tp': tp,
            'fp': fp,
            'fn': fn,
            'predicted_count': len(pred_set),
            'ground_truth_count': len(true_set),
            'fp_items': list(pred_set - true_set),
            'fn_items': list(true_set - pred_set)
        }
    
    def evaluate_by_type(self, predicted_entities: List[Dict],
                        ground_truth_entities: List[Dict]) -> Dict:
        """按实体类型评估"""
        pred_by_type = {}
        true_by_type = {}
        
        for e in predicted_entities:
            entity_type = e.get('entity_type', e.get('type', 'unknown'))
            if entity_type not in pred_by_type:
                pred_by_type[entity_type] = []
            pred_by_type[entity_type].append(e)
        
        for e in ground_truth_entities:
            entity_type = e.get('entity_type', e.get('type', 'unknown'))
            if entity_type not in true_by_type:
                true_by_type[entity_type] = []
            true_by_type[entity_type].append(e)
        
        results = {}
        all_types = set(pred_by_type.keys()) | set(true_by_type.keys())
        
        for entity_type in all_types:
            pred = pred_by_type.get(entity_type, [])
            true = true_by_type.get(entity_type, [])
            results[entity_type] = self.evaluate_entities(pred, true)
        
        return results
    
    def evaluate_sample(self, sample_id: str, predicted_result: Dict) -> Dict:
        """评估单个样本"""
        ground_truth_sample = None
        for sample in self.ground_truth['samples']:
            if sample['id'] == sample_id:
                ground_truth_sample = sample
                break
        
        if not ground_truth_sample:
            raise ValueError(f"找不到样本 {sample_id} 的标注数据")
        
        entity_exact = self.evaluate_entities(
            predicted_result.get('entities', []),
            ground_truth_sample['entities'],
            match_type='exact'
        )
        
        entity_partial = self.evaluate_entities(
            predicted_result.get('entities', []),
            ground_truth_sample['entities'],
            match_type='partial'
        )
        
        relation_result = self.evaluate_relations(
            predicted_result.get('relations', []),
            ground_truth_sample.get('relations', [])
        )
        
        entity_by_type = self.evaluate_by_type(
            predicted_result.get('entities', []),
            ground_truth_sample['entities']
        )
        
        return {
            'sample_id': sample_id,
            'entity_exact_match': entity_exact,
            'entity_partial_match': entity_partial,
            'relation': relation_result,
            'entity_by_type': entity_by_type
        }
    
    def evaluate_all(self, predicted_results: Dict) -> Dict:
        """评估所有样本"""
        all_results = []
        
        for sample in self.ground_truth['samples']:
            sample_id = sample['id']
            if sample_id in predicted_results:
                result = self.evaluate_sample(sample_id, predicted_results[sample_id])
                all_results.append(result)
        
        avg_entity_exact = self._average_metrics([r['entity_exact_match'] for r in all_results])
        avg_entity_partial = self._average_metrics([r['entity_partial_match'] for r in all_results])
        avg_relation = self._average_metrics([r['relation'] for r in all_results])
        
        return {
            'sample_count': len(all_results),
            'average_entity_exact_match': avg_entity_exact,
            'average_entity_partial_match': avg_entity_partial,
            'average_relation': avg_relation,
            'detailed_results': all_results
        }
    
    def _average_metrics(self, metrics_list: List[Dict]) -> Dict:
        """计算平均指标"""
        if not metrics_list:
            return {}
        
        avg = {
            'precision': sum(m['precision'] for m in metrics_list) / len(metrics_list),
            'recall': sum(m['recall'] for m in metrics_list) / len(metrics_list),
            'f1': sum(m['f1'] for m in metrics_list) / len(metrics_list),
            'tp': sum(m['tp'] for m in metrics_list),
            'fp': sum(m['fp'] for m in metrics_list),
            'fn': sum(m['fn'] for m in metrics_list)
        }
        
        return avg
    
    def print_results(self, results: Dict):
        """打印评估结果"""
        print("\n" + "="*60)
        print("知识图谱构建系统评估结果")
        print("="*60)
        
        print(f"\n样本数量: {results['sample_count']}")
        
        print("\n【实体识别 - 精确匹配】")
        self._print_metrics(results['average_entity_exact_match'])
        
        print("\n【实体识别 - 部分匹配】")
        self._print_metrics(results['average_entity_partial_match'])
        
        print("\n【关系抽取】")
        self._print_metrics(results['average_relation'])
        
        print("\n" + "="*60)
    
    def _print_metrics(self, metrics: Dict):
        """打印指标"""
        print(f"  准确率 (Precision): {metrics['precision']:.2%}")
        print(f"  召回率 (Recall):    {metrics['recall']:.2%}")
        print(f"  F1值 (F1-Score):    {metrics['f1']:.2%}")
        print(f"  TP: {metrics['tp']}, FP: {metrics['fp']}, FN: {metrics['fn']}")


def run_evaluation(experiment_name: str = 'baseline_experiment'):
    """运行评估"""
    from config import BASE_DIR
    from 08_advanced_ner_re import process_text_file, TextProcessor, EntityRecognizer, RelationExtractor, CodeRecognizer
    from experiment_manager import ExperimentResultManager
    
    ground_truth_path = os.path.join(BASE_DIR, 'data', 'evaluation', 'ground_truth.json')
    
    if not os.path.exists(ground_truth_path):
        print(f"错误：找不到标注数据文件 {ground_truth_path}")
        print("请先创建标注数据文件，参考 EVALUATION_GUIDE.md")
        return
    
    evaluator = Evaluator(ground_truth_path)
    result_manager = ExperimentResultManager()
    
    processor = TextProcessor()
    entity_recognizer = EntityRecognizer()
    relation_extractor = RelationExtractor()
    code_recognizer = CodeRecognizer()
    
    predicted_results = {}
    
    print("开始处理测试样本...")
    for sample in evaluator.ground_truth['samples']:
        sample_id = sample['id']
        text = sample['text']
        
        temp_file = os.path.join(BASE_DIR, 'temp_eval.txt')
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(text)
        
        result = process_text_file(temp_file, processor, entity_recognizer, 
                                   relation_extractor, code_recognizer)
        
        predicted_results[sample_id] = {
            'entities': result['entities'],
            'relations': result['triples']
        }
        
        os.remove(temp_file)
        print(f"  已处理样本: {sample_id}")
    
    results = evaluator.evaluate_all(predicted_results)
    evaluator.print_results(results)
    
    # 保存结果到多个位置
    # 1. 保存到output/json（兼容旧版）
    output_path = os.path.join(BASE_DIR, 'output', 'json', 'evaluation_results.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n评估结果已保存到: {output_path}")
    
    # 2. 保存到output/evaluation（新版）
    result_manager.save_experiment_result(experiment_name, results)
    result_manager.generate_markdown_report(results)
    result_manager.save_detailed_results(experiment_name, results.get('detailed_results', []))
    
    return results


if __name__ == '__main__':
    import sys
    
    # 支持命令行参数指定实验名称
    experiment_name = sys.argv[1] if len(sys.argv) > 1 else 'baseline_experiment'
    
    print(f"开始运行实验: {experiment_name}")
    run_evaluation(experiment_name)
