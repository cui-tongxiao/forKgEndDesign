# 这是最初处理文件，先将图片转换为文本，但是转换后的文本存在很多错误，所以需要进行校正。
# 因此采用了另外一个版本的处理
# 此版本的执行文件重新运行会生成很多不必要的文件，浪费体积，因此弃置



# import os, pytesseract, cv2
# from PIL import Image
# from config import IMG_DIR, TXT_DIR

# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # 改成你的路径

# def preprocess(img_path):
#     """二值化+去噪"""
#     img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
#     _, th = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
#     return Image.fromarray(th)

# def img2txt():
#     for jpg in sorted(os.listdir(IMG_DIR)):
#         img_path = os.path.join(IMG_DIR, jpg)
#         txt_path = os.path.join(TXT_DIR, jpg.replace('.jpg', '.txt'))
#         img = preprocess(img_path)
#         text = pytesseract.image_to_string(img, lang='chi_sim+eng')
#         with open(txt_path, 'w', encoding='utf-8') as f:
#             f.write(text)
#     print('[OK] OCR 完毕')

# if __name__ == '__main__':
#     img2txt()