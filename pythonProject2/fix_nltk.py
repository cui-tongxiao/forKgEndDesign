import nltk
import os

# 临时设置NLTK镜像（解决下载慢/失败问题）
os.environ['NLTK_DATA'] = 'C:\\Users\\13420\\AppData\\Roaming\\nltk_data'  # 替换为你的路径
nltk.download('punkt', download_dir=os.environ['NLTK_DATA'], quiet=False)
nltk.download('averaged_perceptron_tagger', download_dir=os.environ['NLTK_DATA'], quiet=False)

print("NLTK数据下载完成！")