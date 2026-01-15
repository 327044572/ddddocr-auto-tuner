# -*- coding: utf-8 -*-
"""
图像预处理模块 - 增强版
只包含单一预处理方法，参数范围大幅扩展
组合由链式测试自动完成
"""

import cv2
import numpy as np
from PIL import Image
import io

# 【修复CPU满载】强制OpenCV使用单线程
# 防止多线程嵌套导致CPU爆炸
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)  # 禁用OpenCL以防显存/内存交换不稳定


class ImageProcessor:
    """图像预处理器，提供多种单一预处理方法"""

    @staticmethod
    def pil_to_cv2(pil_image):
        """PIL图像转OpenCV格式"""
        return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

    @staticmethod
    def cv2_to_pil(cv2_image):
        """OpenCV图像转PIL格式"""
        if len(cv2_image.shape) == 2:
            return Image.fromarray(cv2_image)
        return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB))

    @staticmethod
    def to_bytes(pil_image):
        """PIL图像转字节"""
        buf = io.BytesIO()
        pil_image.save(buf, format='PNG')
        return buf.getvalue()

    # ============ 基础方法 ============

    @staticmethod
    def original(image):
        """原图不处理"""
        return image

    @staticmethod
    def grayscale(image):
        """灰度化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        return ImageProcessor.cv2_to_pil(gray)

    @staticmethod
    def binary(image, threshold=128):
        """二值化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
        return ImageProcessor.cv2_to_pil(binary)

    @staticmethod
    def binary_inv(image, threshold=128):
        """反向二值化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY_INV)
        return ImageProcessor.cv2_to_pil(binary)

    @staticmethod
    def binary_otsu(image):
        """OTSU自适应二值化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return ImageProcessor.cv2_to_pil(binary)

    @staticmethod
    def binary_otsu_inv(image):
        """OTSU反向二值化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        return ImageProcessor.cv2_to_pil(binary)

    @staticmethod
    def adaptive_mean(image, block_size=11, c=2):
        """自适应阈值(均值)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                         cv2.THRESH_BINARY, block_size, c)
        return ImageProcessor.cv2_to_pil(adaptive)

    @staticmethod
    def adaptive_gaussian(image, block_size=11, c=2):
        """自适应阈值(高斯)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY, block_size, c)
        return ImageProcessor.cv2_to_pil(adaptive)

    @staticmethod
    def adaptive_mean_inv(image, block_size=11, c=2):
        """自适应阈值(均值)反向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                         cv2.THRESH_BINARY_INV, block_size, c)
        return ImageProcessor.cv2_to_pil(adaptive)

    @staticmethod
    def adaptive_gaussian_inv(image, block_size=11, c=2):
        """自适应阈值(高斯)反向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY_INV, block_size, c)
        return ImageProcessor.cv2_to_pil(adaptive)

    # ============ 滤波方法 ============

    @staticmethod
    def gaussian_blur(image, ksize=3):
        """高斯模糊"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        blur = cv2.GaussianBlur(cv_img, (ksize, ksize), 0)
        return ImageProcessor.cv2_to_pil(blur)

    @staticmethod
    def median_blur(image, ksize=3):
        """中值滤波"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        median = cv2.medianBlur(cv_img, ksize)
        return ImageProcessor.cv2_to_pil(median)

    @staticmethod
    def bilateral(image, d=9, sigma_color=75, sigma_space=75):
        """双边滤波"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        bilateral = cv2.bilateralFilter(cv_img, d, sigma_color, sigma_space)
        return ImageProcessor.cv2_to_pil(bilateral)

    @staticmethod
    def box_blur(image, ksize=3):
        """均值模糊"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        blur = cv2.blur(cv_img, (ksize, ksize))
        return ImageProcessor.cv2_to_pil(blur)

    # ============ 形态学操作 ============

    @staticmethod
    def morph_erode(image, ksize=2, iterations=1):
        """腐蚀"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        eroded = cv2.erode(gray, kernel, iterations=iterations)
        return ImageProcessor.cv2_to_pil(eroded)

    @staticmethod
    def morph_dilate(image, ksize=2, iterations=1):
        """膨胀"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        dilated = cv2.dilate(gray, kernel, iterations=iterations)
        return ImageProcessor.cv2_to_pil(dilated)

    @staticmethod
    def morph_open(image, ksize=2):
        """开运算(先腐蚀后膨胀)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        opened = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
        return ImageProcessor.cv2_to_pil(opened)

    @staticmethod
    def morph_close(image, ksize=2):
        """闭运算(先膨胀后腐蚀)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        closed = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        return ImageProcessor.cv2_to_pil(closed)

    @staticmethod
    def morph_gradient(image, ksize=2):
        """形态学梯度"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        gradient = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)
        return ImageProcessor.cv2_to_pil(gradient)

    @staticmethod
    def morph_tophat(image, ksize=3):
        """顶帽变换"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
        return ImageProcessor.cv2_to_pil(tophat)

    @staticmethod
    def morph_blackhat(image, ksize=3):
        """黑帽变换"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
        return ImageProcessor.cv2_to_pil(blackhat)

    # ============ 增强方法 ============

    @staticmethod
    def sharpen(image, strength=1):
        """锐化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        kernel = np.array([[-1, -1, -1],
                          [-1, 8 + strength, -1],
                          [-1, -1, -1]])
        sharpened = cv2.filter2D(cv_img, -1, kernel)
        return ImageProcessor.cv2_to_pil(sharpened)

    @staticmethod
    def unsharp_mask(image, sigma=1.0, strength=1.5):
        """USM锐化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gaussian = cv2.GaussianBlur(cv_img, (0, 0), sigma)
        sharpened = cv2.addWeighted(cv_img, 1 + strength, gaussian, -strength, 0)
        return ImageProcessor.cv2_to_pil(sharpened)

    @staticmethod
    def invert(image):
        """反色"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        inverted = cv2.bitwise_not(cv_img)
        return ImageProcessor.cv2_to_pil(inverted)

    @staticmethod
    def contrast(image, alpha=1.5, beta=0):
        """对比度调整"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        adjusted = cv2.convertScaleAbs(cv_img, alpha=alpha, beta=beta)
        return ImageProcessor.cv2_to_pil(adjusted)

    @staticmethod
    def brightness(image, beta=30):
        """亮度调整"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        adjusted = cv2.convertScaleAbs(cv_img, alpha=1.0, beta=beta)
        return ImageProcessor.cv2_to_pil(adjusted)

    @staticmethod
    def gamma(image, gamma=1.0):
        """伽马校正"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        inv_gamma = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_gamma) * 255
                          for i in np.arange(0, 256)]).astype("uint8")
        adjusted = cv2.LUT(cv_img, table)
        return ImageProcessor.cv2_to_pil(adjusted)

    @staticmethod
    def equalize_hist(image):
        """直方图均衡化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        equalized = cv2.equalizeHist(gray)
        return ImageProcessor.cv2_to_pil(equalized)

    @staticmethod
    def clahe(image, clip_limit=2.0, tile_size=8):
        """自适应直方图均衡化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))
        result = clahe.apply(gray)
        return ImageProcessor.cv2_to_pil(result)

    # ============ 去噪方法 ============

    @staticmethod
    def denoise(image, h=10):
        """非局部均值去噪"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        denoised = cv2.fastNlMeansDenoising(gray, None, h, 7, 21)
        return ImageProcessor.cv2_to_pil(denoised)

    @staticmethod
    def denoise_color(image, h=10):
        """彩色图像去噪"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        denoised = cv2.fastNlMeansDenoisingColored(cv_img, None, h, h, 7, 21)
        return ImageProcessor.cv2_to_pil(denoised)

    # ============ 边缘检测 ============

    @staticmethod
    def canny(image, threshold1=50, threshold2=150):
        """Canny边缘检测"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, threshold1, threshold2)
        return ImageProcessor.cv2_to_pil(edges)

    @staticmethod
    def sobel_x(image, ksize=3):
        """Sobel X方向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        sobel = cv2.Sobel(gray, cv2.CV_8U, 1, 0, ksize=ksize)
        return ImageProcessor.cv2_to_pil(sobel)

    @staticmethod
    def sobel_y(image, ksize=3):
        """Sobel Y方向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        sobel = cv2.Sobel(gray, cv2.CV_8U, 0, 1, ksize=ksize)
        return ImageProcessor.cv2_to_pil(sobel)

    @staticmethod
    def laplacian(image, ksize=3):
        """拉普拉斯算子"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        laplacian = cv2.Laplacian(gray, cv2.CV_8U, ksize=ksize)
        return ImageProcessor.cv2_to_pil(laplacian)

    # ============ 缩放方法 ============

    @staticmethod
    def resize(image, scale=2.0):
        """缩放"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        new_w, new_h = int(w * scale), int(h * scale)
        resized = cv2.resize(cv_img, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
        return ImageProcessor.cv2_to_pil(resized)

    @staticmethod
    def resize_width(image, width=200):
        """按宽度缩放"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        scale = width / w
        new_h = int(h * scale)
        resized = cv2.resize(cv_img, (width, new_h), interpolation=cv2.INTER_CUBIC)
        return ImageProcessor.cv2_to_pil(resized)

    # ============ 颜色通道 ============

    @staticmethod
    def channel_r(image):
        """提取R通道"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        b, g, r = cv2.split(cv_img)
        return ImageProcessor.cv2_to_pil(r)

    @staticmethod
    def channel_g(image):
        """提取G通道"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        b, g, r = cv2.split(cv_img)
        return ImageProcessor.cv2_to_pil(g)

    @staticmethod
    def channel_b(image):
        """提取B通道"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        b, g, r = cv2.split(cv_img)
        return ImageProcessor.cv2_to_pil(b)

    @staticmethod
    def channel_h(image):
        """提取H通道(色相)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        return ImageProcessor.cv2_to_pil(h)

    @staticmethod
    def channel_s(image):
        """提取S通道(饱和度)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        return ImageProcessor.cv2_to_pil(s)

    @staticmethod
    def channel_v(image):
        """提取V通道(明度)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        return ImageProcessor.cv2_to_pil(v)

    # ============ 新增方法 ============

    @staticmethod
    def skeleton(image):
        """骨架化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        skeleton = np.zeros(binary.shape, np.uint8)
        element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))

        while True:
            opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, element)
            temp = cv2.subtract(binary, opened)
            eroded = cv2.erode(binary, element)
            skeleton = cv2.bitwise_or(skeleton, temp)
            binary = eroded.copy()
            if cv2.countNonZero(binary) == 0:
                break

        return ImageProcessor.cv2_to_pil(skeleton)

    @staticmethod
    def remove_small_objects(image, min_size=50):
        """连通域去噪(去除小面积)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)

        result = np.zeros_like(binary)
        for i in range(1, num_labels):
            if stats[i, cv2.CC_STAT_AREA] >= min_size:
                result[labels == i] = 255

        result = cv2.bitwise_not(result)
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def rotate(image, angle=5):
        """旋转"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        center = (w // 2, h // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(cv_img, matrix, (w, h), borderValue=(255, 255, 255))
        return ImageProcessor.cv2_to_pil(rotated)

    @staticmethod
    def deskew(image):
        """自动矫正倾斜"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        coords = np.column_stack(np.where(binary > 0))
        if len(coords) < 5:
            return image

        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        h, w = cv_img.shape[:2]
        center = (w // 2, h // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(cv_img, matrix, (w, h), borderValue=(255, 255, 255))
        return ImageProcessor.cv2_to_pil(rotated)

    @staticmethod
    def thin(image):
        """细化(Zhang-Suen)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        binary = binary // 255

        thinned = cv2.ximgproc.thinning(binary * 255) if hasattr(cv2, 'ximgproc') else binary * 255
        return ImageProcessor.cv2_to_pil(thinned)

    @staticmethod
    def edge_enhance(image, strength=1.0):
        """边缘增强"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        enhanced = cv2.addWeighted(gray, 1, edges, strength, 0)
        return ImageProcessor.cv2_to_pil(enhanced)

    @staticmethod
    def remove_lines_h(image, line_length=20):
        """去除水平干扰线"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (line_length, 1))
        lines = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        result = cv2.subtract(binary, lines)
        result = cv2.bitwise_not(result)
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def remove_lines_v(image, line_length=20):
        """去除垂直干扰线"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, line_length))
        lines = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        result = cv2.subtract(binary, lines)
        result = cv2.bitwise_not(result)
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def auto_contrast(image):
        """自动对比度"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        lab = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        lab = cv2.merge([l, a, b])
        result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def normalize(image):
        """归一化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        normalized = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
        return ImageProcessor.cv2_to_pil(normalized)

    @staticmethod
    def stretch_contrast(image):
        """对比度拉伸"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        min_val, max_val = gray.min(), gray.max()
        if max_val > min_val:
            stretched = ((gray - min_val) / (max_val - min_val) * 255).astype(np.uint8)
        else:
            stretched = gray
        return ImageProcessor.cv2_to_pil(stretched)

    @staticmethod
    def morphology_gradient_ext(image, ksize=3):
        """外梯度"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        dilated = cv2.dilate(gray, kernel)
        gradient = cv2.subtract(dilated, gray)
        return ImageProcessor.cv2_to_pil(gradient)

    @staticmethod
    def morphology_gradient_int(image, ksize=3):
        """内梯度"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        eroded = cv2.erode(gray, kernel)
        gradient = cv2.subtract(gray, eroded)
        return ImageProcessor.cv2_to_pil(gradient)

    # ============ 图像变换方法 ============

    @staticmethod
    def flip_horizontal(image):
        """水平翻转"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        flipped = cv2.flip(cv_img, 1)
        return ImageProcessor.cv2_to_pil(flipped)

    @staticmethod
    def flip_vertical(image):
        """垂直翻转"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        flipped = cv2.flip(cv_img, 0)
        return ImageProcessor.cv2_to_pil(flipped)

    @staticmethod
    def flip_both(image):
        """水平+垂直翻转"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        flipped = cv2.flip(cv_img, -1)
        return ImageProcessor.cv2_to_pil(flipped)

    @staticmethod
    def crop_border(image, pixels=5):
        """裁剪边框"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        if 2 * pixels >= h or 2 * pixels >= w:
            return image
        cropped = cv_img[pixels:h-pixels, pixels:w-pixels]
        return ImageProcessor.cv2_to_pil(cropped)

    @staticmethod
    def pad_border(image, pixels=10, color=255):
        """边界扩展"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        if len(cv_img.shape) == 2:
            padded = cv2.copyMakeBorder(cv_img, pixels, pixels, pixels, pixels,
                                        cv2.BORDER_CONSTANT, value=color)
        else:
            padded = cv2.copyMakeBorder(cv_img, pixels, pixels, pixels, pixels,
                                        cv2.BORDER_CONSTANT, value=(color, color, color))
        return ImageProcessor.cv2_to_pil(padded)

    @staticmethod
    def pad_reflect(image, pixels=10):
        """反射边界扩展"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        padded = cv2.copyMakeBorder(cv_img, pixels, pixels, pixels, pixels,
                                    cv2.BORDER_REFLECT)
        return ImageProcessor.cv2_to_pil(padded)

    @staticmethod
    def pad_replicate(image, pixels=10):
        """复制边界扩展"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        padded = cv2.copyMakeBorder(cv_img, pixels, pixels, pixels, pixels,
                                    cv2.BORDER_REPLICATE)
        return ImageProcessor.cv2_to_pil(padded)

    @staticmethod
    def perspective_transform(image, strength=0.1):
        """透视变换"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        offset = int(min(h, w) * strength)

        src_pts = np.float32([[0, 0], [w, 0], [0, h], [w, h]])
        dst_pts = np.float32([[offset, offset], [w-offset, 0], [0, h-offset], [w, h]])

        matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
        warped = cv2.warpPerspective(cv_img, matrix, (w, h), borderValue=(255, 255, 255))
        return ImageProcessor.cv2_to_pil(warped)

    @staticmethod
    def affine_shear_x(image, shear=0.1):
        """X方向仿射剪切"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        matrix = np.float32([[1, shear, 0], [0, 1, 0]])
        new_w = int(w + abs(shear) * h)
        warped = cv2.warpAffine(cv_img, matrix, (new_w, h), borderValue=(255, 255, 255))
        return ImageProcessor.cv2_to_pil(warped)

    @staticmethod
    def affine_shear_y(image, shear=0.1):
        """Y方向仿射剪切"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        matrix = np.float32([[1, 0, 0], [shear, 1, 0]])
        new_h = int(h + abs(shear) * w)
        warped = cv2.warpAffine(cv_img, matrix, (w, new_h), borderValue=(255, 255, 255))
        return ImageProcessor.cv2_to_pil(warped)

    # ============ 频域处理方法 ============

    @staticmethod
    def fft_lowpass(image, cutoff=30):
        """傅里叶低通滤波"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        dft = cv2.dft(np.float32(gray), flags=cv2.DFT_COMPLEX_OUTPUT)
        dft_shift = np.fft.fftshift(dft)

        rows, cols = gray.shape
        crow, ccol = rows // 2, cols // 2

        mask = np.zeros((rows, cols, 2), np.uint8)
        cv2.circle(mask, (ccol, crow), cutoff, (1, 1), -1)

        fshift = dft_shift * mask
        f_ishift = np.fft.ifftshift(fshift)
        img_back = cv2.idft(f_ishift)
        img_back = cv2.magnitude(img_back[:, :, 0], img_back[:, :, 1])
        img_back = cv2.normalize(img_back, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

        return ImageProcessor.cv2_to_pil(img_back)

    @staticmethod
    def fft_highpass(image, cutoff=30):
        """傅里叶高通滤波"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        dft = cv2.dft(np.float32(gray), flags=cv2.DFT_COMPLEX_OUTPUT)
        dft_shift = np.fft.fftshift(dft)

        rows, cols = gray.shape
        crow, ccol = rows // 2, cols // 2

        mask = np.ones((rows, cols, 2), np.uint8)
        cv2.circle(mask, (ccol, crow), cutoff, (0, 0), -1)

        fshift = dft_shift * mask
        f_ishift = np.fft.ifftshift(fshift)
        img_back = cv2.idft(f_ishift)
        img_back = cv2.magnitude(img_back[:, :, 0], img_back[:, :, 1])
        img_back = cv2.normalize(img_back, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

        return ImageProcessor.cv2_to_pil(img_back)

    @staticmethod
    def fft_bandpass(image, low_cutoff=10, high_cutoff=50):
        """傅里叶带通滤波"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        dft = cv2.dft(np.float32(gray), flags=cv2.DFT_COMPLEX_OUTPUT)
        dft_shift = np.fft.fftshift(dft)

        rows, cols = gray.shape
        crow, ccol = rows // 2, cols // 2

        mask = np.zeros((rows, cols, 2), np.uint8)
        cv2.circle(mask, (ccol, crow), high_cutoff, (1, 1), -1)
        cv2.circle(mask, (ccol, crow), low_cutoff, (0, 0), -1)

        fshift = dft_shift * mask
        f_ishift = np.fft.ifftshift(fshift)
        img_back = cv2.idft(f_ishift)
        img_back = cv2.magnitude(img_back[:, :, 0], img_back[:, :, 1])
        img_back = cv2.normalize(img_back, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

        return ImageProcessor.cv2_to_pil(img_back)

    # ============ 更多去噪方法 ============

    @staticmethod
    def morphology_denoise(image, ksize=2):
        """形态学去噪(开运算+闭运算)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        opened = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
        closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)
        return ImageProcessor.cv2_to_pil(closed)

    @staticmethod
    def mean_shift(image, sp=10, sr=30):
        """均值迁移滤波"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        shifted = cv2.pyrMeanShiftFiltering(cv_img, sp, sr)
        return ImageProcessor.cv2_to_pil(shifted)

    @staticmethod
    def morphology_denoise_inv(image, ksize=2):
        """形态学去噪反向(闭运算+开运算)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.ones((ksize, ksize), np.uint8)
        closed = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel)
        return ImageProcessor.cv2_to_pil(opened)

    # ============ 颜色空间方法 ============

    @staticmethod
    def channel_l(image):
        """提取L通道(亮度-LAB)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        lab = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        return ImageProcessor.cv2_to_pil(l)

    @staticmethod
    def channel_a(image):
        """提取A通道(绿红-LAB)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        lab = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        return ImageProcessor.cv2_to_pil(a)

    @staticmethod
    def channel_lab_b(image):
        """提取B通道(蓝黄-LAB)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        lab = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        return ImageProcessor.cv2_to_pil(b)

    @staticmethod
    def channel_y(image):
        """提取Y通道(亮度-YCrCb)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        ycrcb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        return ImageProcessor.cv2_to_pil(y)

    @staticmethod
    def channel_cr(image):
        """提取Cr通道(红色差-YCrCb)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        ycrcb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        return ImageProcessor.cv2_to_pil(cr)

    @staticmethod
    def channel_cb(image):
        """提取Cb通道(蓝色差-YCrCb)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        ycrcb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        return ImageProcessor.cv2_to_pil(cb)

    @staticmethod
    def color_quantize(image, k=8):
        """颜色量化(K-Means)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        data = cv_img.reshape((-1, 3)).astype(np.float32)

        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        _, labels, centers = cv2.kmeans(data, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)

        centers = np.uint8(centers)
        quantized = centers[labels.flatten()].reshape(cv_img.shape)
        return ImageProcessor.cv2_to_pil(quantized)

    @staticmethod
    def color_reduce(image, div=64):
        """颜色减少"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        reduced = (cv_img // div) * div + div // 2
        return ImageProcessor.cv2_to_pil(reduced)

    # ============ 纹理增强方法 ============

    @staticmethod
    def gabor_filter(image, ksize=21, sigma=5, theta=0, lambd=10, gamma=0.5):
        """Gabor滤波器"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        kernel = cv2.getGaborKernel((ksize, ksize), sigma, theta, lambd, gamma, 0, ktype=cv2.CV_32F)
        filtered = cv2.filter2D(gray, cv2.CV_8UC1, kernel)
        return ImageProcessor.cv2_to_pil(filtered)

    @staticmethod
    def hough_remove_lines(image, threshold=50, min_line_length=30, max_line_gap=10):
        """霍夫变换去直线"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)

        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold,
                                minLineLength=min_line_length, maxLineGap=max_line_gap)

        result = cv_img.copy()
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                cv2.line(result, (x1, y1), (x2, y2), (255, 255, 255), 2)

        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def local_binary_pattern(image):
        """局部二值模式(简化版)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        h, w = gray.shape
        lbp = np.zeros((h-2, w-2), dtype=np.uint8)

        for i in range(1, h-1):
            for j in range(1, w-1):
                center = gray[i, j]
                code = 0
                code |= (gray[i-1, j-1] >= center) << 7
                code |= (gray[i-1, j] >= center) << 6
                code |= (gray[i-1, j+1] >= center) << 5
                code |= (gray[i, j+1] >= center) << 4
                code |= (gray[i+1, j+1] >= center) << 3
                code |= (gray[i+1, j] >= center) << 2
                code |= (gray[i+1, j-1] >= center) << 1
                code |= (gray[i, j-1] >= center) << 0
                lbp[i-1, j-1] = code

        return ImageProcessor.cv2_to_pil(lbp)

    # ============ 其他高级方法 ============

    @staticmethod
    def distance_transform(image):
        """距离变换"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        dist = cv2.distanceTransform(binary, cv2.DIST_L2, 5)
        dist = cv2.normalize(dist, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        return ImageProcessor.cv2_to_pil(dist)

    @staticmethod
    def contour_fill(image, min_area=100):
        """轮廓填充"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        result = np.ones_like(gray) * 255
        for contour in contours:
            if cv2.contourArea(contour) >= min_area:
                cv2.drawContours(result, [contour], -1, 0, -1)

        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def morphology_reconstruct(image, ksize=5):
        """形态学重建"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        kernel = np.ones((ksize, ksize), np.uint8)
        marker = cv2.erode(gray, kernel, iterations=3)

        while True:
            dilated = cv2.dilate(marker, kernel)
            dilated = cv2.min(dilated, gray)
            if np.array_equal(marker, dilated):
                break
            marker = dilated

        return ImageProcessor.cv2_to_pil(marker)

    @staticmethod
    def auto_crop(image, threshold=250):
        """自动裁剪白边"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        mask = gray < threshold
        coords = np.argwhere(mask)

        if len(coords) == 0:
            return image

        y0, x0 = coords.min(axis=0)
        y1, x1 = coords.max(axis=0) + 1

        cropped = cv_img[y0:y1, x0:x1]
        return ImageProcessor.cv2_to_pil(cropped)

    @staticmethod
    def morph_erode_ellipse(image, ksize=3, iterations=1):
        """椭圆核腐蚀"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
        eroded = cv2.erode(gray, kernel, iterations=iterations)
        return ImageProcessor.cv2_to_pil(eroded)

    @staticmethod
    def morph_dilate_ellipse(image, ksize=3, iterations=1):
        """椭圆核膨胀"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
        dilated = cv2.dilate(gray, kernel, iterations=iterations)
        return ImageProcessor.cv2_to_pil(dilated)

    @staticmethod
    def morph_open_ellipse(image, ksize=3):
        """椭圆核开运算"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
        opened = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
        return ImageProcessor.cv2_to_pil(opened)

    @staticmethod
    def morph_close_ellipse(image, ksize=3):
        """椭圆核闭运算"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
        closed = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        return ImageProcessor.cv2_to_pil(closed)

    @staticmethod
    def morph_erode_cross(image, ksize=3, iterations=1):
        """十字核腐蚀"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_CROSS, (ksize, ksize))
        eroded = cv2.erode(gray, kernel, iterations=iterations)
        return ImageProcessor.cv2_to_pil(eroded)

    @staticmethod
    def morph_dilate_cross(image, ksize=3, iterations=1):
        """十字核膨胀"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_CROSS, (ksize, ksize))
        dilated = cv2.dilate(gray, kernel, iterations=iterations)
        return ImageProcessor.cv2_to_pil(dilated)

    @staticmethod
    def morph_open_cross(image, ksize=3):
        """十字核开运算"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_CROSS, (ksize, ksize))
        opened = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
        return ImageProcessor.cv2_to_pil(opened)

    @staticmethod
    def morph_close_cross(image, ksize=3):
        """十字核闭运算"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_CROSS, (ksize, ksize))
        closed = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        return ImageProcessor.cv2_to_pil(closed)

    @staticmethod
    def emboss(image):
        """浮雕效果"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.array([[-2, -1, 0],
                          [-1, 1, 1],
                          [0, 1, 2]])
        embossed = cv2.filter2D(gray, -1, kernel)
        return ImageProcessor.cv2_to_pil(embossed)

    @staticmethod
    def prewitt_x(image):
        """Prewitt X方向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.array([[-1, 0, 1],
                          [-1, 0, 1],
                          [-1, 0, 1]])
        prewitt = cv2.filter2D(gray, -1, kernel)
        return ImageProcessor.cv2_to_pil(prewitt)

    @staticmethod
    def prewitt_y(image):
        """Prewitt Y方向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        kernel = np.array([[-1, -1, -1],
                          [0, 0, 0],
                          [1, 1, 1]])
        prewitt = cv2.filter2D(gray, -1, kernel)
        return ImageProcessor.cv2_to_pil(prewitt)

    @staticmethod
    def scharr_x(image):
        """Scharr X方向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        scharr = cv2.Scharr(gray, cv2.CV_8U, 1, 0)
        return ImageProcessor.cv2_to_pil(scharr)

    @staticmethod
    def scharr_y(image):
        """Scharr Y方向"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        scharr = cv2.Scharr(gray, cv2.CV_8U, 0, 1)
        return ImageProcessor.cv2_to_pil(scharr)

    @staticmethod
    def roberts_cross(image):
        """Roberts交叉算子"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY).astype(np.float32)

        kernel_x = np.array([[1, 0], [0, -1]], dtype=np.float32)
        kernel_y = np.array([[0, 1], [-1, 0]], dtype=np.float32)

        roberts_x = cv2.filter2D(gray, -1, kernel_x)
        roberts_y = cv2.filter2D(gray, -1, kernel_y)

        roberts = np.sqrt(roberts_x**2 + roberts_y**2)
        roberts = cv2.normalize(roberts, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        return ImageProcessor.cv2_to_pil(roberts)

    # ============ 补充高级方法 (Sauvola, Niblack, 颜色分析) ============

    @staticmethod
    def sauvola(image, window_size=15, k=0.2, r=128):
        """Sauvola局部二值化 (适合复杂背景)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        
        # 计算局部均值和标准差
        mean = cv2.boxFilter(gray, cv2.CV_32F, (window_size, window_size))
        sqr_mean = cv2.boxFilter(gray * gray, cv2.CV_32F, (window_size, window_size))
        var = sqr_mean - mean * mean
        std = np.sqrt(np.maximum(var, 0))
        
        # Sauvola公式: T = m * (1 + k * (s/R - 1))
        threshold = mean * (1 + k * (std / r - 1))
        
        binary = np.zeros_like(gray, dtype=np.uint8)
        binary[gray > threshold] = 255
        return ImageProcessor.cv2_to_pil(binary)

    @staticmethod
    def niblack(image, window_size=15, k=-0.2):
        """Niblack局部二值化"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        
        mean = cv2.boxFilter(gray, cv2.CV_32F, (window_size, window_size))
        sqr_mean = cv2.boxFilter(gray * gray, cv2.CV_32F, (window_size, window_size))
        var = sqr_mean - mean * mean
        std = np.sqrt(np.maximum(var, 0))
        
        # Niblack公式: T = m + k * s
        threshold = mean + k * std
        
        binary = np.zeros_like(gray, dtype=np.uint8)
        binary[gray > threshold] = 255
        return ImageProcessor.cv2_to_pil(binary)
        
    @staticmethod
    def remove_isolated_pixels(image, threshold=3):
        """去除孤立噪点 (3x3邻域内非零像素少于阈值则去除)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        # 确保是二值图
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        kernel = np.ones((3, 3), np.float32)
        # 计算每个像素周围(包括自身)的和
        neighbor_sum = cv2.filter2D(binary.astype(np.float32)/255, -1, kernel)
        
        # 如果周围像素总和小于阈值，认为是孤立点，设为背景(0)
        # 注意：这里假设前景是白色(255)，背景是黑色(0)
        # 结果需要根据输入图像是黑底还是白底反转回去，这里统一输出白底黑字
        
        result = binary.copy()
        result[neighbor_sum < threshold] = 0
        
        # 转回白底黑字
        result = cv2.bitwise_not(result)
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def keep_top_color(image, rank=0, quantization=8):
        """保留占比第rank多的颜色 (0=背景色, 1=主要前景色)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        
        # 1. 颜色量化
        data = cv_img.reshape((-1, 3)).astype(np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        K = quantization
        _, labels, centers = cv2.kmeans(data, K, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        
        centers = np.uint8(centers)
        
        # 2. 统计每种颜色的数量
        counts = np.bincount(labels.flatten())
        sorted_indices = np.argsort(counts)[::-1]
        
        if rank >= K:
            rank = K - 1
            
        target_label = sorted_indices[rank]
        
        # 3. 生成掩码
        mask = (labels.flatten() == target_label).reshape(cv_img.shape[:2])
        
        # 4. 生成结果
        result = np.ones_like(cv_img) * 255
        result[mask] = centers[target_label]
        
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def keep_color_layers(image, layers, quantization=12):
        """
        保留指定排名的颜色层 (支持非连续组合)
        layers: 要保留的颜色排名列表，例如 [1] 表示保留第2多，[1,3] 表示保留第2和第4多
        quantization: 颜色量化数量(K值)
        """
        cv_img = ImageProcessor.pil_to_cv2(image)
        
        # 1. 颜色量化
        data = cv_img.reshape((-1, 3)).astype(np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        K = quantization
        _, labels, centers = cv2.kmeans(data, K, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        centers = np.uint8(centers)
        
        # 2. 统计数量并排序
        counts = np.bincount(labels.flatten())
        sorted_indices = np.argsort(counts)[::-1] # 从多到少
        
        # 3. 确定要保留的真实聚类中心索引
        # 过滤掉超出范围的层级
        valid_layers = [l for l in layers if l < K]
        if not valid_layers:
            return image
            
        target_indices = sorted_indices[valid_layers]
        
        # 4. 生成掩码 (只要属于目标索引之一的像素)
        labels_flat = labels.flatten()
        # np.isin 检查元素是否在列表中
        mask_flat = np.isin(labels_flat, target_indices)
        
        # 5. 生成结果：保留位置填充原量化颜色，其余填白
        # 创建LUT (Look Up Table)
        lut = np.zeros((K, 3), dtype=np.uint8)
        lut[:] = 255 # 默认为白(背景)
        
        for idx in target_indices:
            lut[idx] = centers[idx] # 目标层填回其中心色
            
        # 使用LUT重构图像
        result_flat = lut[labels_flat]
        result = result_flat.reshape(cv_img.shape)
        
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def projection_clean_h(image, threshold=2):
        """水平投影降噪 (去除像素极少的行)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        h, w = binary.shape
        # 计算每一行的非零像素数
        proj = np.sum(binary == 255, axis=1)
        
        result = binary.copy()
        # 将像素数少于阈值的行设为0
        for y in range(h):
            if proj[y] <= threshold:
                result[y, :] = 0
                
        result = cv2.bitwise_not(result)
        return ImageProcessor.cv2_to_pil(result)
        
    @staticmethod
    def projection_clean_v(image, threshold=2):
        """垂直投影降噪 (去除像素极少的列)"""
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        h, w = binary.shape
        # 计算每一列的非零像素数
        proj = np.sum(binary == 255, axis=0)
        
        result = binary.copy()
        # 将像素数少于阈值的列设为0
        for x in range(w):
            if proj[x] <= threshold:
                result[:, x] = 0
                
        result = cv2.bitwise_not(result)
        return ImageProcessor.cv2_to_pil(result)

    # ============ 分割切割方法 (New) ============

    @staticmethod
    def cut_vertical_weak(image, threshold=3, span=5):
        """
        垂直弱点切割 (粘连字符分割)
        threshold: 像素数量阈值，低于此值的列会被切断
        span: 最小间隔，防止在一个切点附近切太多刀
        """
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        # 转为白字黑底以便计算
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        h, w = binary.shape
        # 垂直投影
        proj = np.sum(binary == 255, axis=0)
        
        result = binary.copy()
        last_cut = -span
        
        # 寻找波谷（弱点）进行切割
        # 我们只切“中间”的弱点，不切边缘的空白
        
        # 1. 找到内容区域的起止
        start_x, end_x = 0, w
        for x in range(w):
            if proj[x] > 0:
                start_x = x
                break
        for x in range(w-1, -1, -1):
            if proj[x] > 0:
                end_x = x
                break
                
        # 2. 在内容区域内寻找弱点
        for x in range(start_x + span, end_x - span):
            # 如果当前列像素少于阈值，且不是全黑（全黑本来就是分开的）
            if 0 < proj[x] <= threshold:
                # 检查是否是局部极小值 (比左右都小或相等)
                is_local_min = True
                if proj[x-1] < proj[x] or proj[x+1] < proj[x]:
                    is_local_min = False
                
                if is_local_min and (x - last_cut > span):
                    # 执行切割：画一条竖直黑线
                    result[:, x] = 0
                    last_cut = x
                    
        # 转回白底黑字
        result = cv2.bitwise_not(result)
        return ImageProcessor.cv2_to_pil(result)

    @staticmethod
    def morph_disconnect(image, erosion_iter=2, dilate_iter=1):
        """
        形态学断连 (先腐蚀断开，再膨胀还原)
        适用于粘连较轻但笔画较粗的情况
        """
        cv_img = ImageProcessor.pil_to_cv2(image)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # 1. 强力腐蚀，断开连接
        kernel = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
        eroded = cv2.erode(binary, kernel, iterations=erosion_iter)
        
        # 2. 适度膨胀，恢复字形
        # 膨胀次数少于腐蚀次数，就能保持断开的缝隙
        dilated = cv2.dilate(eroded, kernel, iterations=dilate_iter)
        
        # 转回白底黑字
        result = cv2.bitwise_not(dilated)
        return ImageProcessor.cv2_to_pil(result)

    # ============ 亮度分层提取 (New) ============

    @staticmethod
    def extract_brightness_layers(image, layers, levels=5):
        """
        亮度分层提取
        将亮度分为 levels 个等级，保留 layers 列表中指定的层级
        例如: levels=5, layers=[0] 保留最暗的一层 (0-51)
              levels=5, layers=[4] 保留最亮的一层 (204-255)
        """
        cv_img = ImageProcessor.pil_to_cv2(image)
        # 转HSV取V通道
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
        v = hsv[:, :, 2]
        
        # 计算每层的跨度
        step = 255.0 / levels
        
        # 创建掩码：只要属于任何一个目标层的像素
        final_mask = np.zeros_like(v, dtype=np.bool_)
        
        for layer_idx in layers:
            lower = int(layer_idx * step)
            upper = int((layer_idx + 1) * step)
            # 最后一层要包含255
            if layer_idx == levels - 1:
                upper = 256
            
            # 创建当前层的掩码
            mask = (v >= lower) & (v < upper)
            final_mask |= mask
            
        # 生成结果：保留的像素维持原样，其他的变白
        result = np.ones_like(cv_img) * 255
        result[final_mask] = cv_img[final_mask]
        
        return ImageProcessor.cv2_to_pil(result)

    # ============ 定向裁剪 (New) ============

    @staticmethod
    def crop_direction(image, direction='left', pixels=0, percent=0.0):
        """
        定向裁剪
        direction: 'left', 'right', 'top', 'bottom'
        pixels: 裁剪像素数 (优先级高)
        percent: 裁剪百分比 (0.0 - 1.0)
        """
        cv_img = ImageProcessor.pil_to_cv2(image)
        h, w = cv_img.shape[:2]
        
        cut_w = pixels if pixels > 0 else int(w * percent)
        cut_h = pixels if pixels > 0 else int(h * percent)
        
        # 边界保护
        if direction in ['left', 'right'] and cut_w >= w:
            cut_w = w - 1
        if direction in ['top', 'bottom'] and cut_h >= h:
            cut_h = h - 1
            
        if direction == 'left':
            cropped = cv_img[:, cut_w:]
        elif direction == 'right':
            cropped = cv_img[:, :w-cut_w]
        elif direction == 'top':
            cropped = cv_img[cut_h:, :]
        elif direction == 'bottom':
            cropped = cv_img[:h-cut_h, :]
        else:
            return image
            
        return ImageProcessor.cv2_to_pil(cropped)


def generate_all_methods():
    """
    生成所有预处理方法组合（参数大幅细化扩展）
    返回: [(方法名, 方法函数, 参数字典), ...]
    """
    methods = []

    # 1. 原图
    methods.append(("原图", ImageProcessor.original, {}))

    # 2. 灰度化
    methods.append(("灰度化", ImageProcessor.grayscale, {}))

    # 3. 二值化 - 阈值从20到240，步长3 (更细)
    for t in range(20, 241, 3):
        methods.append((f"二值化({t})", ImageProcessor.binary, {"threshold": t}))

    # 4. 反向二值化 - 阈值从20到240，步长3
    for t in range(20, 241, 3):
        methods.append((f"反向二值化({t})", ImageProcessor.binary_inv, {"threshold": t}))

    # 5. OTSU二值化
    methods.append(("OTSU二值化", ImageProcessor.binary_otsu, {}))
    methods.append(("OTSU反向二值化", ImageProcessor.binary_otsu_inv, {}))

    # 6. 自适应阈值 - 扩展参数到51
    for block in [3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 25, 31, 37, 41, 45, 51]:
        for c in [1, 2, 3, 5, 7, 10, 15, 20, 25, 30]:
            methods.append((f"自适应均值({block},{c})", ImageProcessor.adaptive_mean,
                           {"block_size": block, "c": c}))
            methods.append((f"自适应高斯({block},{c})", ImageProcessor.adaptive_gaussian,
                           {"block_size": block, "c": c}))
            methods.append((f"自适应均值反向({block},{c})", ImageProcessor.adaptive_mean_inv,
                           {"block_size": block, "c": c}))
            methods.append((f"自适应高斯反向({block},{c})", ImageProcessor.adaptive_gaussian_inv,
                           {"block_size": block, "c": c}))

    # 7. 高斯模糊 - 扩展核大小
    for ksize in [3, 5, 7, 9, 11, 13, 15, 17, 19, 21]:
        methods.append((f"高斯模糊({ksize})", ImageProcessor.gaussian_blur, {"ksize": ksize}))

    # 8. 中值滤波 - 扩展核大小
    for ksize in [3, 5, 7, 9, 11, 13, 15, 17, 19, 21]:
        methods.append((f"中值滤波({ksize})", ImageProcessor.median_blur, {"ksize": ksize}))

    # 9. 均值模糊
    for ksize in [3, 5, 7, 9, 11, 13, 15]:
        methods.append((f"均值模糊({ksize})", ImageProcessor.box_blur, {"ksize": ksize}))

    # 10. 双边滤波 - 扩展参数
    for d in [3, 5, 7, 9, 11, 15, 20, 25, 30]:
        for sigma in [25, 50, 75, 100, 125, 150, 200, 250]:
            methods.append((f"双边滤波({d},{sigma})", ImageProcessor.bilateral,
                           {"d": d, "sigma_color": sigma, "sigma_space": sigma}))

    # 11. 形态学操作 - 扩展核大小和迭代次数
    for ksize in [2, 3, 4, 5, 6, 7]:
        for iterations in [1, 2, 3, 4]:
            methods.append((f"腐蚀({ksize},{iterations})", ImageProcessor.morph_erode,
                           {"ksize": ksize, "iterations": iterations}))
            methods.append((f"膨胀({ksize},{iterations})", ImageProcessor.morph_dilate,
                           {"ksize": ksize, "iterations": iterations}))

    for ksize in [2, 3, 4, 5, 6, 7]:
        methods.append((f"开运算({ksize})", ImageProcessor.morph_open, {"ksize": ksize}))
        methods.append((f"闭运算({ksize})", ImageProcessor.morph_close, {"ksize": ksize}))
        methods.append((f"形态学梯度({ksize})", ImageProcessor.morph_gradient, {"ksize": ksize}))
        methods.append((f"顶帽变换({ksize})", ImageProcessor.morph_tophat, {"ksize": ksize}))
        methods.append((f"黑帽变换({ksize})", ImageProcessor.morph_blackhat, {"ksize": ksize}))
        methods.append((f"外梯度({ksize})", ImageProcessor.morphology_gradient_ext, {"ksize": ksize}))
        methods.append((f"内梯度({ksize})", ImageProcessor.morphology_gradient_int, {"ksize": ksize}))

    # 12. 锐化 - 扩展强度
    for strength in [1, 2, 3, 4, 5, 6, 7, 8]:
        methods.append((f"锐化({strength})", ImageProcessor.sharpen, {"strength": strength}))

    # 13. USM锐化 - 更细参数
    for sigma in [0.3, 0.5, 0.7, 1.0, 1.3, 1.5, 2.0, 2.5]:
        for strength in [0.3, 0.5, 0.7, 1.0, 1.3, 1.5, 2.0, 2.5, 3.0]:
            methods.append((f"USM锐化({sigma},{strength})", ImageProcessor.unsharp_mask,
                           {"sigma": sigma, "strength": strength}))

    # 14. 反色
    methods.append(("反色", ImageProcessor.invert, {}))

    # 15. 对比度调整 - 更细参数 0.3-3.0
    for alpha in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 1.7, 2.0, 2.3, 2.5, 2.8, 3.0]:
        methods.append((f"对比度({alpha})", ImageProcessor.contrast, {"alpha": alpha, "beta": 0}))

    # 16. 亮度调整 - 更细参数
    for beta in [-120, -100, -80, -60, -50, -40, -30, -20, -10, 10, 20, 30, 40, 50, 60, 80, 100, 120]:
        methods.append((f"亮度({beta})", ImageProcessor.brightness, {"beta": beta}))

    # 17. 伽马校正 - 更细参数
    for gamma in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.5, 3.0]:
        methods.append((f"伽马({gamma})", ImageProcessor.gamma, {"gamma": gamma}))

    # 18. 直方图均衡化
    methods.append(("直方图均衡化", ImageProcessor.equalize_hist, {}))

    # 19. CLAHE - 扩展参数
    for clip in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]:
        for tile in [2, 4, 8, 12, 16]:
            methods.append((f"CLAHE({clip},{tile})", ImageProcessor.clahe,
                           {"clip_limit": clip, "tile_size": tile}))

    # 20. 去噪 - 更细参数
    for h in range(2, 35, 2):
        methods.append((f"去噪({h})", ImageProcessor.denoise, {"h": h}))

    # 21. 彩色去噪
    for h in [2, 3, 5, 7, 10, 13, 15, 18, 20, 25]:
        methods.append((f"彩色去噪({h})", ImageProcessor.denoise_color, {"h": h}))

    # 22. Canny边缘检测 - 扩展参数
    for t1 in [20, 30, 40, 50, 60, 80, 100, 120]:
        for t2 in [80, 100, 120, 150, 180, 200, 230, 250]:
            if t1 < t2:
                methods.append((f"Canny({t1},{t2})", ImageProcessor.canny,
                               {"threshold1": t1, "threshold2": t2}))

    # 23. Sobel边缘
    for ksize in [1, 3, 5, 7]:
        methods.append((f"Sobel_X({ksize})", ImageProcessor.sobel_x, {"ksize": ksize}))
        methods.append((f"Sobel_Y({ksize})", ImageProcessor.sobel_y, {"ksize": ksize}))

    # 24. 拉普拉斯
    for ksize in [1, 3, 5, 7]:
        methods.append((f"拉普拉斯({ksize})", ImageProcessor.laplacian, {"ksize": ksize}))

    # 25. 缩放 - 扩展到6x
    for scale in [0.25, 0.5, 0.75, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0]:
        methods.append((f"缩放({scale}x)", ImageProcessor.resize, {"scale": scale}))

    # 26. 按宽度缩放
    for width in [50, 80, 100, 120, 150, 180, 200, 250, 300, 350, 400, 500]:
        methods.append((f"宽度缩放({width})", ImageProcessor.resize_width, {"width": width}))

    # 27. 颜色通道
    methods.append(("R通道", ImageProcessor.channel_r, {}))
    methods.append(("G通道", ImageProcessor.channel_g, {}))
    methods.append(("B通道", ImageProcessor.channel_b, {}))
    methods.append(("H通道", ImageProcessor.channel_h, {}))
    methods.append(("S通道", ImageProcessor.channel_s, {}))
    methods.append(("V通道", ImageProcessor.channel_v, {}))

    # ============ 新增方法 ============

    # 28. 骨架化
    methods.append(("骨架化", ImageProcessor.skeleton, {}))

    # 29. 连通域去噪
    for min_size in [10, 20, 30, 50, 80, 100, 150, 200, 300]:
        methods.append((f"连通域去噪({min_size})", ImageProcessor.remove_small_objects, {"min_size": min_size}))

    # 30. 旋转 - 扩展到-30°到30°
    for angle in [-30, -25, -20, -15, -12, -10, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30]:
        methods.append((f"旋转({angle}°)", ImageProcessor.rotate, {"angle": angle}))

    # 31. 自动矫正倾斜
    methods.append(("自动矫正", ImageProcessor.deskew, {}))

    # 32. 细化
    methods.append(("细化", ImageProcessor.thin, {}))

    # 33. 边缘增强
    for strength in [0.3, 0.5, 0.7, 1.0, 1.3, 1.5, 2.0]:
        methods.append((f"边缘增强({strength})", ImageProcessor.edge_enhance, {"strength": strength}))

    # 34. 去除水平干扰线
    for length in [10, 15, 20, 25, 30, 40, 50]:
        methods.append((f"去水平线({length})", ImageProcessor.remove_lines_h, {"line_length": length}))

    # 35. 去除垂直干扰线
    for length in [10, 15, 20, 25, 30, 40, 50]:
        methods.append((f"去垂直线({length})", ImageProcessor.remove_lines_v, {"line_length": length}))

    # 36. 自动对比度
    methods.append(("自动对比度", ImageProcessor.auto_contrast, {}))

    # 37. 归一化
    methods.append(("归一化", ImageProcessor.normalize, {}))

    # 38. 对比度拉伸
    methods.append(("对比度拉伸", ImageProcessor.stretch_contrast, {}))

    # ============ 新增方法（第二批） ============

    # 39. 图像翻转
    methods.append(("水平翻转", ImageProcessor.flip_horizontal, {}))
    methods.append(("垂直翻转", ImageProcessor.flip_vertical, {}))
    methods.append(("双向翻转", ImageProcessor.flip_both, {}))

    # 40. 裁剪边框
    for pixels in [1, 2, 3, 5, 8, 10, 15, 20]:
        methods.append((f"裁剪边框({pixels})", ImageProcessor.crop_border, {"pixels": pixels}))

    # 41. 边界扩展
    for pixels in [5, 10, 15, 20, 30]:
        methods.append((f"白色边界({pixels})", ImageProcessor.pad_border, {"pixels": pixels, "color": 255}))
        methods.append((f"黑色边界({pixels})", ImageProcessor.pad_border, {"pixels": pixels, "color": 0}))

    for pixels in [5, 10, 15, 20]:
        methods.append((f"反射边界({pixels})", ImageProcessor.pad_reflect, {"pixels": pixels}))
        methods.append((f"复制边界({pixels})", ImageProcessor.pad_replicate, {"pixels": pixels}))

    # 42. 透视变换
    for strength in [0.05, 0.1, 0.15, 0.2, 0.25]:
        methods.append((f"透视变换({strength})", ImageProcessor.perspective_transform, {"strength": strength}))

    # 43. 仿射剪切
    for shear in [-0.3, -0.2, -0.15, -0.1, -0.05, 0.05, 0.1, 0.15, 0.2, 0.3]:
        methods.append((f"X剪切({shear})", ImageProcessor.affine_shear_x, {"shear": shear}))
        methods.append((f"Y剪切({shear})", ImageProcessor.affine_shear_y, {"shear": shear}))

    # 44. 傅里叶低通滤波
    for cutoff in [10, 15, 20, 25, 30, 40, 50, 60, 80]:
        methods.append((f"FFT低通({cutoff})", ImageProcessor.fft_lowpass, {"cutoff": cutoff}))

    # 45. 傅里叶高通滤波
    for cutoff in [5, 10, 15, 20, 25, 30, 40, 50]:
        methods.append((f"FFT高通({cutoff})", ImageProcessor.fft_highpass, {"cutoff": cutoff}))

    # 46. 傅里叶带通滤波
    for low in [5, 10, 15, 20]:
        for high in [30, 40, 50, 60, 80]:
            if low < high:
                methods.append((f"FFT带通({low},{high})", ImageProcessor.fft_bandpass,
                               {"low_cutoff": low, "high_cutoff": high}))

    # 47. 形态学去噪
    for ksize in [2, 3, 4, 5]:
        methods.append((f"形态学去噪({ksize})", ImageProcessor.morphology_denoise, {"ksize": ksize}))
        methods.append((f"形态学去噪反向({ksize})", ImageProcessor.morphology_denoise_inv, {"ksize": ksize}))

    # 48. 均值迁移滤波
    for sp in [5, 10, 15, 20, 30]:
        for sr in [20, 30, 40, 50, 60]:
            methods.append((f"均值迁移({sp},{sr})", ImageProcessor.mean_shift, {"sp": sp, "sr": sr}))

    # 49. LAB颜色通道
    methods.append(("L通道", ImageProcessor.channel_l, {}))
    methods.append(("A通道", ImageProcessor.channel_a, {}))
    methods.append(("LAB_B通道", ImageProcessor.channel_lab_b, {}))

    # 50. YCrCb颜色通道
    methods.append(("Y通道", ImageProcessor.channel_y, {}))
    methods.append(("Cr通道", ImageProcessor.channel_cr, {}))
    methods.append(("Cb通道", ImageProcessor.channel_cb, {}))

    # 51. 颜色量化
    for k in [2, 3, 4, 6, 8, 12, 16, 24, 32]:
        methods.append((f"颜色量化({k})", ImageProcessor.color_quantize, {"k": k}))

    # 52. 颜色减少
    for div in [16, 32, 48, 64, 96, 128]:
        methods.append((f"颜色减少({div})", ImageProcessor.color_reduce, {"div": div}))

    # 53. Gabor滤波器
    for theta in [0, 45, 90, 135]:
        for lambd in [5, 10, 15, 20]:
            methods.append((f"Gabor({theta}°,{lambd})", ImageProcessor.gabor_filter,
                           {"theta": theta * np.pi / 180, "lambd": lambd}))

    # 54. 霍夫变换去直线
    for threshold in [30, 50, 70, 100]:
        for min_len in [20, 30, 50]:
            methods.append((f"霍夫去线({threshold},{min_len})", ImageProcessor.hough_remove_lines,
                           {"threshold": threshold, "min_line_length": min_len}))

    # 55. 局部二值模式
    methods.append(("LBP", ImageProcessor.local_binary_pattern, {}))

    # 56. 距离变换
    methods.append(("距离变换", ImageProcessor.distance_transform, {}))

    # 57. 轮廓填充
    for min_area in [30, 50, 80, 100, 150, 200, 300]:
        methods.append((f"轮廓填充({min_area})", ImageProcessor.contour_fill, {"min_area": min_area}))

    # 58. 形态学重建
    for ksize in [3, 5, 7, 9]:
        methods.append((f"形态学重建({ksize})", ImageProcessor.morphology_reconstruct, {"ksize": ksize}))

    # 59. 自动裁剪白边
    for threshold in [240, 245, 250, 253]:
        methods.append((f"自动裁剪({threshold})", ImageProcessor.auto_crop, {"threshold": threshold}))

    # 60. 椭圆核形态学操作
    for ksize in [3, 5, 7, 9]:
        for iterations in [1, 2, 3]:
            methods.append((f"椭圆腐蚀({ksize},{iterations})", ImageProcessor.morph_erode_ellipse,
                           {"ksize": ksize, "iterations": iterations}))
            methods.append((f"椭圆膨胀({ksize},{iterations})", ImageProcessor.morph_dilate_ellipse,
                           {"ksize": ksize, "iterations": iterations}))

    for ksize in [3, 5, 7, 9]:
        methods.append((f"椭圆开运算({ksize})", ImageProcessor.morph_open_ellipse, {"ksize": ksize}))
        methods.append((f"椭圆闭运算({ksize})", ImageProcessor.morph_close_ellipse, {"ksize": ksize}))

    # 61. 十字核形态学操作
    for ksize in [3, 5, 7, 9]:
        for iterations in [1, 2, 3]:
            methods.append((f"十字腐蚀({ksize},{iterations})", ImageProcessor.morph_erode_cross,
                           {"ksize": ksize, "iterations": iterations}))
            methods.append((f"十字膨胀({ksize},{iterations})", ImageProcessor.morph_dilate_cross,
                           {"ksize": ksize, "iterations": iterations}))

    for ksize in [3, 5, 7, 9]:
        methods.append((f"十字开运算({ksize})", ImageProcessor.morph_open_cross, {"ksize": ksize}))
        methods.append((f"十字闭运算({ksize})", ImageProcessor.morph_close_cross, {"ksize": ksize}))

    # 62. 其他边缘检测
    methods.append(("浮雕", ImageProcessor.emboss, {}))
    methods.append(("Prewitt_X", ImageProcessor.prewitt_x, {}))
    methods.append(("Prewitt_Y", ImageProcessor.prewitt_y, {}))
    methods.append(("Scharr_X", ImageProcessor.scharr_x, {}))
    methods.append(("Scharr_Y", ImageProcessor.scharr_y, {}))
    methods.append(("Roberts", ImageProcessor.roberts_cross, {}))

    # ============ 新增高级方法 ============

    # 63. Sauvola二值化 - 适合复杂背景
    for window in [15, 25, 35, 51]:
        for k in [0.05, 0.1, 0.2, 0.3, 0.5]:
            methods.append((f"Sauvola({window},{k})", ImageProcessor.sauvola,
                           {"window_size": window, "k": k}))

    # 64. Niblack二值化
    for window in [15, 35]:
        for k in [-0.1, -0.2, -0.3]:
            methods.append((f"Niblack({window},{k})", ImageProcessor.niblack,
                           {"window_size": window, "k": k}))

    # 65. 去除孤立噪点
    for threshold in [1, 2, 3, 4, 5]:
        methods.append((f"去除孤立点({threshold})", ImageProcessor.remove_isolated_pixels,
                       {"threshold": threshold}))

    # 66. 颜色分离 - 保留特定颜色
    for rank in [0, 1, 2]:
        methods.append((f"保留第{rank+1}多颜色", ImageProcessor.keep_top_color,
                       {"rank": rank, "quantization": 8}))

    # 68. 颜色分层提取 (灵活组合)
    # 策略A: 单层提取 (rank 1-4)
    for q in [8, 12]:
        for layer in [1, 2, 3, 4]:
            methods.append((f"提取第{layer+1}层(K={q})", ImageProcessor.keep_color_layers,
                           {"layers": [layer], "quantization": q}))
    
    # 策略B: 连续多层 (1-2, 1-3, ...)
    for q in [8, 12]:
        for count in [2, 3, 4]:
            layers = list(range(1, 1 + count)) # [1, 2], [1, 2, 3]...
            methods.append((f"提取前{count}层(K={q})", ImageProcessor.keep_color_layers,
                           {"layers": layers, "quantization": q}))
                           
    # 策略C: 跳跃组合 (应对杂色干扰)
    for q in [8, 12]:
        # 1+3 (跳过第2层干扰)
        methods.append((f"提取第2+4层(K={q})", ImageProcessor.keep_color_layers,
                       {"layers": [1, 3], "quantization": q}))
        # 2+3 (不要第1层背景，也不要第2层也许是阴影)
        methods.append((f"提取第3+4层(K={q})", ImageProcessor.keep_color_layers,
                       {"layers": [2, 3], "quantization": q}))

    # 67. 投影降噪
    for threshold in [1, 2, 3, 5]:
        methods.append((f"水平投影清理({threshold})", ImageProcessor.projection_clean_h,
                       {"threshold": threshold}))
        methods.append((f"垂直投影清理({threshold})", ImageProcessor.projection_clean_v,
                       {"threshold": threshold}))

    # 69. 粘连字符切割 (垂直弱点)
    for threshold in [2, 3, 5, 8]:
        for span in [3, 5, 8]:
            methods.append((f"垂直切割(T={threshold},S={span})", ImageProcessor.cut_vertical_weak,
                           {"threshold": threshold, "span": span}))

    # 70. 形态学断连 (腐蚀+膨胀)
    for erode in [2, 3, 4]:
        for dilate in [1, 2, 3]:
            if erode > dilate:
                methods.append((f"形态断连(E={erode},D={dilate})", ImageProcessor.morph_disconnect,
                               {"erosion_iter": erode, "dilate_iter": dilate}))

    # 71. 亮度分层提取 (提取最亮/最暗/指定范围)
    for levels in [3, 4, 5, 6]:
        # 策略A: 提取最暗层 (通常是字)
        methods.append((f"提取最暗层(L={levels})", ImageProcessor.extract_brightness_layers,
                       {"layers": [0], "levels": levels}))
        
        # 策略B: 提取最亮层 (可能是反白字)
        methods.append((f"提取最亮层(L={levels})", ImageProcessor.extract_brightness_layers,
                       {"layers": [levels-1], "levels": levels}))
                       
        # 策略C: 提取前两层 (深色区域)
        methods.append((f"提取暗部区域(L={levels})", ImageProcessor.extract_brightness_layers,
                       {"layers": [0, 1], "levels": levels}))
                       
        # 策略D: 提取中间层 (应对极亮/极暗干扰)
        if levels >= 3:
            mid = levels // 2
            methods.append((f"提取中间层(L={levels})", ImageProcessor.extract_brightness_layers,
                           {"layers": [mid], "levels": levels}))

    # 72. 定向裁剪 (左右裁剪)
    for pixels in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 20, 25, 30, 35, 40, 45, 50, 60, 80]:
        methods.append((f"左裁剪({pixels}px)", ImageProcessor.crop_direction,
                       {"direction": "left", "pixels": pixels}))
        methods.append((f"右裁剪({pixels}px)", ImageProcessor.crop_direction,
                       {"direction": "right", "pixels": pixels}))

    return methods


def generate_fast_methods():
    """
    生成精简的预处理方法组合（快速优化模式）
    用于快速测试，参数范围大幅精简

    返回: [(方法名, 方法函数, 参数字典), ...]
    """
    methods = []

    methods.append(("原图", ImageProcessor.original, {}))
    methods.append(("灰度化", ImageProcessor.grayscale, {}))

    for t in range(50, 201, 10):
        methods.append((f"二值化({t})", ImageProcessor.binary, {"threshold": t}))

    for t in range(50, 201, 10):
        methods.append((f"反向二值化({t})", ImageProcessor.binary_inv, {"threshold": t}))

    methods.append(("OTSU二值化", ImageProcessor.binary_otsu, {}))
    methods.append(("OTSU反向二值化", ImageProcessor.binary_otsu_inv, {}))

    for block in [5, 11, 21, 31]:
        for c in [2, 5, 10, 20]:
            methods.append((f"自适应均值({block},{c})", ImageProcessor.adaptive_mean,
                           {"block_size": block, "c": c}))
            methods.append((f"自适应高斯({block},{c})", ImageProcessor.adaptive_gaussian,
                           {"block_size": block, "c": c}))

    for ksize in [3, 5, 7, 11, 15]:
        methods.append((f"高斯模糊({ksize})", ImageProcessor.gaussian_blur, {"ksize": ksize}))

    for ksize in [3, 5, 7, 11, 15]:
        methods.append((f"中值滤波({ksize})", ImageProcessor.median_blur, {"ksize": ksize}))

    for d in [5, 9, 15, 25]:
        for sigma in [50, 100, 150, 200]:
            methods.append((f"双边滤波({d},{sigma})", ImageProcessor.bilateral,
                           {"d": d, "sigma_color": sigma, "sigma_space": sigma}))

    for ksize in [2, 3, 5]:
        for iterations in [1, 2]:
            methods.append((f"腐蚀({ksize},{iterations})", ImageProcessor.morph_erode,
                           {"ksize": ksize, "iterations": iterations}))
            methods.append((f"膨胀({ksize},{iterations})", ImageProcessor.morph_dilate,
                           {"ksize": ksize, "iterations": iterations}))

    for ksize in [2, 3, 5]:
        methods.append((f"开运算({ksize})", ImageProcessor.morph_open, {"ksize": ksize}))
        methods.append((f"闭运算({ksize})", ImageProcessor.morph_close, {"ksize": ksize}))

    for strength in [1, 3, 5, 7]:
        methods.append((f"锐化({strength})", ImageProcessor.sharpen, {"strength": strength}))

    for sigma in [0.5, 1.0, 1.5, 2.0]:
        for strength in [0.5, 1.0, 1.5, 2.0]:
            methods.append((f"USM锐化({sigma},{strength})", ImageProcessor.unsharp_mask,
                           {"sigma": sigma, "strength": strength}))

    for alpha in [0.5, 0.7, 1.0, 1.3, 1.5, 2.0]:
        methods.append((f"对比度({alpha})", ImageProcessor.contrast, {"alpha": alpha, "beta": 0}))

    for beta in [-50, -20, 20, 50]:
        methods.append((f"亮度({beta})", ImageProcessor.brightness, {"beta": beta}))

    for gamma in [0.5, 0.7, 1.0, 1.3, 1.5, 2.0]:
        methods.append((f"伽马({gamma})", ImageProcessor.gamma, {"gamma": gamma}))

    for clip in [2.0, 4.0, 6.0]:
        for tile in [4, 8, 16]:
            methods.append((f"CLAHE({clip},{tile})", ImageProcessor.clahe,
                           {"clip_limit": clip, "tile_size": tile}))

    for h in [5, 10, 15, 20, 25]:
        methods.append((f"去噪({h})", ImageProcessor.denoise, {"h": h}))

    for t1 in [30, 50, 80, 100]:
        for t2 in [100, 150, 200]:
            if t1 < t2:
                methods.append((f"Canny({t1},{t2})", ImageProcessor.canny,
                               {"threshold1": t1, "threshold2": t2}))

    for scale in [0.5, 1.0, 1.5, 2.0, 3.0]:
        methods.append((f"缩放({scale}x)", ImageProcessor.resize, {"scale": scale}))

    methods.append(("R通道", ImageProcessor.channel_r, {}))
    methods.append(("G通道", ImageProcessor.channel_g, {}))
    methods.append(("B通道", ImageProcessor.channel_b, {}))
    methods.append(("H通道", ImageProcessor.channel_h, {}))
    methods.append(("S通道", ImageProcessor.channel_s, {}))
    methods.append(("V通道", ImageProcessor.channel_v, {}))

    for angle in [-10, -5, -2, 0, 2, 5, 10]:
        methods.append((f"旋转({angle}°)", ImageProcessor.rotate, {"angle": angle}))

    methods.append(("自动矫正", ImageProcessor.deskew, {}))

    for length in [15, 25, 35]:
        methods.append((f"去水平线({length})", ImageProcessor.remove_lines_h, {"line_length": length}))
        methods.append((f"去垂直线({length})", ImageProcessor.remove_lines_v, {"line_length": length}))

    for min_size in [20, 50, 100]:
        methods.append((f"连通域去噪({min_size})", ImageProcessor.remove_small_objects, {"min_size": min_size}))

    for threshold in [2, 3, 5]:
        methods.append((f"水平投影清理({threshold})", ImageProcessor.projection_clean_h,
                       {"threshold": threshold}))
        methods.append((f"垂直投影清理({threshold})", ImageProcessor.projection_clean_v,
                       {"threshold": threshold}))

    for threshold in [3, 5]:
        for span in [5, 8]:
            methods.append((f"垂直切割(T={threshold},S={span})", ImageProcessor.cut_vertical_weak,
                           {"threshold": threshold, "span": span}))

    for erode in [2, 3]:
        for dilate in [1, 2]:
            if erode > dilate:
                methods.append((f"形态断连(E={erode},D={dilate})", ImageProcessor.morph_disconnect,
                               {"erosion_iter": erode, "dilate_iter": dilate}))

    for rank in [0, 1]:
        methods.append((f"保留第{rank+1}多颜色", ImageProcessor.keep_top_color,
                       {"rank": rank, "quantization": 8}))

    methods.append((f"提取前2层(K=8)", ImageProcessor.keep_color_layers,
                   {"layers": [1, 2], "quantization": 8}))
    methods.append((f"提取第2+4层(K=8)", ImageProcessor.keep_color_layers,
                   {"layers": [1, 3], "quantization": 8}))

    for levels in [3, 5]:
        methods.append((f"提取最暗层(L={levels})", ImageProcessor.extract_brightness_layers,
                       {"layers": [0], "levels": levels}))
        methods.append((f"提取最亮层(L={levels})", ImageProcessor.extract_brightness_layers,
                       {"layers": [levels-1], "levels": levels}))

    for pixels in [5, 10, 15, 20, 30]:
        methods.append((f"左裁剪({pixels}px)", ImageProcessor.crop_direction,
                       {"direction": "left", "pixels": pixels}))
        methods.append((f"右裁剪({pixels}px)", ImageProcessor.crop_direction,
                       {"direction": "right", "pixels": pixels}))

    return methods


def get_method_by_name(method_name):
    """根据方法名获取方法"""
    all_methods = generate_all_methods()
    for name, func, params in all_methods:
        if name == method_name:
            return (func, params)
    return None


def get_func_by_name(func_name):
    """根据函数名获取函数（用于从保存的参数中恢复）"""
    if hasattr(ImageProcessor, func_name):
        return getattr(ImageProcessor, func_name)
    return None

