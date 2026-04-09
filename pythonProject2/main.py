from 01_pdf2img import pdf2img
from 02_img2txt import img2txt
from 03_txt2kg import batch_extract
# from 04_txt_correct import batch_correct  # txt已校验，不需要文本校正步骤
from 08_advanced_ner_re import batch_process

if __name__ == '__main__':
    # 步骤1: PDF转图片
    #
    # img2txt()
    
    # ========== 文本校正步骤已注释（txt已校验，不需要根据图片校验） ==========
    # 步骤3: 文本校正
    # batch_correct()
    
    # 步骤4: 基础三元组抽取（可选）
    # batch_extract()
    
    # 步骤5: 高级NER和关系抽取，存储到Neo4j
    # 配置Neo4j连接（根据需要修改）
    import os
    NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
    NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', '12345678')
    
    batch_process(
        neo4j_uri=NEO4J_URI if NEO4J_URI != 'bolt://localhost:7687' else None,  # 如果未配置则只保存JSON
        neo4j_user=NEO4J_USER,
        neo4j_password=NEO4J_PASSWORD
    )
    
    print('>>> 全部完成！')
    print('>>> 知识图谱已生成在 output/json/kg_advanced.json')
    print('>>> 如需存储到Neo4j，请配置环境变量或修改脚本中的连接参数')