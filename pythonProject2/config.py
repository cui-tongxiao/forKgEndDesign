import os
BASE_DIR   = os.path.dirname(__file__)
PDF_FILE   = os.path.join(BASE_DIR, 'data', 'ds_ywm.pdf')   # 你的扫描版
IMG_DIR    = os.path.join(BASE_DIR, 'output', 'img')
TXT_DIR    = os.path.join(BASE_DIR, 'output', 'txt')
JSON_DIR   = os.path.join(BASE_DIR, 'output', 'json')
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(TXT_DIR, exist_ok=True)
os.makedirs(JSON_DIR, exist_ok=True)