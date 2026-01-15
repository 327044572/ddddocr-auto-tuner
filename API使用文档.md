# 验证码识别API - 使用文档

## 📖 简介

这是一个基于暴力测试工具的Web API服务，自动使用保存的最佳识别策略进行验证码识别。

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install fastapi uvicorn python-multipart jinja2
```

或者直接运行启动脚本，会自动安装依赖。

### 2. 启动服务

**方式一：使用启动脚本（推荐）**
```bash
双击运行：启动API服务.bat
```

**方式二：手动启动**
```bash
python api_service.py
```

### 3. 访问服务

- **主页面（API文档）**: http://localhost:8000
- **Swagger文档**: http://localhost:8000/docs
- **ReDoc文档**: http://localhost:8000/redoc

## 📡 API接口

### 1. 获取策略列表

**接口**: `GET /api/strategies`

**描述**: 获取所有保存的识别策略

**响应示例**:
```json
{
    "success": true,
    "total": 3,
    "strategies": [
        {
            "index": 0,
            "name": "最佳策略1",
            "method": "双边滤波(5,100) → 二值化(150)",
            "score": 0.95,
            "score_percent": "95.0%",
            "is_chain": true,
            "charset": "",
            "length": "4"
        }
    ]
}
```

### 2. 图片识别（Base64）

**接口**: `POST /api/recognize`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| image_base64 | string | 是 | base64编码的图片数据 |
| strategy_name | string | 否 | 策略名称，默认使用第一个 |
| charset | string | 否 | 字符范围限制（如：0123456789） |
| length | string | 否 | 识别长度限制（如：4） |

**请求示例**:
```json
{
    "image_base64": "iVBORw0KGgoAAAANSUhEUgAA...",
    "strategy_name": "最佳策略1",
    "charset": "0123456789",
    "length": "4"
}
```

**响应示例**:
```json
{
    "success": true,
    "result": "ABCD",
    "strategy_used": "最佳策略1",
    "message": "识别成功"
}
```

### 3. 图片识别（文件上传）

**接口**: `POST /api/recognize_upload`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | file | 是 | 图片文件 |
| strategy | string | 否 | 策略名称 |
| charset | string | 否 | 字符范围限制 |
| length | string | 否 | 识别长度限制 |

**请求示例（cURL）**:
```bash
curl -X POST http://localhost:8000/api/recognize_upload \
  -F "file=@captcha.png" \
  -F "strategy=最佳策略1"
```

## 💻 调用示例

### Python示例

```python
import requests
import base64

BASE_URL = "http://localhost:8000"

# 获取策略列表
def get_strategies():
    response = requests.get(f"{BASE_URL}/api/strategies")
    return response.json()

# 识别图片（Base64）
def recognize_base64(image_base64, strategy_name=None):
    url = f"{BASE_URL}/api/recognize"
    data = {
        "image_base64": image_base64,
        "strategy_name": strategy_name
    }
    response = requests.post(url, json=data)
    return response.json()

# 识别图片（文件上传）
def recognize_file(file_path, strategy_name=None):
    url = f"{BASE_URL}/api/recognize_upload"
    files = {"file": open(file_path, "rb")}
    data = {"strategy": strategy_name}
    response = requests.post(url, files=files, data=data)
    return response.json()

# 使用示例
if __name__ == "__main__":
    # 获取策略
    strategies = get_strategies()
    print(f"可用策略: {strategies['total']} 个")
    
    # 读取图片
    with open("captcha.png", "rb") as f:
        image_bytes = f.read()
    
    # 转为base64
    image_base64 = base64.b64encode(image_bytes).decode()
    
    # 识别
    result = recognize_base64(image_base64, "最佳策略1")
    print(f"识别结果: {result['result']}")
```

### JavaScript示例

```javascript
const BASE_URL = 'http://localhost:8000';

// 获取策略列表
async function getStrategies() {
    const response = await fetch(`${BASE_URL}/api/strategies`);
    return await response.json();
}

// 识别图片
async function recognize(imageBase64, strategyName) {
    const response = await fetch(`${BASE_URL}/api/recognize`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            image_base64: imageBase64,
            strategy_name: strategyName
        })
    });
    return await response.json();
}

// 文件转base64
async function fileToBase64(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result.split(',')[1]);
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

// 使用示例
async function example() {
    const strategies = await getStrategies();
    console.log('可用策略:', strategies.total);
    
    const fileInput = document.getElementById('captcha');
    const imageBase64 = await fileToBase64(fileInput.files[0]);
    const result = await recognize(imageBase64, '最佳策略1');
    
    console.log('识别结果:', result.result);
    alert(`识别结果: ${result.result}`);
}
```

### Java示例

```java
import java.io.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.util.Base64;

public class CaptchaRecognizer {
    private static final String BASE_URL = "http://localhost:8000";
    
    // 读取文件转base64
    public static String fileToBase64(String filePath) throws IOException {
        File file = new File(filePath);
        byte[] bytes = Files.readAllBytes(file.toPath());
        return Base64.getEncoder().encodeToString(bytes);
    }
    
    // 识别图片
    public static String recognize(String imageBase64, String strategyName) 
            throws IOException, InterruptedException {
        String json = String.format(
            "{\"image_base64\":\"%s\",\"strategy_name\":\"%s\"}",
            imageBase64, strategyName != null ? strategyName : ""
        );
        
        HttpRequest request = HttpRequest.newBuilder()
            .uri(URI.create(BASE_URL + "/api/recognize"))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(json))
            .build();
        
        HttpClient client = HttpClient.newHttpClient();
        HttpResponse<String> response = client.send(
            request, HttpResponse.BodyHandlers.ofString()
        );
        
        return response.body();
    }
    
    public static void main(String[] args) {
        try {
            String imageBase64 = fileToBase64("captcha.png");
            String result = recognize(imageBase64, "最佳策略1");
            System.out.println(result);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
```

## 📝 注意事项

1. **必须先保存策略**
   - 运行 `main.py` 进行暴力测试
   - 测试完成后点击"保存最佳参数"
   - API服务才能使用保存的策略

2. **性能优化**
   - OCR实例使用单例模式，避免重复初始化
   - 支持并发请求
   - 建议使用Base64方式上传，减少文件传输开销

3. **字符限制**
   - `charset`: 限制识别字符范围，如纯数字：`"0123456789"`
   - `length`: 限制识别长度，如4位验证码：`"4"`

4. **错误处理**
   - 如果没有可用策略，API会返回错误信息
   - 请检查 `saved_params.json` 文件是否存在且有数据

## 🔧 配置

### 修改端口

编辑 `api_service.py` 文件最后一行：
```python
uvicorn.run(app, host="0.0.0.0", port=8080)  # 修改端口号
```

### 修改主机地址

```python
uvicorn.run(app, host="127.0.0.1", port=8000)  # 只允许本地访问
```

## 📂 文件结构

```
暴力测试/
├── api_service.py          # API服务主程序
├── templates/
│   └── index.html          # API文档网页
├── 启动API服务.bat         # 启动脚本
├── saved_params.json       # 保存的策略数据
└── API使用文档.md          # 本文档
```

## ❓ 常见问题

### Q: 启动后提示"没有可用的识别策略"？
A: 请先运行 `main.py` 进行暴力测试，测试完成后保存最佳参数。

### Q: API识别失败怎么办？
A: 检查以下几点：
1. 确认已保存策略
2. 检查图片格式是否正确（PNG、JPG等）
3. 查看控制台错误日志

### Q: 如何部署到服务器？
A: 可以使用以下命令：
```bash
# 后台运行
nohup python api_service.py > api.log 2>&1 &

# 或使用supervisor/gunicorn等进程管理工具
```

### Q: 支持HTTPS吗？
A: 需要配置SSL证书，使用uvicorn启动时指定证书路径：
```python
uvicorn.run(app, host="0.0.0.0", port=443,
            ssl_keyfile="key.pem", ssl_certfile="cert.pem")
```

## 📞 技术支持

- QQ群: 330876095
- 网址: 58api.com
