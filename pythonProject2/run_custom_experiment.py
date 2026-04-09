"""
自定义实验评估系统
支持从experimentData文件夹读取文本文件和标注数据，运行评估
"""

import json
import os
from typing import Dict, List
from datetime import datetime


class CustomExperimentEvaluator:
    """自定义实验评估器"""
    
    def __init__(self, experiment_dir: str = 'experimentData'):
        """
        初始化评估器
        
        Args:
            experiment_dir: 实验数据目录
        """
        self.experiment_dir = experiment_dir
        self.annotations_file = os.path.join(experiment_dir, 'annotations.json')
        self.output_dir = os.path.join('output', 'experiments')
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 加载标注数据
        self.load_annotations()
    
    def load_annotations(self):
        """加载标注数据"""
        if not os.path.exists(self.annotations_file):
            raise FileNotFoundError(
                f"找不到标注文件: {self.annotations_file}\n"
                f"请创建标注文件，参考 annotations.json 模板"
            )
        
        with open(self.annotations_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.metadata = data.get('metadata', {})
        self.annotations = data.get('annotations', {})
        
        print(f"已加载标注数据: {len(self.annotations)} 个文件")
    
    def get_text_files(self) -> List[str]:
        """获取所有文本文件"""
        text_files = []
        for filename in os.listdir(self.experiment_dir):
            if filename.endswith('.txt'):
                text_files.append(filename)
        return sorted(text_files)
    
    def process_text_file(self, filename: str) -> Dict:
        """
        处理单个文本文件
        
        Args:
            filename: 文件名
            
        Returns:
            处理结果
        """
        from config import BASE_DIR
        import importlib
        advanced_ner_re = importlib.import_module('08_advanced_ner_re')
        process_text_file = advanced_ner_re.process_text_file
        TextProcessor = advanced_ner_re.TextProcessor
        EntityRecognizer = advanced_ner_re.EntityRecognizer
        RelationExtractor = advanced_ner_re.RelationExtractor
        CodeRecognizer = advanced_ner_re.CodeRecognizer
        
        filepath = os.path.join(self.experiment_dir, filename)
        
        # 初始化处理器
        processor = TextProcessor()
        entity_recognizer = EntityRecognizer()
        relation_extractor = RelationExtractor()
        code_recognizer = CodeRecognizer()
        
        # 处理文本
        result = process_text_file(
            filepath, processor, entity_recognizer, 
            relation_extractor, code_recognizer
        )
        
        return {
            'filename': filename,
            'entities': result['entities'],
            'relations': result['triples']
        }
    
    def evaluate_entities(self, predicted: List[Dict], ground_truth: List[Dict],
                         match_type: str = 'exact') -> Dict:
        """评估实体识别"""
        if match_type == 'exact':
            pred_set = {(e['text'], e.get('entity_type', e.get('type', ''))) 
                       for e in predicted}
            true_set = {(e['text'], e.get('type', '')) 
                       for e in ground_truth}
        else:
            pred_set = {e['text'] for e in predicted}
            true_set = {e['text'] for e in ground_truth}
        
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
            'fp_items': list(pred_set - true_set),
            'fn_items': list(true_set - pred_set)
        }
    
    def evaluate_relations(self, predicted: List[Dict], ground_truth: List[Dict]) -> Dict:
        """评估关系抽取"""
        pred_set = {(r['subject'], r['predicate'], r['object']) 
                   for r in predicted}
        true_set = {(r['subject'], r['predicate'], r['object']) 
                   for r in ground_truth}
        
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
            'fp_items': list(pred_set - true_set),
            'fn_items': list(true_set - pred_set)
        }
    
    def run_experiment(self, experiment_name: str = None) -> Dict:
        """
        运行完整实验
        
        Args:
            experiment_name: 实验名称
            
        Returns:
            实验结果
        """
        if experiment_name is None:
            experiment_name = f"experiment_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        print(f"\n{'='*60}")
        print(f"开始运行实验: {experiment_name}")
        print(f"{'='*60}\n")
        
        # 获取所有文本文件
        text_files = self.get_text_files()
        print(f"找到 {len(text_files)} 个文本文件")
        
        # 处理每个文件
        all_results = []
        predicted_results = {}
        
        for i, filename in enumerate(text_files, 1):
            print(f"\n[{i}/{len(text_files)}] 处理文件: {filename}")
            
            # 检查是否有标注
            if filename not in self.annotations:
                print(f"  [WARN] 没有找到 {filename} 的标注数据，跳过")
                continue
            
            # 处理文本
            predicted = self.process_text_file(filename)
            predicted_results[filename] = predicted
            
            # 获取标注数据
            ground_truth = self.annotations[filename]
            
            # 评估
            entity_exact = self.evaluate_entities(
                predicted['entities'], 
                ground_truth['entities'],
                match_type='exact'
            )
            
            entity_partial = self.evaluate_entities(
                predicted['entities'], 
                ground_truth['entities'],
                match_type='partial'
            )
            
            relation_result = self.evaluate_relations(
                predicted['relations'],
                ground_truth.get('relations', [])
            )
            
            result = {
                'filename': filename,
                'entity_exact_match': entity_exact,
                'entity_partial_match': entity_partial,
                'relation': relation_result,
                'predicted_entities': predicted['entities'],
                'predicted_relations': predicted['relations'],
                'ground_truth_entities': ground_truth['entities'],
                'ground_truth_relations': ground_truth.get('relations', [])
            }
            
            all_results.append(result)
            
            # 打印单个文件结果
            print(f"  实体识别: P={entity_exact['precision']:.2%}, "
                  f"R={entity_exact['recall']:.2%}, F1={entity_exact['f1']:.2%}")
            print(f"  关系抽取: P={relation_result['precision']:.2%}, "
                  f"R={relation_result['recall']:.2%}, F1={relation_result['f1']:.2%}")
        
        # 计算平均指标
        avg_entity_exact = self._average_metrics(
            [r['entity_exact_match'] for r in all_results]
        )
        avg_entity_partial = self._average_metrics(
            [r['entity_partial_match'] for r in all_results]
        )
        avg_relation = self._average_metrics(
            [r['relation'] for r in all_results]
        )
        
        # 汇总结果
        summary = {
            'experiment_name': experiment_name,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'metadata': self.metadata,
            'file_count': len(all_results),
            'average_entity_exact_match': avg_entity_exact,
            'average_entity_partial_match': avg_entity_partial,
            'average_relation': avg_relation,
            'detailed_results': all_results
        }
        
        # 打印总体结果
        self.print_summary(summary)
        
        # 保存结果
        self.save_results(experiment_name, summary, predicted_results)
        
        return summary
    
    def _average_metrics(self, metrics_list: List[Dict]) -> Dict:
        """计算平均指标"""
        if not metrics_list:
            return {}
        
        return {
            'precision': sum(m['precision'] for m in metrics_list) / len(metrics_list),
            'recall': sum(m['recall'] for m in metrics_list) / len(metrics_list),
            'f1': sum(m['f1'] for m in metrics_list) / len(metrics_list),
            'tp': sum(m['tp'] for m in metrics_list),
            'fp': sum(m['fp'] for m in metrics_list),
            'fn': sum(m['fn'] for m in metrics_list)
        }
    
    def print_summary(self, summary: Dict):
        """打印实验总结"""
        print(f"\n{'='*60}")
        print("实验结果总结")
        print(f"{'='*60}")
        
        print(f"\n实验名称: {summary['experiment_name']}")
        print(f"实验时间: {summary['timestamp']}")
        print(f"文件数量: {summary['file_count']}")
        
        print("\n【实体识别 - 精确匹配】")
        self._print_metrics(summary['average_entity_exact_match'])
        
        print("\n【实体识别 - 部分匹配】")
        self._print_metrics(summary['average_entity_partial_match'])
        
        print("\n【关系抽取】")
        self._print_metrics(summary['average_relation'])
        
        print(f"\n{'='*60}\n")
    
    def _print_metrics(self, metrics: Dict):
        """打印指标"""
        if not metrics:
            print("  无数据")
            return
        
        print(f"  准确率 (Precision): {metrics['precision']:.2%}")
        print(f"  召回率 (Recall):    {metrics['recall']:.2%}")
        print(f"  F1值 (F1-Score):    {metrics['f1']:.2%}")
        print(f"  TP: {metrics['tp']}, FP: {metrics['fp']}, FN: {metrics['fn']}")
    
    def save_results(self, experiment_name: str, summary: Dict, 
                    predicted_results: Dict):
        """保存实验结果"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 1. 保存总结结果
        summary_file = os.path.join(
            self.output_dir, 
            f"{experiment_name}_summary_{timestamp}.json"
        )
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print(f"总结结果已保存到: {summary_file}")
        
        # 2. 保存预测结果
        predicted_file = os.path.join(
            self.output_dir,
            f"{experiment_name}_predicted_{timestamp}.json"
        )
        with open(predicted_file, 'w', encoding='utf-8') as f:
            json.dump(predicted_results, f, ensure_ascii=False, indent=2)
        print(f"预测结果已保存到: {predicted_file}")
        
        # 3. 保存详细对比
        comparison_file = os.path.join(
            self.output_dir,
            f"{experiment_name}_comparison_{timestamp}.json"
        )
        comparison_data = self._generate_comparison(summary['detailed_results'])
        with open(comparison_file, 'w', encoding='utf-8') as f:
            json.dump(comparison_data, f, ensure_ascii=False, indent=2)
        print(f"详细对比已保存到: {comparison_file}")
        
        # 4. 生成Markdown报告
        report_file = os.path.join(
            self.output_dir,
            f"{experiment_name}_report_{timestamp}.md"
        )
        report = self._generate_markdown_report(summary)
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"Markdown报告已保存到: {report_file}")
    
    def _generate_comparison(self, detailed_results: List[Dict]) -> Dict:
        """生成详细对比数据"""
        comparison = {}
        
        for result in detailed_results:
            filename = result['filename']
            comparison[filename] = {
                'predicted_entities': result['predicted_entities'],
                'ground_truth_entities': result['ground_truth_entities'],
                'predicted_relations': result['predicted_relations'],
                'ground_truth_relations': result['ground_truth_relations'],
                'entity_fp': result['entity_exact_match']['fp_items'],
                'entity_fn': result['entity_exact_match']['fn_items'],
                'relation_fp': result['relation']['fp_items'],
                'relation_fn': result['relation']['fn_items']
            }
        
        return comparison
    
    def _generate_markdown_report(self, summary: Dict) -> str:
        """生成Markdown报告"""
        lines = []
        lines.append(f"# 实验评估报告\n")
        lines.append(f"**实验名称**: {summary['experiment_name']}\n")
        lines.append(f"**实验时间**: {summary['timestamp']}\n")
        lines.append(f"**文件数量**: {summary['file_count']}\n")
        
        lines.append("\n## 一、总体结果\n")
        lines.append("\n### 1.1 实体识别（精确匹配）\n")
        lines.append(self._format_metrics_table(summary['average_entity_exact_match']))
        
        lines.append("\n### 1.2 实体识别（部分匹配）\n")
        lines.append(self._format_metrics_table(summary['average_entity_partial_match']))
        
        lines.append("\n### 1.3 关系抽取\n")
        lines.append(self._format_metrics_table(summary['average_relation']))
        
        lines.append("\n## 二、各文件详细结果\n")
        lines.append("\n| 文件名 | 实体P | 实体R | 实体F1 | 关系P | 关系R | 关系F1 |\n")
        lines.append("|--------|-------|-------|--------|-------|-------|--------|\n")
        
        for result in summary['detailed_results']:
            e = result['entity_exact_match']
            r = result['relation']
            lines.append(
                f"| {result['filename']} | "
                f"{e['precision']:.2%} | {e['recall']:.2%} | {e['f1']:.2%} | "
                f"{r['precision']:.2%} | {r['recall']:.2%} | {r['f1']:.2%} |\n"
            )
        
        return ''.join(lines)
    
    def _format_metrics_table(self, metrics: Dict) -> str:
        """格式化指标表格"""
        if not metrics:
            return "无数据\n"
        
        lines = []
        lines.append("| 指标 | 数值 |\n")
        lines.append("|------|------|\n")
        lines.append(f"| 准确率 | {metrics['precision']:.2%} |\n")
        lines.append(f"| 召回率 | {metrics['recall']:.2%} |\n")
        lines.append(f"| F1值 | {metrics['f1']:.2%} |\n")
        lines.append(f"| TP | {metrics['tp']} |\n")
        lines.append(f"| FP | {metrics['fp']} |\n")
        lines.append(f"| FN | {metrics['fn']} |\n")
        
        return ''.join(lines)


def main():
    """主函数"""
    import sys
    
    # 获取实验名称
    experiment_name = sys.argv[1] if len(sys.argv) > 1 else None
    
    # 创建评估器
    evaluator = CustomExperimentEvaluator(experiment_dir='experimentData')
    
    # 运行实验
    results = evaluator.run_experiment(experiment_name)
    
    print("\n[OK] 实验完成！")
    print(f"   实体识别F1: {results['average_entity_exact_match']['f1']:.2%}")
    print(f"   关系抽取F1: {results['average_relation']['f1']:.2%}")


if __name__ == '__main__':
    main()
