# -*- coding: utf-8 -*-
"""
配置管理模块 - 支持多参数保存
"""

import json
import os
from datetime import datetime


class ConfigManager:
    """配置管理器 - 支持保存多个参数配置"""

    def __init__(self, config_dir=None):
        if config_dir is None:
            import sys
            if getattr(sys, 'frozen', False):
                config_dir = os.path.dirname(sys.executable)
            else:
                config_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_dir = config_dir
        self.config_file = os.path.join(config_dir, "config.json")
        self.params_file = os.path.join(config_dir, "saved_params.json")

    def save_test_config(self, image_paths, answers, ocr_charset="", ocr_length="", thread_count=8, batch_thread_count=8):
        """保存测试配置（图片路径、答案、OCR设置及线程数）"""
        config = {
            "image_paths": image_paths,
            "answers": answers,
            "ocr_charset": ocr_charset,
            "ocr_length": ocr_length,
            "thread_count": thread_count,
            "batch_thread_count": batch_thread_count
        }
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def load_test_config(self):
        """加载测试配置"""
        if not os.path.exists(self.config_file):
            return None, None, "", "", 8, 8
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                config = json.load(f)
            
            # 兼容旧版本：如果是列表（旧格式），返回默认值
            if isinstance(config, list):
                return [], [], "", "", 8, 8
                
            return (config.get("image_paths", []),
                    config.get("answers", []),
                    config.get("ocr_charset", ""),
                    config.get("ocr_length", ""),
                    config.get("thread_count", 8),
                    config.get("batch_thread_count", 8))
        except Exception:
            return None, None, "", "", 8, 8


    def _load_all_params(self):
        """加载所有保存的参数"""
        if not os.path.exists(self.params_file):
            return {"params_list": [], "current_index": 0}
        try:
            with open(self.params_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"params_list": [], "current_index": 0}

    def _save_all_params(self, data):
        """保存所有参数"""
        with open(self.params_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save_best_params(self, method_name, method_info, custom_name=None):
        """
        保存最佳参数（追加到列表）
        method_name: 方法名称
        method_info: 方法详细信息
        custom_name: 自定义名称（可选）
        """
        import random
        import string

        data = self._load_all_params()

        # 生成保存名称
        if custom_name:
            save_name = custom_name
        else:
            timestamp = datetime.now().strftime("%m-%d %H:%M")
            score = method_info.get("score", 0)
            save_name = f"{method_name[:20]} ({score*100:.0f}%) - {timestamp}"

        # 生成随机API token（如果没有的话）
        if "api_token" not in method_info:
            api_token = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
            method_info["api_token"] = api_token

        new_param = {
            "save_name": save_name,
            "method_name": method_name,
            "method_info": method_info,
            "created_at": datetime.now().isoformat()
        }

        data["params_list"].append(new_param)
        data["current_index"] = len(data["params_list"]) - 1

        self._save_all_params(data)
        return save_name

    def get_all_saved_params(self):
        """
        获取所有保存的参数列表
        返回: [(索引, 保存名称, 方法名称, 匹配率), ...]
        """
        data = self._load_all_params()
        result = []
        for i, param in enumerate(data.get("params_list", [])):
            save_name = param.get("save_name", f"参数{i+1}")
            method_name = param.get("method_name", "未知")
            score = param.get("method_info", {}).get("score", 0)
            result.append((i, save_name, method_name, score))
        return result

    def get_param_by_index(self, index):
        """
        根据索引获取参数
        返回: {"method_name": ..., "method_info": ...} 或 None
        """
        data = self._load_all_params()
        params_list = data.get("params_list", [])
        if 0 <= index < len(params_list):
            return params_list[index]
        return None

    def delete_param(self, index):
        """删除指定索引的参数"""
        data = self._load_all_params()
        params_list = data.get("params_list", [])
        if 0 <= index < len(params_list):
            params_list.pop(index)
            data["params_list"] = params_list
            if data["current_index"] >= len(params_list):
                data["current_index"] = max(0, len(params_list) - 1)
            self._save_all_params(data)
            return True
        return False

    def set_current_param(self, index):
        """设置当前使用的参数索引"""
        data = self._load_all_params()
        if 0 <= index < len(data.get("params_list", [])):
            data["current_index"] = index
            self._save_all_params(data)

    def get_current_param(self):
        """获取当前选中的参数"""
        data = self._load_all_params()
        index = data.get("current_index", 0)
        return self.get_param_by_index(index)

    def load_best_params(self):
        """兼容旧接口：获取当前参数"""
        return self.get_current_param()

    def get_params_count(self):
        """获取保存的参数数量"""
        data = self._load_all_params()
        return len(data.get("params_list", []))

    def ensure_api_tokens(self):
        """确保所有参数都有api_token，没有则生成"""
        import random
        import string

        data = self._load_all_params()
        updated = False

        for param in data.get("params_list", []):
            method_info = param.get("method_info", {})
            if "api_token" not in method_info:
                api_token = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
                method_info["api_token"] = api_token
                updated = True
                print(f"  - 为策略 '{param.get('save_name')}' 生成API token: {api_token}")

        if updated:
            self._save_all_params(data)
            print("✓ API token已保存")
        else:
            print("✓ 所有策略的API token已存在")
        return updated
