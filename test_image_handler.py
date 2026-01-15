# -*- coding: utf-8 -*-
"""
image_handler.py 快速测试脚本
测试 base64 图片处理功能
"""

import base64
from PIL import Image
import io
from image_handler import process_base64_image, process_pil_image

def image_to_base64(image_path):
    """将图片文件转为 base64"""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

def base64_to_file(base64_str, output_path):
    """将 base64 保存为图片文件"""
    img_data = base64.b64decode(base64_str)
    with open(output_path, "wb") as f:
        f.write(img_data)

# ====== 测试1: 单个方法处理 ======
print("=" * 60)
print("测试1: 单个方法处理 (二值化)")
print("=" * 60)

try:
    # 创建测试图片（如果有验证码图片，替换下面的路径）
    test_image = Image.new('RGB', (100, 30), color='white')
    
    # 转为 base64
    buffer = io.BytesIO()
    test_image.save(buffer, format='PNG')
    base64_input = base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    # 单个方法处理
    params = {
        "type": "single",
        "func_name": "binary",
        "func_params": {"threshold": 128}
    }
    
    result = process_base64_image(base64_input, params)
    print(f"✅ 单个方法处理成功！")
    print(f"   输入长度: {len(base64_input)}")
    print(f"   输出长度: {len(result)}")
    
except Exception as e:
    print(f"❌ 单个方法处理失败: {e}")

# ====== 测试2: 链式处理 ======
print("\n" + "=" * 60)
print("测试2: 链式处理 (双边滤波 → 灰度化 → 二值化)")
print("=" * 60)

try:
    params = {
        "type": "chain",
        "chain": [
            {"func_name": "bilateral", "func_params": {"d": 5, "sigma_color": 200, "sigma_space": 200}},
            {"func_name": "grayscale"},
            {"func_name": "binary", "func_params": {"threshold": 128}}
        ]
    }
    
    result = process_base64_image(base64_input, params)
    print(f"✅ 链式处理成功！")
    print(f"   处理步骤数: {len(params['chain'])}")
    print(f"   输出长度: {len(result)}")
    
except Exception as e:
    print(f"❌ 链式处理失败: {e}")

# ====== 测试3: PIL Image 处理 ======
print("\n" + "=" * 60)
print("测试3: 直接处理 PIL Image 对象")
print("=" * 60)

try:
    test_image = Image.new('RGB', (100, 30), color='white')
    
    params = {
        "type": "single",
        "func_name": "grayscale"
    }
    
    result_img = process_pil_image(test_image, params)
    print(f"✅ PIL Image 处理成功！")
    print(f"   原图模式: {test_image.mode}, 大小: {test_image.size}")
    print(f"   结果模式: {result_img.mode}, 大小: {result_img.size}")
    
except Exception as e:
    print(f"❌ PIL Image 处理失败: {e}")

# ====== 测试4: 错误处理 ======
print("\n" + "=" * 60)
print("测试4: 错误处理（使用不存在的函数名）")
print("=" * 60)

try:
    params = {
        "type": "single",
        "func_name": "nonexistent_function",
        "func_params": {}
    }
    
    result = process_base64_image(base64_input, params)
    print(f"❌ 应该抛出错误但没有！")
    
except ValueError as e:
    print(f"✅ 正确捕获错误: {e}")
except Exception as e:
    print(f"⚠️ 捕获到其他错误: {e}")

# ====== 测试完成 ======
print("\n" + "=" * 60)
print("✅ 所有测试完成！")
print("=" * 60)
print("\n📝 使用建议:")
print("   1. 将真实验证码图片路径替换到 test_image")
print("   2. 调整处理参数以获得最佳效果")
print("   3. 查看 IMAGE_HANDLER_使用说明.md 获取更多信息")
