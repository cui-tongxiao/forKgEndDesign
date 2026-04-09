"""
实验结果管理器
用于保存和管理评估实验的结果
"""

import json
import os
from datetime import datetime
from typing import Dict, List


class ExperimentResultManager:
    """实验结果管理器"""
    
    def __init__(self, output_dir: str = 'output/evaluation'):
        """初始化结果管理器"""
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def save_experiment_result(self, experiment_name: str, results: Dict, 
                               config: Dict = None):
        """
        保存实验结果
        
        Args:
            experiment_name: 实验名称
            results: 评估结果
            config: 实验配置
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{experiment_name}_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)
        
        output_data = {
            'experiment_name': experiment_name,
            'timestamp': timestamp,
            'config': config or {},
            'results': results
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"实验结果已保存到: {filepath}")
        return filepath
    
    def save_detailed_results(self, experiment_name: str, 
                             detailed_results: List[Dict]):
        """保存详细结果（包含误报和漏报）"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{experiment_name}_detailed_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(detailed_results, f, ensure_ascii=False, indent=2)
        
        print(f"详细结果已保存到: {filepath}")
        return filepath
    
    def save_comparison_report(self, experiments: List[Dict]):
        """保存对比实验报告"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"comparison_report_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(experiments, f, ensure_ascii=False, indent=2)
        
        print(f"对比报告已保存到: {filepath}")
        return filepath
    
    def generate_markdown_report(self, results: Dict, output_file: str = None):
        """生成Markdown格式的评估报告"""
        if output_file is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = os.path.join(self.output_dir, 
                                      f"report_{timestamp}.md")
        
        report = self._format_markdown_report(results)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"Markdown报告已保存到: {output_file}")
        return output_file
    
    def _format_markdown_report(self, results: Dict) -> str:
        """格式化Markdown报告"""
        report = []
        report.append("# 知识图谱构建系统评估报告\n")
        report.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report.append(f"**样本数量**: {results.get('sample_count', 0)}\n")
        
        # 实体识别结果
        report.append("\n## 一、实体识别评估\n")
        report.append("\n### 1.1 精确匹配\n")
        entity_exact = results.get('average_entity_exact_match', {})
        report.append(self._format_metrics_table(entity_exact))
        
        report.append("\n### 1.2 部分匹配\n")
        entity_partial = results.get('average_entity_partial_match', {})
        report.append(self._format_metrics_table(entity_partial))
        
        # 关系抽取结果
        report.append("\n## 二、关系抽取评估\n")
        relation = results.get('average_relation', {})
        report.append(self._format_metrics_table(relation))
        
        # 详细结果
        if 'detailed_results' in results:
            report.append("\n## 三、各样本详细结果\n")
            report.append("\n| 样本ID | 实体P | 实体R | 实体F1 | 关系P | 关系R | 关系F1 |\n")
            report.append("|--------|-------|-------|--------|-------|-------|--------|\n")
            
            for detail in results['detailed_results']:
                sample_id = detail['sample_id']
                e_exact = detail['entity_exact_match']
                r = detail['relation']
                report.append(
                    f"| {sample_id} | "
                    f"{e_exact['precision']:.2%} | "
                    f"{e_exact['recall']:.2%} | "
                    f"{e_exact['f1']:.2%} | "
                    f"{r['precision']:.2%} | "
                    f"{r['recall']:.2%} | "
                    f"{r['f1']:.2%} |\n"
                )
        
        return ''.join(report)
    
    def _format_metrics_table(self, metrics: Dict) -> str:
        """格式化指标表格"""
        if not metrics:
            return "无数据\n"
        
        table = []
        table.append("| 指标 | 数值 |\n")
        table.append("|------|------|\n")
        table.append(f"| 准确率 (Precision) | {metrics.get('precision', 0):.2%} |\n")
        table.append(f"| 召回率 (Recall) | {metrics.get('recall', 0):.2%} |\n")
        table.append(f"| F1值 (F1-Score) | {metrics.get('f1', 0):.2%} |\n")
        table.append(f"| TP | {metrics.get('tp', 0)} |\n")
        table.append(f"| FP | {metrics.get('fp', 0)} |\n")
        table.append(f"| FN | {metrics.get('fn', 0)} |\n")
        
        return ''.join(table)


if __name__ == '__main__':
    # 示例用法
    manager = ExperimentResultManager()
    
    # 模拟实验结果
    sample_results = {
        'sample_count': 10,
        'average_entity_exact_match': {
            'precision': 0.85,
            'recall': 0.78,
            'f1': 0.81,
            'tp': 156,
            'fp': 27,
            'fn': 43
        },
        'average_entity_partial_match': {
            'precision': 0.92,
            'recall': 0.88,
            'f1': 0.90,
            'tp': 176,
            'fp': 15,
            'fn': 24
        },
        'average_relation': {
            'precision': 0.72,
            'recall': 0.66,
            'f1': 0.69,
            'tp': 89,
            'fp': 34,
            'fn': 46
        }
    }
    
    # 保存结果
    manager.save_experiment_result('baseline_experiment', sample_results)
    manager.generate_markdown_report(sample_results)
    
    print("\n示例结果已生成！")
