"""
图像管理器：负责图像文件的组织、处理和管理
"""

import os
import shutil
import hashlib
from PIL import Image
from datetime import datetime
from pathlib import Path
import json
from typing import Dict, List, Tuple, Optional
import cv2
import numpy as np


class ImageManager:
    """图像管理器"""

    def __init__(self, base_path: str = "."):
        """
        初始化图像管理器

        Args:
            base_path: 项目基础路径
        """
        self.base_path = Path(base_path)
        self.images_dir = self.base_path / "images"
        self._init_directories()
        self.image_registry = {}  # 图像注册表
        self._load_registry()

    def _init_directories(self):
        """初始化所有需要的目录"""
        directories = [
            # 原始图像目录
            self.images_dir / "raw",

            # 处理目录
            self.images_dir / "processed" / "cleaned",
            self.images_dir / "processed" / "segmented",
            self.images_dir / "processed" / "normalized",

            # 图表目录
            self.images_dir / "diagrams" / "flowcharts",
            self.images_dir / "diagrams" / "graphs",
            self.images_dir / "diagrams" / "tables",
            self.images_dir / "diagrams" / "formulas",

            # 提取内容目录
            self.images_dir / "extracted" / "figures",
            self.images_dir / "extracted" / "codes",
            self.images_dir / "extracted" / "entities",

            # 可视化目录
            self.images_dir / "visualizations" / "entity_graphs",
            self.images_dir / "visualizations" / "network_graphs",
            self.images_dir / "visualizations" / "statistics",
            self.images_dir / "visualizations" / "interactive",

            # 缩略图目录
            self.images_dir / "thumbnails" / "small",
            self.images_dir / "thumbnails" / "medium",
            self.images_dir / "thumbnails" / "large",
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

        print(f"[OK] 图像目录结构初始化完成: {self.images_dir}")

    def _load_registry(self):
        """加载图像注册表"""
        registry_file = self.images_dir / "image_registry.json"
        if registry_file.exists():
            try:
                with open(registry_file, 'r', encoding='utf-8') as f:
                    self.image_registry = json.load(f)
                print(f"[OK] 加载图像注册表: {len(self.image_registry)} 条记录")
            except Exception as e:
                print(f"[WARN] 加载图像注册表失败: {e}")
                self.image_registry = {}

    def _save_registry(self):
        """保存图像注册表"""
        registry_file = self.images_dir / "image_registry.json"
        try:
            with open(registry_file, 'w', encoding='utf-8') as f:
                json.dump(self.image_registry, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[ERROR] 保存图像注册表失败: {e}")

    def calculate_hash(self, image_path: Path) -> str:
        """计算图像文件的哈希值"""
        try:
            with open(image_path, 'rb') as f:
                file_hash = hashlib.md5()
                chunk = f.read(8192)
                while chunk:
                    file_hash.update(chunk)
                    chunk = f.read(8192)
            return file_hash.hexdigest()
        except Exception as e:
            print(f"[WARN] 计算哈希失败 {image_path}: {e}")
            return ""

    def register_image(self, image_path: Path, source: str = "unknown",
                       metadata: Dict = None) -> str:
        """
        注册图像文件

        Args:
            image_path: 图像文件路径
            source: 图像来源（如: "pdf_import", "chart_generation"）
            metadata: 附加元数据

        Returns:
            图像ID
        """
        if not image_path.exists():
            print(f"[ERROR] 图像文件不存在: {image_path}")
            return ""

        # 计算图像哈希
        file_hash = self.calculate_hash(image_path)
        if not file_hash:
            return ""

        # 获取图像信息
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                format_ = img.format
                mode = img.mode
        except Exception as e:
            print(f"[WARN] 读取图像信息失败 {image_path}: {e}")
            width, height, format_, mode = 0, 0, "UNKNOWN", "UNKNOWN"

        # 生成唯一ID
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        image_id = f"img_{timestamp}_{file_hash[:8]}"

        # 创建注册记录
        record = {
            'id': image_id,
            'original_path': str(image_path),
            'hash': file_hash,
            'size': os.path.getsize(image_path),
            'dimensions': {'width': width, 'height': height},
            'format': format_,
            'mode': mode,
            'source': source,
            'created_at': datetime.now().isoformat(),
            'tags': [],
            'metadata': metadata or {},
            'thumbnails': {
                'small': '',
                'medium': '',
                'large': ''
            }
        }

        # 添加到注册表
        self.image_registry[image_id] = record

        # 生成缩略图
        self.generate_thumbnails(image_path, image_id)

        # 保存注册表
        self._save_registry()

        print(f"[OK] 注册图像: {image_id} ({image_path.name})")
        return image_id

    def generate_thumbnails(self, image_path: Path, image_id: str):
        """生成缩略图"""
        try:
            with Image.open(image_path) as img:
                # 转换为RGB模式（如果是RGBA）
                if img.mode in ('RGBA', 'LA', 'P'):
                    bg = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    bg.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = bg

                # 生成三种尺寸的缩略图
                sizes = {
                    'small': (150, 150),
                    'medium': (300, 300),
                    'large': (600, 600)
                }

                for size_name, size in sizes.items():
                    # 保持纵横比调整大小
                    img.thumbnail(size, Image.Resampling.LANCZOS)

                    # 保存缩略图
                    thumb_dir = self.images_dir / "thumbnails" / size_name
                    thumb_path = thumb_dir / f"{image_id}.jpg"
                    img.save(thumb_path, 'JPEG', quality=85)

                    # 更新注册记录
                    self.image_registry[image_id]['thumbnails'][size_name] = str(thumb_path)

        except Exception as e:
            print(f"[WARN] 生成缩略图失败 {image_path}: {e}")

    def organize_pdf_images(self, pdf_name: str, images: List[Path]):
        """
        组织PDF转换的图像

        Args:
            pdf_name: PDF文件名（不含扩展名）
            images: 图像文件路径列表
        """
        # 创建章节目录
        chapter_dir = self.images_dir / "raw" / pdf_name
        chapter_dir.mkdir(exist_ok=True)

        registered_ids = []
        for i, img_path in enumerate(images, 1):
            if not img_path.exists():
                continue

            # 生成标准文件名
            new_filename = f"page_{i:03d}.jpg"
            new_path = chapter_dir / new_filename

            try:
                # 复制图像到标准位置
                shutil.copy2(img_path, new_path)

                # 注册图像
                metadata = {
                    'pdf_name': pdf_name,
                    'page_number': i,
                    'original_filename': img_path.name
                }
                image_id = self.register_image(new_path, "pdf_import", metadata)

                if image_id:
                    registered_ids.append(image_id)

            except Exception as e:
                print(f"[ERROR] 处理PDF图像失败 {img_path}: {e}")

        print(f"[OK] 组织PDF图像完成: {pdf_name}, {len(registered_ids)} 页")
        return registered_ids

    def clean_image(self, image_path: Path, output_path: Path = None) -> Path:
        """
        清洗图像（去噪、增强）

        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径（可选）

        Returns:
            清洗后的图像路径
        """
        if not output_path:
            # 自动生成输出路径
            filename = image_path.stem + "_cleaned.jpg"
            output_path = self.images_dir / "processed" / "cleaned" / filename

        try:
            # 使用OpenCV读取图像
            img = cv2.imread(str(image_path))
            if img is None:
                raise ValueError("无法读取图像")

            # 转换为灰度图（如果是彩色）
            if len(img.shape) == 3:
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            else:
                gray = img

            # 应用高斯模糊去噪
            blurred = cv2.GaussianBlur(gray, (3, 3), 0)

            # 自适应阈值二值化（适用于文本图像）
            binary = cv2.adaptiveThreshold(blurred, 255,
                                           cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                           cv2.THRESH_BINARY, 11, 2)

            # 形态学操作去除小噪点
            kernel = np.ones((2, 2), np.uint8)
            cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

            # 保存清洗后的图像
            cv2.imwrite(str(output_path), cleaned)

            print(f"[OK] 图像清洗完成: {output_path}")
            return output_path

        except Exception as e:
            print(f"[ERROR] 图像清洗失败 {image_path}: {e}")
            return None

    def extract_diagrams(self, image_path: Path, output_dir: Path = None) -> List[Path]:
        """
        从图像中提取图表

        Args:
            image_path: 输入图像路径
            output_dir: 输出目录（可选）

        Returns:
            提取的图表路径列表
        """
        if not output_dir:
            output_dir = self.images_dir / "extracted" / "figures"

        extracted_paths = []

        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return extracted_paths

            # 转换为灰度图
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # 边缘检测
            edges = cv2.Canny(gray, 50, 150)

            # 查找轮廓
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            for i, contour in enumerate(contours):
                # 计算轮廓面积
                area = cv2.contourArea(contour)

                # 只处理足够大的轮廓（避免小噪点）
                if area < 1000:  # 面积阈值
                    continue

                # 获取边界矩形
                x, y, w, h = cv2.boundingRect(contour)

                # 确保矩形在图像范围内
                x = max(0, x - 10)  # 稍微扩大一点
                y = max(0, y - 10)
                w = min(w + 20, img.shape[1] - x)
                h = min(h + 20, img.shape[0] - y)

                # 提取子图像
                roi = img[y:y + h, x:x + w]

                # 保存提取的图表
                output_path = output_dir / f"{image_path.stem}_diagram_{i}.jpg"
                cv2.imwrite(str(output_path), roi)

                # 注册提取的图表
                metadata = {
                    'source_image': str(image_path),
                    'contour_index': i,
                    'bounding_box': {'x': x, 'y': y, 'width': w, 'height': h},
                    'area': area
                }
                self.register_image(output_path, "diagram_extraction", metadata)

                extracted_paths.append(output_path)

            print(f"[OK] 提取图表完成: {len(extracted_paths)} 个图表")

        except Exception as e:
            print(f"[ERROR] 提取图表失败 {image_path}: {e}")

        return extracted_paths

    def save_visualization(self, fig, name: str,
                           category: str = "statistics",
                           format: str = "png") -> str:
        """
        保存可视化图表

        Args:
            fig: matplotlib或plotly图形对象
            name: 图表名称
            category: 图表类别
            format: 保存格式（png, jpg, pdf, svg）

        Returns:
            图像ID
        """
        # 确定保存目录
        if category == "entity_graphs":
            save_dir = self.images_dir / "visualizations" / "entity_graphs"
        elif category == "network_graphs":
            save_dir = self.images_dir / "visualizations" / "network_graphs"
        elif category == "interactive":
            save_dir = self.images_dir / "visualizations" / "interactive"
        else:
            save_dir = self.images_dir / "visualizations" / "statistics"

        save_dir.mkdir(parents=True, exist_ok=True)

        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.{format}"
        save_path = save_dir / filename

        try:
            # 根据图形类型保存
            if hasattr(fig, 'savefig'):  # matplotlib图形
                fig.savefig(save_path, dpi=300, bbox_inches='tight')
            elif hasattr(fig, 'write_image'):  # plotly图形
                fig.write_image(str(save_path))
            elif hasattr(fig, 'save'):  # 其他图形对象
                fig.save(save_path)
            else:
                # 尝试转换为PIL图像保存
                from PIL import Image
                if isinstance(fig, Image.Image):
                    fig.save(save_path)
                else:
                    print(f"[WARN] 不支持的图形类型: {type(fig)}")
                    return ""

            # 注册图像
            metadata = {
                'visualization_name': name,
                'category': category,
                'format': format
            }
            image_id = self.register_image(save_path, "visualization", metadata)

            print(f"[OK] 保存可视化图表: {save_path}")
            return image_id

        except Exception as e:
            print(f"[ERROR] 保存可视化图表失败: {e}")
            return ""

    def get_image_info(self, image_id: str) -> Dict:
        """获取图像信息"""
        return self.image_registry.get(image_id, {})

    def search_images(self, keywords: List[str] = None,
                      source: str = None,
                      min_width: int = 0,
                      min_height: int = 0) -> List[Dict]:
        """搜索图像"""
        results = []

        for image_id, info in self.image_registry.items():
            # 检查关键词
            if keywords:
                matches = False
                for keyword in keywords:
                    if (keyword.lower() in info.get('metadata', {}).get('pdf_name', '').lower() or
                            keyword.lower() in image_id.lower()):
                        matches = True
                        break
                if not matches:
                    continue

            # 检查来源
            if source and info.get('source') != source:
                continue

            # 检查尺寸
            dims = info.get('dimensions', {})
            if (dims.get('width', 0) < min_width or
                    dims.get('height', 0) < min_height):
                continue

            results.append({'id': image_id, **info})

        return results

    def export_registry(self, output_format: str = "json") -> Path:
        """导出图像注册表"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if output_format == "csv":
            import pandas as pd
            output_path = self.images_dir / f"image_registry_{timestamp}.csv"

            # 转换为DataFrame
            data = []
            for image_id, info in self.image_registry.items():
                row = {'image_id': image_id}
                row.update(info)
                data.append(row)

            df = pd.DataFrame(data)
            df.to_csv(output_path, index=False, encoding='utf-8-sig')

        else:  # JSON格式
            output_path = self.images_dir / f"image_registry_{timestamp}.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(self.image_registry, f, ensure_ascii=False, indent=2)

        print(f"[OK] 导出图像注册表: {output_path}")
        return output_path