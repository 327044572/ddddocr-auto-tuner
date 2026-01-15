# -*- coding: utf-8 -*-
"""
验证码识别API客户端示例
使用API服务识别验证码
"""

import requests
import base64
import os


class CaptchaRecognizer:
    """验证码识别客户端"""
    
    def __init__(self, base_url="http://localhost:8000"):
        """
        初始化客户端
        
        Args:
            base_url: API服务地址，默认 http://localhost:8000
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def get_strategies(self):
        """
        获取所有保存的策略列表
        
        Returns:
            dict: 包含策略列表的字典
        """
        try:
            response = self.session.get(f"{self.base_url}/api/strategies")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {
                "success": False,
                "message": f"获取策略列表失败: {str(e)}"
            }
    
    def recognize_base64(self, image_base64, strategy_name=None, charset="", length=""):
        """
        使用Base64编码的图片进行识别
        
        Args:
            image_base64: base64编码的图片数据
            strategy_name: 策略名称，默认使用第一个
            charset: 字符范围限制
            length: 识别长度限制
        
        Returns:
            dict: 识别结果
        """
        try:
            data = {
                "image_base64": image_base64
            }
            if strategy_name:
                data["strategy_name"] = strategy_name
            if charset:
                data["charset"] = charset
            if length:
                data["length"] = length
            
            response = self.session.post(f"{self.base_url}/api/recognize", json=data)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {
                "success": False,
                "result": "",
                "strategy_used": "",
                "message": f"识别失败: {str(e)}"
            }
    
    def recognize_file(self, file_path, strategy_name=None, charset="", length=""):
        """
        使用图片文件进行识别
        
        Args:
            file_path: 图片文件路径
            strategy_name: 策略名称，默认使用第一个
            charset: 字符范围限制
            length: 识别长度限制
        
        Returns:
            dict: 识别结果
        """
        if not os.path.exists(file_path):
            return {
                "success": False,
                "result": "",
                "strategy_used": "",
                "message": f"文件不存在: {file_path}"
            }
        
        try:
            with open(file_path, "rb") as f:
                files = {"file": f}
                data = {}
                if strategy_name:
                    data["strategy"] = strategy_name
                if charset:
                    data["charset"] = charset
                if length:
                    data["length"] = length
                
                response = self.session.post(
                    f"{self.base_url}/api/recognize_upload",
                    files=files,
                    data=data
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            return {
                "success": False,
                "result": "",
                "strategy_used": "",
                "message": f"识别失败: {str(e)}"
            }
    
    def recognize_image(self, pil_image, strategy_name=None, charset="", length=""):
        """
        使用PIL Image对象进行识别
        
        Args:
            pil_image: PIL.Image对象
            strategy_name: 策略名称，默认使用第一个
            charset: 字符范围限制
            length: 识别长度限制
        
        Returns:
            dict: 识别结果
        """
        try:
            import io
            buf = io.BytesIO()
            pil_image.save(buf, format='PNG')
            image_bytes = buf.getvalue()
            image_base64 = base64.b64encode(image_bytes).decode()
            
            return self.recognize_base64(image_base64, strategy_name, charset, length)
        except Exception as e:
            return {
                "success": False,
                "result": "",
                "strategy_used": "",
                "message": f"识别失败: {str(e)}"
            }


# ============ 使用示例 ============

def example_basic():
    """基础使用示例"""
    print("=" * 60)
    print("基础使用示例")
    print("=" * 60)
    
    # 初始化客户端
    recognizer = CaptchaRecognizer("http://localhost:8000")
    
    # 1. 获取策略列表
    print("\n1. 获取策略列表:")
    strategies = recognizer.get_strategies()
    if strategies["success"]:
        print(f"  ✓ 共 {strategies['total']} 个策略可用")
        for idx, strategy in enumerate(strategies["strategies"][:3], 1):
            print(f"    {idx}. {strategy['name']} ({strategy['score_percent']})")
    else:
        print(f"  ✗ {strategies['message']}")
        return
    
    # 2. 使用文件识别
    print("\n2. 使用文件识别:")
    test_image = "captcha.png"
    if os.path.exists(test_image):
        result = recognizer.recognize_file(test_image)
        if result["success"]:
            print(f"  ✓ 识别成功: {result['result']}")
            print(f"  使用策略: {result['strategy_used']}")
        else:
            print(f"  ✗ {result['message']}")
    else:
        print(f"  提示: 请将验证码图片命名为 {test_image} 并放在同一目录")


def example_batch():
    """批量识别示例"""
    print("\n" + "=" * 60)
    print("批量识别示例")
    print("=" * 60)
    
    recognizer = CaptchaRecognizer()
    
    # 批量识别
    print("\n批量识别文件夹中的验证码:")
    folder = "captcha_images"
    if os.path.exists(folder):
        files = [f for f in os.listdir(folder) 
                if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]
        
        print(f"  找到 {len(files)} 张图片\n")
        
        success_count = 0
        for filename in files[:5]:  # 最多显示5个
            file_path = os.path.join(folder, filename)
            result = recognizer.recognize_file(file_path)
            
            if result["success"]:
                print(f"  ✓ {filename}: {result['result']}")
                success_count += 1
            else:
                print(f"  ✗ {filename}: {result['message']}")
        
        if len(files) > 5:
            print(f"  ... 还有 {len(files)-5} 张图片")
        
        print(f"\n  成功率: {success_count}/{len(files)} ({success_count/len(files)*100:.1f}%)")
    else:
        print(f"  提示: 请创建文件夹 {folder} 并放入验证码图片")


def example_with_charset():
    """带字符限制的识别示例"""
    print("\n" + "=" * 60)
    print("带字符限制的识别示例")
    print("=" * 60)
    
    recognizer = CaptchaRecognizer()
    
    print("\n识别纯数字验证码（字符集：0123456789）:")
    
    test_image = "captcha.png"
    if os.path.exists(test_image):
        # 限制字符集为数字
        result = recognizer.recognize_file(
            test_image,
            charset="0123456789",
            length="4"  # 限制长度为4
        )
        
        if result["success"]:
            print(f"  ✓ 识别结果: {result['result']}")
            print(f"  说明: 已过滤非数字字符")
        else:
            print(f"  ✗ {result['message']}")
    else:
        print(f"  提示: 请将验证码图片命名为 {test_image}")


def example_auto_strategy():
    """自动选择最佳策略"""
    print("\n" + "=" * 60)
    print("自动选择最佳策略")
    print("=" * 60)
    
    recognizer = CaptchaRecognizer()
    
    # 获取所有策略
    strategies = recognizer.get_strategies()
    
    if not strategies["success"]:
        print(f"  ✗ {strategies['message']}")
        return
    
    # 找到匹配率最高的策略
    best_strategy = max(strategies["strategies"], key=lambda x: x["score"])
    
    print(f"\n最佳策略: {best_strategy['name']}")
    print(f"匹配率: {best_strategy['score_percent']}")
    print(f"处理方法: {best_strategy['method']}")
    
    # 使用最佳策略识别
    test_image = "captcha.png"
    if os.path.exists(test_image):
        result = recognizer.recognize_file(test_image, best_strategy["name"])
        if result["success"]:
            print(f"\n识别结果: {result['result']}")
        else:
            print(f"\n识别失败: {result['message']}")


if __name__ == "__main__":
    # 检查API服务是否可用
    try:
        test_conn = requests.get("http://localhost:8000/api/strategies", timeout=3)
    except:
        print("=" * 60)
        print("错误: 无法连接到API服务")
        print("=" * 60)
        print("\n请先启动API服务:")
        print("  1. 双击运行: 启动API服务.bat")
        print("  2. 或执行命令: python api_service.py")
        print("\n启动后重新运行本程序")
        print("=" * 60)
        exit(1)
    
    # 运行示例
    example_basic()
    example_batch()
    example_with_charset()
    example_auto_strategy()
    
    print("\n" + "=" * 60)
    print("示例运行完成")
    print("=" * 60)
