# 图片处理模块使用说明

## image_handler.py 使用指南

### 📦 模块功能
`image_handler.py` 是一个独立的图片处理模块，可以：
- 接收 base64 编码的图片
- 应用单个或链式图像处理方法
- 返回处理后的 base64 图片
- 在批量识别中自动复用

---

## 🚀 快速开始

### 1. 导入模块
```python
from image_handler import process_base64_image, process_pil_image, ImageHandler
from PIL import Image
```

### 2. 处理 base64 图片（推荐）

#### 示例1：单个方法处理
```python
# 准备参数
params = {
    "type": "single",
    "func_name": "binary",  # 函数名
    "func_params": {"threshold": 128}  # 函数参数
}

# 处理图片
result_base64 = process_base64_image(base64_input, params)
```

#### 示例2：链式处理（多个方法叠加）
```python
params = {
    "type": "chain",
    "chain": [
        {
            "func_name": "bilateral",
            "func_params": {"d": 5, "sigma_color": 200, "sigma_space": 200}
        },
        {
            "func_name": "binary",
            "func_params": {"threshold": 128}
        }
    ]
}

result_base64 = process_base64_image(base64_input, params)
```

#### 示例3：使用方法名（从测试结果）
```python
params = {
    "type": "single",
    "method_name": "双边滤波(5,200)"  # 直接使用保存的方法名
}

result_base64 = process_base64_image(base64_input, params)
```

### 3. 处理 PIL Image 对象
```python
from PIL import Image

# 打开图片
img = Image.open("captcha.jpg")

# 处理
params = {
    "type": "single",
    "func_name": "grayscale"
}

processed_img = process_pil_image(img, params)

# 保存
processed_img.save("processed.jpg")
```

---

## 📋 完整参数说明

### 单个方法参数格式
```python
{
    "type": "single",  # 必填：处理类型
    
    # 方式1：使用函数名（推荐）
    "func_name": "bilateral",
    "func_params": {"d": 5, "sigma_color": 200, "sigma_space": 200},
    
    # 方式2：使用方法名（从测试结果）
    "method_name": "双边滤波(5,200)"
}
```

### 链式方法参数格式
```python
{
    "type": "chain",  # 必填：处理类型
    "chain": [
        # 每个处理步骤
        {"func_name": "bilateral", "func_params": {...}},
        {"func_name": "binary", "func_params": {...}},
        {"method_name": "灰度化"}  # 也可以使用方法名
    ]
}
```

---

## 🛠️ 常用处理方法

### 基础方法
| 函数名 | 说明 | 参数示例 |
|--------|------|----------|
| `grayscale` | 灰度化 | 无参数 |
| `binary` | 二值化 | `{"threshold": 128}` |
| `binary_inv` | 反向二值化 | `{"threshold": 128}` |
| `binary_otsu` | OTSU二值化 | 无参数 |

### 滤波方法
| 函数名 | 说明 | 参数示例 |
|--------|------|----------|
| `gaussian_blur` | 高斯模糊 | `{"ksize": 5}` |
| `median_blur` | 中值滤波 | `{"ksize": 5}` |
| `bilateral` | 双边滤波 | `{"d": 5, "sigma_color": 200, "sigma_space": 200}` |

### 形态学操作
| 函数名 | 说明 | 参数示例 |
|--------|------|----------|
| `morph_erode` | 腐蚀 | `{"ksize": 2, "iterations": 1}` |
| `morph_dilate` | 膨胀 | `{"ksize": 2, "iterations": 1}` |
| `morph_open` | 开运算 | `{"ksize": 2}` |
| `morph_close` | 闭运算 | `{"ksize": 2}` |

更多方法请参考 `image_processor.py` 文件。

---

## 🔗 在批量识别中使用

批量识别功能已自动集成 `image_handler.py`，无需额外操作：

1. 在"暴力测试"选项卡中测试并保存最佳参数（支持链式）
2. 切换到"批量识别"选项卡
3. 选择保存的参数（自动识别单个/链式）
4. 选择文件夹开始批量识别

---

## ⚠️ 注意事项

1. **base64 格式**：支持带或不带前缀（`data:image/xxx;base64,`）
2. **图片模式**：自动处理 RGB/RGBA/灰度图转换
3. **错误处理**：函数名或方法名不存在会抛出 `ValueError`
4. **性能**：链式处理会依次应用所有方法，可能较慢

---

## 📝 完整示例代码

```python
import base64
from image_handler import process_base64_image

# 1. 读取图片并转为 base64
with open("captcha.jpg", "rb") as f:
    img_bytes = f.read()
    base64_input = base64.b64encode(img_bytes).decode('utf-8')

# 2. 定义处理参数（链式处理）
params = {
    "type": "chain",
    "chain": [
        {"func_name": "bilateral", "func_params": {"d": 5, "sigma_color": 200, "sigma_space": 200}},
        {"func_name": "grayscale"},
        {"func_name": "binary", "func_params": {"threshold": 128}}
    ]
}

# 3. 处理图片
result_base64 = process_base64_image(base64_input, params, output_format='PNG')

# 4. 保存结果
result_bytes = base64.b64decode(result_base64)
with open("result.png", "wb") as f:
    f.write(result_bytes)

print("处理完成！")
```

---

## 🔍 调试技巧

### 查看可用方法
```python
from image_processor import generate_all_methods

methods = generate_all_methods()
for name, func, params in methods[:10]:
    print(f"{name}: {func.__name__}{params}")
```

### 测试单个方法
```python
from PIL import Image
from image_handler import process_pil_image

img = Image.open("test.jpg")

# 测试二值化
params = {"type": "single", "func_name": "binary", "func_params": {"threshold": 100}}
result = process_pil_image(img, params)
result.show()
```

---

## 📞 技术支持

如有问题，请检查：
1. 是否正确导入模块
2. 参数格式是否正确
3. 函数名和参数是否匹配

查看 `image_processor.py` 获取所有可用方法。
