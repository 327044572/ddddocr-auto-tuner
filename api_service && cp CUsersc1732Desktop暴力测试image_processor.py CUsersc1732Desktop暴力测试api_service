# -*- coding: utf-8 -*-
"""
独立图片处理模块
支持单个方法或链式方法处理图片
可接收base64编码的图片，返回处理后的base64图片
"""

import base64
import io
from PIL import Image
from image_processor import ImageProcessor, get_method_by_name, get_func_by_name


class ImageHandler:
    """图片处理器 - 支持单个方法和链式处理"""

    @staticmethod
    def base64_to_image(base64_str):
        """
        将base64字符串转换为PIL Image对象
        
        Args:
            base64_str: base64编码的图片字符串
            
        Returns:
            PIL.Image对象
        """
        # 去除可能的前缀 "data:image/xxx;base64,"
        if ',' in base64_str:
            base64_str = base64_str.split(',', 1)[1]
        
        image_data = base64.b64decode(base64_str)
        image = Image.open(io.BytesIO(image_data))
        return image

    @staticmethod
    def image_to_base64(image, format='PNG'):
        """
        将PIL Image对象转换为base64字符串
        
        Args:
            image: PIL.Image对象
            format: 图片格式，默认PNG
            
        Returns:
            base64编码的图片字符串
        """
        buffered = io.BytesIO()
        # 确保图片模式兼容保存格式
        if image.mode in ('RGBA', 'LA') and format.upper() == 'JPEG':
            image = image.convert('RGB')
        elif image.mode == 'L' and format.upper() == 'PNG':
            # 灰度图保持原样
            pass
        elif image.mode not in ('RGB', 'RGBA', 'L'):
            image = image.convert('RGB')
            
        image.save(buffered, format=format)
        img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')
        return img_str

    @staticmethod
    def process_with_single_method(image, method_name=None, func_name=None, func_params=None):
        """
        使用单个方法处理图片
        
        Args:
            image: PIL.Image对象
            method_name: 方法名称（如 "二值化(128)"）
            func_name: 函数名称（如 "binary"）
            func_params: 函数参数字典（如 {"threshold": 128}）
            
        Returns:
            处理后的PIL.Image对象
            
        优先级: func_name + func_params > method_name
        """
        if func_name:
            # 使用函数名和参数
            func = get_func_by_name(func_name)
            if func:
                params = func_params or {}
                return func(image, **params)
            else:
                raise ValueError(f"未找到函数: {func_name}")
        elif method_name:
            # 使用方法名查找
            method_info = get_method_by_name(method_name)
            if method_info:
                func, params = method_info
                return func(image, **params)
            else:
                raise ValueError(f"未找到方法: {method_name}")
        else:
            # 没有指定方法，返回原图
            return image

    @staticmethod
    def process_with_chain(image, chain):
        """
        使用链式方法处理图片
        
        Args:
            image: PIL.Image对象
            chain: 处理链，格式为:
                   [(method_name, params), ...] 或
                   [[method_name, params], ...] 或 (JSON格式)
                   [{"method_name": "...", "func_name": "...", "func_params": {...}}, ...]
            
        Returns:
            处理后的PIL.Image对象
        """
        processed = image.copy()
        
        for step in chain:
            if isinstance(step, dict):
                # 字典格式: {"method_name": "...", "func_name": "...", "func_params": {...}}
                method_name = step.get("method_name")
                func_name = step.get("func_name")
                func_params = step.get("func_params", {})
                processed = ImageHandler.process_with_single_method(
                    processed, method_name, func_name, func_params
                )
            elif isinstance(step, (tuple, list)) and len(step) == 2:
                # 元组/列表格式: (method_name, params) 或 [method_name, params]
                method_name, params = step
                # 查找方法
                method_info = get_method_by_name(method_name)
                if method_info:
                    func, _ = method_info
                    processed = func(processed, **params)
                else:
                    raise ValueError(f"未找到方法: {method_name}")
            else:
                raise ValueError(f"不支持的处理链格式: {step}, 类型: {type(step)}")
        
        return processed

    @staticmethod
    def process_image(image_input, params):
        """
        统一图片处理接口
        
        Args:
            image_input: PIL.Image对象 或 base64字符串
            params: 处理参数，格式:
                   {
                       "type": "single" | "chain",
                       "method_name": "...",  # 单个方法时
                       "func_name": "...",    # 单个方法时（可选）
                       "func_params": {...},  # 单个方法时（可选）
                       "chain": [...]         # 链式方法时
                   }
            
        Returns:
            处理后的PIL.Image对象
        """
        # 转换输入为PIL Image
        if isinstance(image_input, str):
            image = ImageHandler.base64_to_image(image_input)
        else:
            image = image_input
        
        # 获取处理类型
        process_type = params.get("type", "single")
        
        if process_type == "chain":
            # 链式处理
            chain = params.get("chain", [])
            return ImageHandler.process_with_chain(image, chain)
        else:
            # 单个方法处理
            method_name = params.get("method_name")
            func_name = params.get("func_name")
            func_params = params.get("func_params")
            return ImageHandler.process_with_single_method(
                image, method_name, func_name, func_params
            )

    @staticmethod
    def process_image_base64(base64_input, params, output_format='PNG'):
        """
        完整的base64处理流程：base64输入 -> 处理 -> base64输出
        
        Args:
            base64_input: base64编码的图片字符串
            params: 处理参数（同 process_image）
            output_format: 输出图片格式，默认PNG
            
        Returns:
            处理后的base64编码图片字符串
        """
        # base64 -> PIL Image
        image = ImageHandler.base64_to_image(base64_input)
        
        # 处理图片
        processed = ImageHandler.process_image(image, params)
        
        # PIL Image -> base64
        return ImageHandler.image_to_base64(processed, output_format)


# ============ 便捷函数 ============

def process_base64_image(base64_str, params, output_format='PNG'):
    """
    便捷函数: 处理base64编码的图片
    
    Args:
        base64_str: base64编码的图片
        params: 处理参数
        output_format: 输出格式
        
    Returns:
        处理后的base64图片
        
    示例:
        # 单个方法
        result = process_base64_image(base64_str, {
            "type": "single",
            "func_name": "binary",
            "func_params": {"threshold": 128}
        })
        
        # 链式方法
        result = process_base64_image(base64_str, {
            "type": "chain",
            "chain": [
                {"func_name": "bilateral", "func_params": {"d": 5, "sigma_color": 200, "sigma_space": 200}},
                {"func_name": "binary", "func_params": {"threshold": 128}}
            ]
        })
    """
    return ImageHandler.process_image_base64(base64_str, params, output_format)


def process_pil_image(pil_image, params):
    """
    便捷函数: 处理PIL Image对象
    
    Args:
        pil_image: PIL.Image对象
        params: 处理参数
        
    Returns:
        处理后的PIL.Image对象
    """
    return ImageHandler.process_image(pil_image, params)


# ============ 测试代码 ============

if __name__ == "__main__":
    # 测试代码示例
    print("图片处理模块加载成功！")
    print("\n使用示例:")
    print("=" * 50)
    
    print("\n1. 单个方法处理:")
    print("""
params = {
    "type": "single",
    "func_name": "binary",
    "func_params": {"threshold": 128}
}
result = process_base64_image(base64_str, params)
    """)
    
    print("\n2. 链式方法处理:")
    print("""
params = {
    "type": "chain",
    "chain": [
        {"func_name": "bilateral", "func_params": {"d": 5, "sigma_color": 200, "sigma_space": 200}},
        {"func_name": "binary", "func_params": {"threshold": 128}}
    ]
}
result = process_base64_image(base64_str, params)
    """)
    
    print("\n3. 使用方法名处理:")
    print("""
params = {
    "type": "single",
    "method_name": "二值化(128)"
}
result = process_base64_image(base64_str, params)
    """)
