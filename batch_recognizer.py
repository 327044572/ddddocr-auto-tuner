# -*- coding: utf-8 -*-
"""
批量识别模块
使用保存的最佳参数批量识别文件夹中的验证码
支持单个方法和链式处理
"""

import os
import ddddocr
from PIL import Image
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

# 全局锁，防止多线程同时初始化OCR导致资源竞争
_ocr_init_lock = Lock()

from image_handler import ImageHandler
from image_processor import ImageProcessor


class BatchRecognizer:
    """批量识别器 - 支持单个方法和链式处理"""

    SUPPORTED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}

    def __init__(self, method_name, max_workers=4, ocr_charset="", ocr_length="",
                 func_name=None, func_params=None, method_chain=None):
        """
        初始化批量识别器
        method_name: 预处理方法名称（显示用）
        max_workers: 最大线程数
        ocr_charset: 字符范围限制
        ocr_length: 识别长度限制
        func_name: 函数名（单个方法时使用）
        func_params: 函数参数（单个方法时使用）
        method_chain: 链式处理链 [(method_name, params), ...]
        """
        self.method_name = method_name
        self.max_workers = max_workers
        self.method_chain = method_chain  # 新增：链式处理链

        # 构建处理参数
        if method_chain:
            # 链式处理
            self.process_params = {
                "type": "chain",
                "chain": method_chain
            }
        else:
            # 单个方法处理
            self.process_params = {
                "type": "single",
                "method_name": method_name,
                "func_name": func_name,
                "func_params": func_params or {}
            }

        self.results = []
        self.results_lock = Lock()
        self.progress_callback = None
        self.is_running = False
        self.total_files = 0
        self.completed_files = 0

        # OCR设置
        self.ocr_charset = ocr_charset
        self.ocr_length = ocr_length

    def set_progress_callback(self, callback):
        """设置进度回调"""
        self.progress_callback = callback

    def _create_ocr(self):
        """创建OCR实例"""
        with _ocr_init_lock:
            ocr = ddddocr.DdddOcr(show_ad=False)
            # 设置字符范围
            if self.ocr_charset:
                ocr.set_ranges(self.ocr_charset)
        return ocr

    def _process_ocr_result(self, result):
        """处理OCR结果（应用长度限制）"""
        if self.ocr_length:
            try:
                length = int(self.ocr_length)
                if length > 0:
                    return result[:length]
            except ValueError:
                pass
        return result

    def _recognize_single(self, image_path, ocr):
        """
        识别单张图片
        返回: (文件名, 正常识别结果, 预处理后识别结果, 是否成功)
        """
        try:
            image = Image.open(image_path)

            # 正常识别（原图）
            orig_bytes = ImageProcessor.to_bytes(image)
            orig_result = ocr.classification(orig_bytes)
            orig_result = self._process_ocr_result(orig_result)

            # 使用 ImageHandler 处理图片
            processed = ImageHandler.process_image(image, self.process_params)

            # OCR识别（预处理后）
            img_bytes = ImageProcessor.to_bytes(processed)
            result = ocr.classification(img_bytes)
            # 应用长度限制
            result = self._process_ocr_result(result)

            return (os.path.basename(image_path), orig_result, result, True)

        except Exception as e:
            return (os.path.basename(image_path), f"错误: {str(e)}", f"错误: {str(e)}", False)

    def _worker(self, image_paths):
        """工作线程"""
        ocr = self._create_ocr()
        results = []

        for path in image_paths:
            if not self.is_running:
                break

            result = self._recognize_single(path, ocr)
            results.append(result)

            with self.results_lock:
                self.completed_files += 1
                if self.progress_callback:
                    progress = self.completed_files / self.total_files * 100
                    self.progress_callback(progress, result[0])

        return results

    def recognize_folder(self, folder_path, progress_callback=None):
        """
        识别文件夹中的所有图片
        folder_path: 文件夹路径
        progress_callback: 进度回调 (progress, current_file)
        返回: [(文件名, 识别结果, 是否成功), ...]
        """
        self.progress_callback = progress_callback
        self.is_running = True
        self.results = []
        self.completed_files = 0

        # 获取所有图片文件
        image_files = []
        for filename in os.listdir(folder_path):
            ext = os.path.splitext(filename)[1].lower()
            if ext in self.SUPPORTED_EXTENSIONS:
                image_files.append(os.path.join(folder_path, filename))

        if not image_files:
            return []

        self.total_files = len(image_files)

        # 分配任务到线程
        chunk_size = max(1, len(image_files) // self.max_workers)
        chunks = [image_files[i:i + chunk_size]
                  for i in range(0, len(image_files), chunk_size)]

        all_results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [executor.submit(self._worker, chunk) for chunk in chunks]

            for future in as_completed(futures):
                if not self.is_running:
                    break
                try:
                    results = future.result()
                    all_results.extend(results)
                except Exception as e:
                    pass

        # 按文件名排序
        all_results.sort(key=lambda x: x[0])
        return all_results

    def stop(self):
        """停止识别"""
        self.is_running = False


def format_batch_results(results, method_name):
    """格式化批量识别结果"""
    output = []
    output.append(f"使用方法: {method_name}")
    output.append(f"识别数量: {len(results)}")
    output.append("=" * 50)
    output.append("")

    success_count = sum(1 for r in results if r[3])
    output.append(f"成功: {success_count} / 失败: {len(results) - success_count}")
    output.append("-" * 50)

    for filename, orig_result, result, success in results:
        status = "✓" if success else "✗"
        output.append(f"{status} {filename}: 正常=[{orig_result}] 处理=[{result}]")

    return "\n".join(output)
