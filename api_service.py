# -*- coding: utf-8 -*-
"""
验证码识别Web API服务
支持调用保存的最佳策略进行识别
"""

from fastapi import FastAPI, File, UploadFile, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional
import base64
import io
import os
import random
import string
from PIL import Image
from image_handler import ImageHandler, process_base64_image
from config_manager import ConfigManager
import ddddocr

app = FastAPI(title="验证码识别API", description="使用最佳策略识别验证码")

app = FastAPI(title="验证码识别API", description="使用最佳策略识别验证码")


def generate_api_token():
    """生成随机API token"""
    import random
    import string
    return ''.join(random.choices(string.ascii_letters + string.digits, k=8))

# 初始化配置管理器
config_manager = ConfigManager()

# 全局OCR实例（单例模式）
_ocr = None
_ocr_lock = None

def get_ocr():
    """获取OCR实例（单例）"""
    global _ocr
    if _ocr is None:
        _ocr = ddddocr.DdddOcr(show_ad=False)
    return _ocr


def convert_strategy_to_params(strategy):
    """
    将保存的策略转换为image_handler需要的参数格式
    
    Args:
        strategy: method_info字典
        
    Returns:
        符合process_base64_image格式的params字典
    """
    is_chain = strategy.get("is_chain", False)
    
    if is_chain:
        return {
            "type": "chain",
            "chain": strategy.get("method_chain", [])
        }
    else:
        return {
            "type": "single",
            "method_name": strategy.get("method_name", ""),
            "func_name": strategy.get("func_name"),
            "func_params": strategy.get("func_params", {})
        }


class RecognizeRequest(BaseModel):
    """识别请求模型"""
    image_base64: str  # base64编码的图片
    strategy_name: Optional[str] = None  # 策略名称（可选，默认使用第一个）
    charset: str = ""  # 字符范围限制
    length: str = ""  # 识别长度限制


class RecognizeResponse(BaseModel):
    """识别响应模型"""
    success: bool
    result: str
    strategy_used: str
    message: str


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """主页 - API文档和使用说明"""
    # 获取所有保存的策略
    strategies = []
    try:
        params_list = config_manager.get_all_saved_params()
        for idx, save_name, method_name, score in params_list:
            param = config_manager.get_param_by_index(idx)
            if param:
                method_info = param.get("method_info", {})
                # 直接从配置文件读取token，不重新生成
                api_token = method_info.get("api_token", "")
                if api_token:
                    api_url = f"/api/recognize/{api_token}"
                    strategies.append({
                        "index": idx,
                        "name": save_name,
                        "method": method_name,
                        "score": f"{score*100:.1f}%",
                        "is_chain": method_info.get("is_chain", False),
                        "charset": method_info.get("ocr_charset", ""),
                        "length": method_info.get("ocr_length", ""),
                        "api_token": api_token,
                        "api_url": f"http://localhost:8000{api_url}"
                    })
    except Exception as e:
        pass

    return templates.TemplateResponse("index.html", {
        "request": request,
        "strategies": strategies,
        "total_strategies": len(strategies)
    })


@app.get("/api/strategies")
async def get_strategies():
    """获取所有保存的策略列表"""
    try:
        params_list = config_manager.get_all_saved_params()
        strategies = []
        for idx, save_name, method_name, score in params_list:
            param = config_manager.get_param_by_index(idx)
            if param:
                method_info = param.get("method_info", {})
                api_token = method_info.get("api_token", "")
                api_url = f"/api/recognize/{api_token}" if api_token else ""
                strategies.append({
                    "index": idx,
                    "name": save_name,
                    "method": method_name,
                    "score": score,
                    "score_percent": f"{score*100:.1f}%",
                    "is_chain": method_info.get("is_chain", False),
                    "charset": method_info.get("ocr_charset", ""),
                    "length": method_info.get("ocr_length", ""),
                    "api_token": api_token,
                    "api_url": f"http://localhost:8000{api_url}" if api_url else "",
                    "method_info": method_info
                })

        return {
            "success": True,
            "total": len(strategies),
            "strategies": strategies
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"获取策略列表失败: {str(e)}"
        }


@app.post("/api/recognize")
async def recognize(request: RecognizeRequest):
    """识别接口（接收base64）"""
    try:
        # 1. 获取策略
        strategy = None
        strategy_name = ""
        
        if request.strategy_name:
            # 根据名称查找
            params_list = config_manager.get_all_saved_params()
            for idx, save_name, method_name, score in params_list:
                if save_name == request.strategy_name:
                    param = config_manager.get_param_by_index(idx)
                    if param:
                        strategy = param.get("method_info", {})
                        strategy_name = save_name
                        break
        else:
            # 使用第一个策略
            params_list = config_manager.get_all_saved_params()
            if params_list:
                idx, save_name, method_name, score = params_list[0]
                param = config_manager.get_param_by_index(idx)
                if param:
                    strategy = param.get("method_info", {})
                    strategy_name = save_name
        
        if not strategy:
            return {
                "success": False,
                "result": "",
                "strategy_used": "",
                "message": "未找到可用策略，请先在暴力测试工具中保存策略"
            }
        
        # 2. 转换策略格式
        params = convert_strategy_to_params(strategy)
        
        # 3. 处理图片
        processed_image = process_base64_image(request.image_base64, params)

        # 4. OCR识别
        ocr = get_ocr()
        
        # 处理OCR设置
        if strategy.get("ocr_charset"):
            ocr.set_ranges(strategy["ocr_charset"])
        elif request.charset:
            ocr.set_ranges(request.charset)
        
        # 转为字节
        if isinstance(processed_image, str):
            img_bytes = base64.b64decode(processed_image)
        else:
            buf = io.BytesIO()
            processed_image.save(buf, format='PNG')
            img_bytes = buf.getvalue()
        
        result = ocr.classification(img_bytes)
        
        # 应用长度限制
        length_limit = strategy.get("ocr_length") or request.length
        if length_limit:
            try:
                length = int(length_limit)
                if length > 0:
                    result = result[:length]
            except ValueError:
                pass
        
        return {
            "success": True,
            "result": result,
            "strategy_used": strategy_name,
            "message": "识别成功"
        }
    
    except Exception as e:
        return {
            "success": False,
            "result": "",
            "strategy_used": "",
            "message": f"识别失败: {str(e)}"
        }


@app.post("/api/recognize/{token}")
async def recognize_with_token(token: str, request: RecognizeRequest):
    """识别接口（使用随机token）"""
    try:
        # 根据token查找对应的策略
        params_list = config_manager.get_all_saved_params()
        strategy = None
        strategy_name = ""
        
        # 遍历所有策略查找匹配的token
        for idx, save_name, method_name, score in params_list:
            param = config_manager.get_param_by_index(idx)
            if param:
                method_info = param.get("method_info", {})
                if method_info.get("api_token") == token:
                    strategy = method_info
                    strategy_name = save_name
                    break
        
        if not strategy:
            return {
                "success": False,
                "result": "",
                "strategy_used": "",
                "message": "无效的API token"
            }

        # 2. 转换策略格式
        params = convert_strategy_to_params(strategy)

        # 3. 处理图片
        processed_image = process_base64_image(request.image_base64, params)

        # 4. OCR识别
        ocr = get_ocr()

        # 处理OCR设置
        if strategy.get("ocr_charset"):
            ocr.set_ranges(strategy["ocr_charset"])
        elif request.charset:
            ocr.set_ranges(request.charset)

        # 转为字节
        if isinstance(processed_image, str):
            img_bytes = base64.b64decode(processed_image)
        else:
            buf = io.BytesIO()
            processed_image.save(buf, format='PNG')
            img_bytes = buf.getvalue()

        result = ocr.classification(img_bytes)

        # 应用长度限制
        length_limit = strategy.get("ocr_length") or request.length
        if length_limit:
            try:
                length = int(length_limit)
                if length > 0:
                    result = result[:length]
            except ValueError:
                pass

        return {
            "success": True,
            "result": result,
            "strategy_used": strategy_name,
            "message": "识别成功"
        }

    except Exception as e:
        return {
            "success": False,
            "result": "",
            "strategy_used": "",
            "message": f"识别失败: {str(e)}"
        }


@app.post("/api/recognize_upload")
async def recognize_upload(
    file: UploadFile = File(...),
    strategy: str = Form(None),
    charset: str = Form(""),
    length: str = Form("")
):
    """识别接口（接收文件上传）"""
    try:
        # 读取文件
        contents = await file.read()
        
        # 转为base64
        image_base64 = base64.b64encode(contents).decode('utf-8')
        
        # 调用识别接口
        request_data = RecognizeRequest(
            image_base64=image_base64,
            strategy_name=strategy,
            charset=charset,
            length=length
        )
        
        return await recognize(request_data)
    
    except Exception as e:
        return {
            "success": False,
            "result": "",
            "strategy_used": "",
            "message": f"文件处理失败: {str(e)}"
        }


# 挂载静态文件和模板
templates = Jinja2Templates(directory="templates")


if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print("验证码识别API服务启动中...")
    print("=" * 60)

    # 确保所有策略都有API token
    try:
        updated = config_manager.ensure_api_tokens()
        if updated:
            print("✓ 已为所有策略生成API token")
    except Exception as e:
        print(f"⚠ 生成API token时出错: {e}")

    # 检查是否有保存的策略
    try:
        params_list = config_manager.get_all_saved_params()
        if params_list:
            print(f"✓ 已加载 {len(params_list)} 个识别策略")
        else:
            print("⚠ 警告: 当前没有保存的策略，请先运行暴力测试工具保存策略")
    except:
        print("⚠ 警告: 未能加载策略")

    print("=" * 60)
    print("访问地址: http://localhost:8000")
    print("API文档: http://localhost:8000/docs")
    print("=" * 60)

    uvicorn.run(app, host="0.0.0.0", port=8000)
