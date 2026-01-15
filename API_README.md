# 验证码识别API服务

基于暴力测试工具的Web API服务，自动使用保存的最佳策略进行验证码识别。

## 📦 功能特性

✅ **自动使用最佳策略** - 调用暴力测试保存的最优识别参数  
✅ **多种调用方式** - 支持Base64、文件上传、PIL Image  
✅ **实时在线测试** - 网页界面直接上传测试  
✅ **完整API文档** - Swagger/ReDoc自动生成  
✅ **多语言示例** - Python/JavaScript/Java/Go等调用代码  
✅ **简单易用** - 一键启动，即插即用  

## 🚀 快速开始

### 第一步：保存最佳策略

1. 运行 `main.py` 进行暴力测试
2. 测试完成后点击"保存最佳参数"按钮
3. 策略自动保存到 `saved_params.json`

### 第二步：启动API服务

```bash
# 方式一：双击运行启动脚本
启动API服务.bat

# 方式二：手动启动
python api_service.py
```

### 第三步：访问服务

- **主页**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **在线测试**: 主页底部测试区域

## 📁 文件说明

| 文件 | 说明 |
|------|------|
| `api_service.py` | API服务主程序（FastAPI） |
| `templates/index.html` | API文档和测试网页 |
| `启动API服务.bat` | 一键启动脚本 |
| `api_client_example.py` | Python客户端示例 |
| `API使用文档.md` | 详细使用文档 |

## 📡 API接口

### 1. 获取策略列表
```
GET /api/strategies
```
返回所有保存的识别策略

### 2. 图片识别（Base64）
```
POST /api/recognize
Content-Type: application/json

{
  "image_base64": "iVBORw0KGgoAAAANS...",
  "strategy_name": "最佳策略1",
  "charset": "0123456789",
  "length": "4"
}
```

### 3. 图片识别（文件上传）
```
POST /api/recognize_upload
Content-Type: multipart/form-data

file: captcha.png
strategy: 最佳策略1
charset: 0123456789
length: 4
```

## 💻 调用示例

### Python
```python
import requests
import base64

# 识别图片
response = requests.post("http://localhost:8000/api/recognize", json={
    "image_base64": base64_str,
    "strategy_name": "最佳策略1"
})
result = response.json()
print(result['result'])  # ABCD
```

### JavaScript
```javascript
const response = await fetch('http://localhost:8000/api/recognize', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        image_base64: imageData,
        strategy_name: '最佳策略1'
    })
});
const result = await response.json();
console.log(result.result);
```

### cURL
```bash
curl -X POST http://localhost:8000/api/recognize_upload \
  -F "file=@captcha.png" \
  -F "strategy=最佳策略1"
```

更多示例请查看 `API使用文档.md` 和 `api_client_example.py`

## 🎯 完整使用流程

```
1. 准备验证码样本（至少4张，包含不同类型）
       ↓
2. 运行 main.py 上传样本并输入正确答案
       ↓
3. 点击"开始链式测试"查找最佳策略
       ↓
4. 测试完成后点击"保存最佳参数"
       ↓
5. 运行 启动API服务.bat
       ↓
6. 打开 http://localhost:8000 在线测试
       ↓
7. 在代码中调用API进行识别
```

## 📝 常见问题

### Q: 启动后提示"没有可用的识别策略"？
**A:** 请先运行 `main.py` 进行暴力测试并保存最佳参数。

### Q: 识别率不高怎么办？
**A:** 增加测试样本数量和多样性，使用快速链式测试多轮测试。

### Q: 如何修改服务端口？
**A:** 编辑 `api_service.py` 最后一行，修改 `port=8000` 为其他端口。

### Q: 支持部署到服务器吗？
**A:** 支持，建议使用Docker或gunicorn+supervisor部署。

## 🔧 技术栈

- **FastAPI**: 高性能Web框架
- **ddddocr**: 验证码识别引擎
- **OpenCV**: 图像预处理
- **PIL/Pillow**: 图像处理

## 📞 技术支持

- QQ群: 330876095
- 网址: 58api.com

## 📄 许可证

本项目仅供学习交流使用
