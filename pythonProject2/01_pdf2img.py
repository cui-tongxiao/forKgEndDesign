#已经处理完成

# from pdf2image import convert_from_path
# from config import PDF_FILE, IMG_DIR

# def pdf2img(dpi=300):
#     pages = convert_from_path(PDF_FILE, dpi=dpi, fmt='jpg',
#                               thread_count=4, use_pdftocairo=True)
#     for idx, page in enumerate(pages, 1):
#         page.save(f'{IMG_DIR}/page_{idx:03d}.jpg', 'JPEG')
#     print(f'[OK] 共转出 {len(pages)} 张图')

# if __name__ == '__main__':
#     pdf2img()