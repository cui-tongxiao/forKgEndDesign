# main.py
import asyncio
import argparse
import sys
from pathlib import Path
from loguru import logger

from config import Config
from annotator import BatchAnnotator

def setup_logging():
    """设置日志"""
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - <level>{message}</level>",
        level=Config.LOG_LEVEL
    )
    
    # 确保日志目录存在
    Config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        Config.LOG_FILE,
        rotation="500 MB",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name} - {message}",
        level="DEBUG"
    )

async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='数据结构知识图谱标注工具')
    parser.add_argument('--api-key', help='DeepSeek API密钥', 
                       default=Config.DEEPSEEK_API_KEY)
    parser.add_argument('--input-dir', help='输入目录',
                       default=str(Config.INPUT_DIR))
    parser.add_argument('--output-file', help='输出文件路径',
                       default=str(Config.OUTPUT_FILE))
    parser.add_argument('--concurrent', type=int, 
                       default=Config.MAX_CONCURRENT,
                       help='最大并发数（建议2-5）')
    parser.add_argument('--no-resume', action='store_true',
                       help='不从中断处继续，重新处理所有文件')
    parser.add_argument('--test', action='store_true',
                       help='测试模式（只处理一个文件）')
    parser.add_argument('--validate', action='store_true',
                       help='验证API密钥')
    
    args = parser.parse_args()
    
    # 设置日志
    setup_logging()
    
    # 验证配置
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"配置错误: {e}")
        logger.info("请按以下步骤设置：")
        logger.info("1. 打开 .env 文件")
        logger.info("2. 将 DEEPSEEK_API_KEY=your_api_key_here 替换为你的真实API密钥")
        logger.info("3. 保存文件后重试")
        return
    
    # 仅验证模式
    if args.validate:
        logger.info("API密钥验证通过")
        logger.info(f"输入目录: {args.input_dir}")
        logger.info(f"输出文件: {args.output_file}")
        return
    
    # 更新配置
    Config.INPUT_DIR = Path(args.input_dir)
    Config.OUTPUT_FILE = Path(args.output_file)
    Config.MAX_CONCURRENT = args.concurrent
    
    # 创建标注器
    annotator = BatchAnnotator(api_key=args.api_key)
    
    # 运行标注
    try:
        await annotator.process_all_files(
            resume=not args.no_resume,
            test_mode=args.test
        )
    except KeyboardInterrupt:
        logger.warning("用户中断程序")
    except Exception as e:
        logger.error(f"程序运行出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
