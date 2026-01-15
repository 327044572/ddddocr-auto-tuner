# -*- coding: utf-8 -*-
import os
# 【重要修复】在导入任何重型库之前设置环境变量
# 强制底层运算库（OpenBLAS, MKL, OpenMP）只使用单线程
# 配合 Python 的 ThreadPoolExecutor 实现真正的多核调度，避免CPU满载卡死
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

"""
验证码暴力测试工具 - GUI界面
支持上传4张验证码图片，输入正确答案，多线程暴力测试最佳预处理参数
使用字符匹配率评分，实时显示最佳结果
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import threading
import os
import sys
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from brute_tester import BruteTester, format_results, format_chain_results
from config_manager import ConfigManager
from batch_recognizer import BatchRecognizer, format_batch_results
from image_processor import generate_all_methods, get_method_by_name


class CaptchaTesterGUI:
    """验证码暴力测试GUI"""

    def __init__(self, root):
        self.root = root
        self.root.title("验证码识别参数暴力测试工具 - QQ群: 330876095 - 网址: 58api.com")
        self.root.geometry("1000x900")
        self.root.resizable(True, True)

        # 动态图片列表
        self.images = []
        self.image_paths = []
        self.photo_images = []
        self.answer_vars = []
        self.preview_labels = []
        self.path_labels = []
        self.row_frames = []

        self.tester = None
        self.test_thread = None
        self.config_manager = ConfigManager()
        self.batch_recognizer = None
        self.current_best_result = None
        self.current_chain_result = None
        
        # UI刷新频率控制
        self.last_update_time = 0

        self._create_widgets()
        self._load_config()

        # 显示方法总数
        total_methods = len(generate_all_methods())
        self.method_count_label.configure(text=f"共 {total_methods} 种预处理方法")

    def _create_widgets(self):
        """创建界面"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.test_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.test_frame, text="暴力测试")

        self.batch_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.batch_frame, text="批量识别")

        self._create_test_tab()
        self._create_batch_tab()

    def _create_test_tab(self):
        """创建暴力测试选项卡"""
        main_frame = ttk.Frame(self.test_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = ttk.Label(title_frame, text="验证码识别参数暴力测试 - QQ群: 330876095 - 网址: 58api.com",
                  font=("微软雅黑", 12, "bold"))
        title_label.pack(side=tk.LEFT)

        open_web_btn = ttk.Button(title_frame, text="🌐 打开API网页",
                                  command=self._open_api_web)
        open_web_btn.pack(side=tk.RIGHT, padx=(0, 5))

        stop_api_btn = ttk.Button(title_frame, text="🛑 关闭API",
                                   command=self._stop_api_server)
        stop_api_btn.pack(side=tk.RIGHT, padx=(0, 5))

        start_api_btn = ttk.Button(title_frame, text="🚀 启动API",
                                    command=self._start_api_server)
        start_api_btn.pack(side=tk.RIGHT)

        self.method_count_label = ttk.Label(title_frame, text="", foreground="gray")
        self.method_count_label.pack(side=tk.RIGHT)

        # 上传区域（带滚动条）
        upload_outer_frame = ttk.LabelFrame(main_frame, text="上传验证码图片（输入正确答案用于计算匹配率）", padding="10")
        upload_outer_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 添加/删除按钮
        btn_row = ttk.Frame(upload_outer_frame)
        btn_row.pack(fill=tk.X, pady=(0, 5))

        ttk.Button(btn_row, text="+ 添加图片", command=self._add_image_row).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="- 删除最后一个", command=self._remove_last_row).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="批量添加", command=self._batch_add_images).pack(side=tk.LEFT)

        self.image_count_label = ttk.Label(btn_row, text="已添加: 0 张", foreground="blue")
        self.image_count_label.pack(side=tk.RIGHT)

        # 创建Canvas和滚动条
        canvas_frame = ttk.Frame(upload_outer_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.upload_canvas = tk.Canvas(canvas_frame, height=200)
        scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.upload_canvas.yview)

        self.upload_inner_frame = ttk.Frame(self.upload_canvas)

        self.upload_canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.upload_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas_window = self.upload_canvas.create_window((0, 0), window=self.upload_inner_frame, anchor=tk.NW)

        self.upload_inner_frame.bind("<Configure>", self._on_frame_configure)
        self.upload_canvas.bind("<Configure>", self._on_canvas_configure)

        # 绑定鼠标滚轮
        self.upload_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # 配置按钮
        config_frame = ttk.Frame(main_frame)
        config_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(config_frame, text="保存配置",
                   command=self._save_config).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(config_frame, text="加载配置",
                   command=self._load_config).pack(side=tk.LEFT, padx=(0, 20))

        ttk.Label(config_frame, text="并行线程数:").pack(side=tk.LEFT)
        self.thread_var = tk.StringVar(value="8")  # 默认值改为8
        ttk.Spinbox(config_frame, from_=1, to=32, width=5,  # 上限改为32
                    textvariable=self.thread_var).pack(side=tk.LEFT, padx=(5, 0))

        # OCR设置区域
        ocr_frame = ttk.LabelFrame(main_frame, text="OCR识别设置", padding="5")
        ocr_frame.pack(fill=tk.X, pady=(0, 10))

        ocr_row1 = ttk.Frame(ocr_frame)
        ocr_row1.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(ocr_row1, text="字符范围:").pack(side=tk.LEFT)
        self.charset_var = tk.StringVar(value="")
        charset_entry = ttk.Entry(ocr_row1, textvariable=self.charset_var, width=30)
        charset_entry.pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(ocr_row1, text="(留空=不限制，如: 0123456789+-*/)", foreground="gray").pack(side=tk.LEFT, padx=(5, 0))

        ocr_row2 = ttk.Frame(ocr_frame)
        ocr_row2.pack(fill=tk.X)

        ttk.Label(ocr_row2, text="识别长度:").pack(side=tk.LEFT)
        self.ocr_length_var = tk.StringVar(value="")
        length_entry = ttk.Entry(ocr_row2, textvariable=self.ocr_length_var, width=10)
        length_entry.pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(ocr_row2, text="(留空=不限制，如: 4 表示只取前4位)", foreground="gray").pack(side=tk.LEFT, padx=(5, 0))

        # 测试按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        self.chain_btn = ttk.Button(btn_frame, text="开始链式叠加测试",
                                    command=self._start_chain_test)
        self.chain_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.stop_btn = ttk.Button(btn_frame, text="停止并获取最佳",
                                   command=self._stop_test, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.clear_btn = ttk.Button(btn_frame, text="清空所有",
                                    command=self._clear_all)
        self.clear_btn.pack(side=tk.LEFT, padx=(0, 20))

        self.save_best_btn = ttk.Button(btn_frame, text="保存最佳参数",
                                        command=self._save_best_params,
                                        state=tk.DISABLED)
        self.save_best_btn.pack(side=tk.LEFT)

        # 链式测试轮次设置
        round_frame = ttk.Frame(main_frame)
        round_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(round_frame, text="链式测试最大轮次:").pack(side=tk.LEFT)
        self.max_rounds_var = tk.StringVar(value="5")
        ttk.Spinbox(round_frame, from_=1, to=10, width=5,
                    textvariable=self.max_rounds_var).pack(side=tk.LEFT, padx=(5, 0))

        self.round_info_label = ttk.Label(round_frame, text="", foreground="blue")
        self.round_info_label.pack(side=tk.LEFT, padx=(20, 0))

        # 实时最佳结果显示
        best_frame = ttk.LabelFrame(main_frame, text="实时最佳结果", padding="10")
        best_frame.pack(fill=tk.X, pady=(0, 10))

        # 左侧文字信息
        best_info_frame = ttk.Frame(best_frame)
        best_info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.best_method_label = ttk.Label(best_info_frame, text="方法/处理链: 等待测试...",
                                           font=("微软雅黑", 11))
        self.best_method_label.pack(anchor=tk.W)

        self.best_score_label = ttk.Label(best_info_frame, text="匹配率: 0%",
                                          font=("微软雅黑", 11, "bold"),
                                          foreground="green")
        self.best_score_label.pack(anchor=tk.W)

        # 右侧图片预览
        preview_outer_frame = ttk.Frame(best_frame)
        preview_outer_frame.pack(side=tk.RIGHT, padx=(20, 0))

        ttk.Label(preview_outer_frame, text="处理效果预览:").pack(anchor=tk.W)

        self.preview_container = ttk.Frame(preview_outer_frame)
        self.preview_container.pack()

        # 原图预览
        orig_frame = ttk.Frame(self.preview_container)
        orig_frame.pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(orig_frame, text="原图").pack()
        self.orig_preview_label = ttk.Label(orig_frame, text="无", background="#f0f0f0",
                                            width=15, anchor=tk.CENTER)
        self.orig_preview_label.pack()

        # 处理后预览
        proc_frame = ttk.Frame(self.preview_container)
        proc_frame.pack(side=tk.LEFT)
        ttk.Label(proc_frame, text="处理后").pack()
        self.proc_preview_label = ttk.Label(proc_frame, text="无", background="#f0f0f0",
                                            width=15, anchor=tk.CENTER)
        self.proc_preview_label.pack()

        # 保存预览图片引用
        self.orig_preview_photo = None
        self.proc_preview_photo = None

        # 进度
        progress_frame = ttk.LabelFrame(main_frame, text="测试进度", padding="10")
        progress_frame.pack(fill=tk.X, pady=(0, 10))

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                            maximum=100)
        self.progress_bar.pack(fill=tk.X)

        self.current_method_label = ttk.Label(progress_frame, text="")
        self.current_method_label.pack(anchor=tk.W, pady=(5, 0))

        # 结果
        result_frame = ttk.LabelFrame(main_frame, text="测试结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)

        self.result_text = tk.Text(result_frame, height=12, font=("Consolas", 10))
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL,
                                  command=self.result_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.configure(yscrollcommand=scrollbar.set)

    def _create_batch_tab(self):
        """创建批量识别选项卡"""
        main_frame = ttk.Frame(self.batch_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="批量验证码识别",
                  font=("微软雅黑", 14, "bold")).pack(pady=(0, 10))

        # 参数选择区域
        param_frame = ttk.LabelFrame(main_frame, text="选择识别参数", padding="10")
        param_frame.pack(fill=tk.X, pady=(0, 10))

        param_row = ttk.Frame(param_frame)
        param_row.pack(fill=tk.X)

        ttk.Label(param_row, text="已保存的参数:").pack(side=tk.LEFT)

        self.param_combo_var = tk.StringVar()
        self.param_combo = ttk.Combobox(param_row, textvariable=self.param_combo_var,
                                        state="readonly", width=50)
        self.param_combo.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

        ttk.Button(param_row, text="刷新", command=self._refresh_params_list).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(param_row, text="删除", command=self._delete_selected_param).pack(side=tk.LEFT, padx=(5, 0))

        # 当前选中参数详情
        self.param_detail_label = ttk.Label(param_frame, text="请选择一个参数", foreground="gray")
        self.param_detail_label.pack(anchor=tk.W, pady=(10, 0))

        # 参数代码显示区域 (新增)
        code_frame = ttk.LabelFrame(param_frame, text="参数代码 (可直接复制到 image_handler 使用)", padding="5")
        code_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        self.param_code_text = tk.Text(code_frame, height=6, font=("Consolas", 9))
        self.param_code_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        code_scroll = ttk.Scrollbar(code_frame, orient=tk.VERTICAL, command=self.param_code_text.yview)
        code_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.param_code_text.configure(yscrollcommand=code_scroll.set)

        self._refresh_params_list()
        self.param_combo.bind("<<ComboboxSelected>>", self._on_param_selected)

        # 文件夹选择
        folder_frame = ttk.LabelFrame(main_frame, text="选择验证码文件夹", padding="10")
        folder_frame.pack(fill=tk.X, pady=(0, 10))

        folder_row = ttk.Frame(folder_frame)
        folder_row.pack(fill=tk.X)

        self.folder_path_var = tk.StringVar()
        ttk.Entry(folder_row, textvariable=self.folder_path_var, width=60).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(folder_row, text="浏览...",
                   command=self._select_folder).pack(side=tk.LEFT, padx=(10, 0))

        thread_frame = ttk.Frame(folder_frame)
        thread_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(thread_frame, text="并行线程数:").pack(side=tk.LEFT)
        self.batch_thread_var = tk.StringVar(value="8")  # 默认值改为8
        ttk.Spinbox(thread_frame, from_=1, to=32, width=5,  # 上限改为32
                    textvariable=self.batch_thread_var).pack(side=tk.LEFT, padx=(5, 0))

        # 批量识别OCR设置
        batch_ocr_frame = ttk.LabelFrame(main_frame, text="OCR识别设置", padding="5")
        batch_ocr_frame.pack(fill=tk.X, pady=(0, 10))

        batch_ocr_row1 = ttk.Frame(batch_ocr_frame)
        batch_ocr_row1.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(batch_ocr_row1, text="字符范围:").pack(side=tk.LEFT)
        self.batch_charset_var = tk.StringVar(value="")
        ttk.Entry(batch_ocr_row1, textvariable=self.batch_charset_var, width=30).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(batch_ocr_row1, text="(留空=不限制)", foreground="gray").pack(side=tk.LEFT, padx=(5, 0))

        batch_ocr_row2 = ttk.Frame(batch_ocr_frame)
        batch_ocr_row2.pack(fill=tk.X)

        ttk.Label(batch_ocr_row2, text="识别长度:").pack(side=tk.LEFT)
        self.batch_ocr_length_var = tk.StringVar(value="")
        ttk.Entry(batch_ocr_row2, textvariable=self.batch_ocr_length_var, width=10).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(batch_ocr_row2, text="(留空=不限制)", foreground="gray").pack(side=tk.LEFT, padx=(5, 0))

        # 按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        self.batch_start_btn = ttk.Button(btn_frame, text="开始批量识别",
                                          command=self._start_batch)
        self.batch_start_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.batch_stop_btn = ttk.Button(btn_frame, text="停止",
                                         command=self._stop_batch, state=tk.DISABLED)
        self.batch_stop_btn.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(btn_frame, text="导出结果",
                   command=self._export_results).pack(side=tk.LEFT)

        # 进度
        batch_progress_frame = ttk.LabelFrame(main_frame, text="识别进度", padding="10")
        batch_progress_frame.pack(fill=tk.X, pady=(0, 10))

        self.batch_progress_var = tk.DoubleVar(value=0)
        self.batch_progress_bar = ttk.Progressbar(batch_progress_frame,
                                                  variable=self.batch_progress_var,
                                                  maximum=100)
        self.batch_progress_bar.pack(fill=tk.X)

        self.batch_current_label = ttk.Label(batch_progress_frame, text="")
        self.batch_current_label.pack(anchor=tk.W, pady=(5, 0))

        # 结果展示区域（带图片）
        result_frame = ttk.LabelFrame(main_frame, text="识别结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)

        # 创建Canvas和滚动条用于显示结果
        result_canvas_frame = ttk.Frame(result_frame)
        result_canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.result_canvas = tk.Canvas(result_canvas_frame, height=300)
        result_scrollbar_y = ttk.Scrollbar(result_canvas_frame, orient=tk.VERTICAL,
                                           command=self.result_canvas.yview)
        result_scrollbar_x = ttk.Scrollbar(result_canvas_frame, orient=tk.HORIZONTAL,
                                           command=self.result_canvas.xview)

        self.result_inner_frame = ttk.Frame(self.result_canvas)

        self.result_canvas.configure(yscrollcommand=result_scrollbar_y.set,
                                     xscrollcommand=result_scrollbar_x.set)

        result_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        result_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.result_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.result_canvas_window = self.result_canvas.create_window((0, 0),
                                                                      window=self.result_inner_frame,
                                                                      anchor=tk.NW)

        self.result_inner_frame.bind("<Configure>", self._on_result_frame_configure)
        self.result_canvas.bind("<Configure>", self._on_result_canvas_configure)
        self.result_canvas.bind_all("<MouseWheel>", self._on_result_mousewheel)

        # 存储结果图片引用
        self.result_photo_images = []

    def _create_image_upload_row(self, parent, index):
        """创建图片上传行"""
        row_frame = ttk.Frame(parent)
        row_frame.pack(fill=tk.X, pady=5)

        ttk.Label(row_frame, text=f"验证码 {index + 1}:").pack(side=tk.LEFT)

        preview_frame = ttk.Frame(row_frame, width=120, height=50)
        preview_frame.pack(side=tk.LEFT, padx=(10, 0))
        preview_frame.pack_propagate(False)

        preview_label = ttk.Label(preview_frame, text="未上传",
                                  background="#f0f0f0", anchor=tk.CENTER)
        preview_label.pack(fill=tk.BOTH, expand=True)

        self.preview_labels.append(preview_label)

        ttk.Button(row_frame, text="选择图片",
                   command=lambda i=index: self._select_image(i)).pack(side=tk.LEFT, padx=(10, 0))

        ttk.Label(row_frame, text="正确答案:").pack(side=tk.LEFT, padx=(20, 0))
        answer_var = tk.StringVar()
        self.answer_vars.append(answer_var)
        ttk.Entry(row_frame, textvariable=answer_var, width=15).pack(side=tk.LEFT, padx=(5, 0))

        path_label = ttk.Label(row_frame, text="", foreground="gray")
        path_label.pack(side=tk.LEFT, padx=(10, 0))

        self.path_labels.append(path_label)
        self.row_frames.append(row_frame)

        # 添加对应的数据槽位
        self.images.append(None)
        self.image_paths.append("")
        self.photo_images.append(None)

        self._update_image_count()

    def _add_image_row(self):
        """添加一行图片上传"""
        index = len(self.images)
        self._create_image_upload_row(self.upload_inner_frame, index)

    def _remove_last_row(self):
        """删除最后一行"""
        if len(self.row_frames) == 0:
            return

        # 删除UI
        self.row_frames[-1].destroy()
        self.row_frames.pop()
        self.preview_labels.pop()
        self.path_labels.pop()
        self.answer_vars.pop()

        # 删除数据
        self.images.pop()
        self.image_paths.pop()
        self.photo_images.pop()

        self._update_image_count()

    def _batch_add_images(self):
        """批量添加图片"""
        file_paths = filedialog.askopenfilenames(
            title="选择多个验证码图片",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.gif *.bmp"), ("所有文件", "*.*")]
        )
        if file_paths:
            for file_path in file_paths:
                # 添加新行
                index = len(self.images)
                self._create_image_upload_row(self.upload_inner_frame, index)
                # 加载图片
                self._load_image(index, file_path)

    def _on_frame_configure(self, event):
        """更新滚动区域"""
        self.upload_canvas.configure(scrollregion=self.upload_canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """调整内部frame宽度"""
        self.upload_canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        """鼠标滚轮滚动"""
        self.upload_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _update_image_count(self):
        """更新图片计数"""
        valid_count = sum(1 for img in self.images if img is not None)
        total_count = len(self.images)
        self.image_count_label.configure(text=f"已添加: {valid_count}/{total_count} 张")

    def _select_image(self, index):
        """选择图片"""
        file_path = filedialog.askopenfilename(
            title=f"选择验证码图片 {index + 1}",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.gif *.bmp"), ("所有文件", "*.*")]
        )
        if file_path:
            self._load_image(index, file_path)

    def _load_image(self, index, file_path):
        """加载图片"""
        try:
            if not os.path.exists(file_path):
                return False

            image = Image.open(file_path)
            self.images[index] = image.copy()
            self.image_paths[index] = file_path

            preview_image = image.copy()
            preview_image.thumbnail((100, 40), Image.Resampling.LANCZOS)
            self.photo_images[index] = ImageTk.PhotoImage(preview_image)

            self.preview_labels[index].configure(image=self.photo_images[index], text="")

            filename = os.path.basename(file_path)
            if len(filename) > 20:
                filename = filename[:17] + "..."
            self.path_labels[index].configure(text=filename)

            self._update_image_count()
            return True
        except Exception as e:
            messagebox.showerror("错误", f"无法加载图片: {str(e)}")
            return False

    def _save_config(self):
        """保存配置"""
        answers = [var.get().strip() for var in self.answer_vars]
        ocr_charset = self.charset_var.get().strip()
        ocr_length = self.ocr_length_var.get().strip()
        thread_count = int(self.thread_var.get())
        batch_thread_count = int(self.batch_thread_var.get())
        
        self.config_manager.save_test_config(
            self.image_paths, 
            answers, 
            ocr_charset, 
            ocr_length,
            thread_count,
            batch_thread_count
        )
        messagebox.showinfo("成功", "配置已保存")

    def _load_config(self):
        """加载配置"""
        result = self.config_manager.load_test_config()
        if result[0] is None:
            return

        image_paths, answers, ocr_charset, ocr_length, thread_count, batch_thread_count = result

        # 加载OCR设置
        self.charset_var.set(ocr_charset)
        self.ocr_length_var.set(ocr_length)
        
        # 加载线程设置
        self.thread_var.set(str(thread_count))
        self.batch_thread_var.set(str(batch_thread_count))

        # 动态创建行并加载


        for i, (path, answer) in enumerate(zip(image_paths, answers)):
            # 如果行不够，添加新行
            if i >= len(self.images):
                self._create_image_upload_row(self.upload_inner_frame, i)

            if path and os.path.exists(path):
                self._load_image(i, path)
            if answer:
                self.answer_vars[i].set(answer)

    def _save_best_params(self):
        """保存最佳参数"""
        # 优先保存链式测试结果
        if self.current_chain_result:
            # 链式测试结果
            method_chain = self.current_chain_result.get("method_chain", [])
            chain_str = self.current_chain_result.get("chain_str", "")
            final_score = self.current_chain_result.get("final_score", 0)
            
            ocr_charset = self.charset_var.get().strip()
            ocr_length = self.ocr_length_var.get().strip()
            
            self.config_manager.save_best_params(chain_str, {
                "score": final_score,
                "score_percent": f"{final_score * 100:.1f}%",
                "is_chain": True,
                "method_chain": method_chain,
                "ocr_charset": ocr_charset,
                "ocr_length": ocr_length
            })
            messagebox.showinfo("成功", f"链式参数已保存: {chain_str}\n匹配率: {final_score * 100:.1f}%")
            self._refresh_params_list()
        elif self.current_best_result:
            # 单个方法结果（兼容旧数据）
            method_name = self.current_best_result[0]
            score = self.current_best_result[1]
            func_name = self.current_best_result[3] if len(self.current_best_result) > 3 else None
            func_params = self.current_best_result[4] if len(self.current_best_result) > 4 else {}
            ocr_charset = self.charset_var.get().strip()
            ocr_length = self.ocr_length_var.get().strip()
            self.config_manager.save_best_params(method_name, {
                "score": score,
                "score_percent": f"{score * 100:.1f}%",
                "func_name": func_name,
                "func_params": func_params,
                "ocr_charset": ocr_charset,
                "ocr_length": ocr_length
            })
            messagebox.showinfo("成功", f"最佳参数已保存: {method_name}\n匹配率: {score * 100:.1f}%")
            self._refresh_params_list()

    def _validate_inputs(self):
        """验证输入"""
        valid_count = sum(1 for img in self.images if img is not None)
        if valid_count == 0:
            messagebox.showwarning("警告", "请至少上传一张验证码图片")
            return False

        for i, (img, answer_var) in enumerate(zip(self.images, self.answer_vars)):
            if img is not None and not answer_var.get().strip():
                messagebox.showwarning("警告", f"请输入验证码 {i + 1} 的正确答案")
                return False
        return True



    def _start_chain_test(self):
        """开始链式叠加测试"""
        if not self._validate_inputs():
            return

        valid_images = []
        valid_answers = []
        for img, answer_var in zip(self.images, self.answer_vars):
            if img is not None:
                valid_images.append(img)
                valid_answers.append(answer_var.get().strip())

        self.chain_btn.configure(state=tk.DISABLED)
        self.chain_btn.configure(state=tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)
        self.save_best_btn.configure(state=tk.DISABLED)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "正在初始化链式叠加测试...\n")
        self.best_method_label.configure(text="处理链: 测试中...")
        self.best_score_label.configure(text="匹配率: 0%")
        self.round_info_label.configure(text="")

        thread_count = int(self.thread_var.get())
        max_rounds = int(self.max_rounds_var.get())
        ocr_charset = self.charset_var.get().strip()
        ocr_length = self.ocr_length_var.get().strip()
        self.tester = BruteTester(max_workers=thread_count,
                                  ocr_charset=ocr_charset,
                                  ocr_length=ocr_length)

        self.test_thread = threading.Thread(
            target=self._run_chain_test,
            args=(valid_images, valid_answers, max_rounds),
            daemon=True
        )
        self.test_thread.start()

    def _run_chain_test(self, images, answers, max_rounds):
        """运行链式测试"""
        try:
            print(f"开始链式测试，图片数量: {len(images)}, 最大轮次: {max_rounds}")
            results = self.tester.run_chain_test(
                images, answers,
                max_rounds=max_rounds,
                progress_callback=self._update_chain_progress
            )
            self.root.after(0, lambda: self._show_chain_results(results))
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"链式测试错误: {error_details}")
            self.root.after(0, lambda: self._show_error(f"{str(e)}\n\n{error_details}"))

    def _show_chain_results(self, results):
        """显示链式测试结果"""
        # 1. 优先恢复按钮状态，确保用户可以保存
        self.chain_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        self.save_best_btn.configure(state=tk.NORMAL)

        # 2. 保存结果数据
        self.current_chain_result = results

        # 3. 更新进度条和状态
        self.progress_var.set(100)
        self.round_info_label.configure(text="测试完成")

        # 4. 更新上方简报
        chain_str = results.get("chain_str", "")
        final_score = results.get("final_score", 0)
        if chain_str:
            self.best_method_label.configure(text=f"处理链: {chain_str}")
        else:
            self.best_method_label.configure(text=f"处理链: (无/原图)")
        self.best_score_label.configure(text=f"匹配率: {final_score * 100:.1f}%")

        # 5. 生成详细报告（带错误保护）
        try:
            formatted = format_chain_results(results)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, formatted)
        except Exception as e:
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"结果显示出错，但已保存结果数据。\n错误信息: {str(e)}")
            print(f"Format error: {e}")

    def _update_chain_progress(self, progress, current_method, best_chain, best_score, round_info):
        """更新链式测试进度"""
        import time
        now = time.time()
        # 限制刷新频率为 10fps (0.1s)，或者是100%完成时必须刷新
        if now - self.last_update_time > 0.1 or progress >= 100:
            self.last_update_time = now
            self.root.after(0, lambda: self._update_chain_progress_ui(
                progress, current_method, best_chain, best_score, round_info))

    def _update_chain_progress_ui(self, progress, current_method, best_chain, best_score, round_info):
        """更新链式测试进度UI"""
        self.progress_var.set(progress)
        # 从 round_info 提取数量信息并显示
        # round_info 格式: "第1轮 (123/456)" 或 "第1轮 / 共5轮 (共456种方法)"
        if "(" in round_info and "/" in round_info:
            # 提取进度数字
            import re
            match = re.search(r'\((\d+)/(\d+)\)', round_info)
            if match:
                completed, total = match.groups()
                self.current_method_label.configure(text=f"当前: {current_method} [{completed}/{total}]")
            else:
                self.current_method_label.configure(text=f"当前: {current_method}")
        else:
            self.current_method_label.configure(text=f"当前: {current_method}")
        
        self.round_info_label.configure(text=round_info)

        if best_chain:
            self.best_method_label.configure(text=f"处理链: {best_chain}")
            self.best_score_label.configure(text=f"匹配率: {best_score:.1f}%")
            # 更新链式预览
            self._update_chain_preview(best_chain)

    def _update_chain_preview(self, chain_str):
        """更新链式处理预览图片"""
        # 获取第一张有效图片
        first_image = None
        for img in self.images:
            if img is not None:
                first_image = img
                break

        if first_image is None:
            return

        try:
            # 显示原图预览
            orig_preview = first_image.copy()
            orig_preview.thumbnail((80, 50), Image.Resampling.LANCZOS)
            self.orig_preview_photo = ImageTk.PhotoImage(orig_preview)
            self.orig_preview_label.configure(image=self.orig_preview_photo, text="")

            # 解析处理链并依次应用
            method_names = [m.strip() for m in chain_str.split("→")]
            processed = first_image.copy()

            for method_name in method_names:
                method_info = get_method_by_name(method_name)
                if method_info:
                    func, params = method_info
                    processed = func(processed, **params)

            # 显示处理后预览
            proc_preview = processed.copy()
            proc_preview.thumbnail((80, 50), Image.Resampling.LANCZOS)
            if proc_preview.mode != 'RGB':
                proc_preview = proc_preview.convert('RGB')
            self.proc_preview_photo = ImageTk.PhotoImage(proc_preview)
            self.proc_preview_label.configure(image=self.proc_preview_photo, text="")
        except Exception:
            pass  # 预览失败不影响主流程

    def _show_results(self, results):
        """显示结果"""
        self.chain_btn.configure(state=tk.NORMAL)
        self.chain_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        self.progress_var.set(100)

        formatted = format_results(results)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, formatted)

        if results.get("best"):
            self.current_best_result = results["best"]
            self.save_best_btn.configure(state=tk.NORMAL)

            name, score, details = results["best"]
            self.best_method_label.configure(text=f"方法: {name}")
            self.best_score_label.configure(text=f"匹配率: {score * 100:.1f}%")

            self.result_text.insert(tk.END, "\n\n【最佳方法详细结果】\n")
            self.result_text.insert(tk.END, "-" * 40 + "\n")
            for detail in details:
                match_info = f"{detail['matched_chars']}/{len(detail['correct_answer'])}"
                self.result_text.insert(
                    tk.END,
                    f"图片{detail['image_index']}: "
                    f"正确={detail['correct_answer']} "
                    f"识别={detail['ocr_result']} "
                    f"匹配={match_info} ({detail['match_rate']*100:.0f}%)\n"
                )

    def _show_error(self, error_msg):
        """显示错误"""
        self.chain_btn.configure(state=tk.NORMAL)
        self.chain_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        messagebox.showerror("测试错误", f"测试过程中发生错误:\n{error_msg}")

    def _stop_test(self):
        """停止测试并获取当前最佳"""
        if self.tester:
            self.tester.stop()
            # 使用 after 延迟获取结果，避免锁竞争导致卡死
            self.root.after(100, self._get_stopped_result)
        else:
            self._reset_buttons_after_stop()

    def _get_stopped_result(self):
        """延迟获取停止后的结果"""
        try:
            if self.tester:
                best, score = self.tester.get_current_best()
                if best:
                    self.current_best_result = best
                    self.save_best_btn.configure(state=tk.NORMAL)
                    self.best_method_label.configure(text=f"方法: {best[0]}")
                    self.best_score_label.configure(text=f"匹配率: {score * 100:.1f}%")

                # 如果是链式测试，保存当前处理链
                if self.tester.method_chain:
                    chain_str = " → ".join([m[0] for m in self.tester.method_chain])
                    self.best_method_label.configure(text=f"处理链: {chain_str}")
                    self.current_chain_result = {
                        "method_chain": [(m[0], m[2]) for m in self.tester.method_chain],
                        "chain_str": chain_str,
                        "final_score": score
                    }
                    # 【修复】手动停止时也要激活保存按钮
                    self.save_best_btn.configure(state=tk.NORMAL)
        except Exception as e:
            print(f"获取结果时出错: {e}")
        finally:
            self._reset_buttons_after_stop()

    def _reset_buttons_after_stop(self):
        """停止后重置按钮状态"""
        self.chain_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        self.current_method_label.configure(text="测试已停止，已获取当前最佳结果")

    def _clear_all(self):
        """清空所有"""
        # 删除所有行
        for row_frame in self.row_frames:
            row_frame.destroy()

        # 重置所有列表
        self.images = []
        self.image_paths = []
        self.photo_images = []
        self.answer_vars = []
        self.preview_labels = []
        self.path_labels = []
        self.row_frames = []

        self.current_best_result = None
        self.current_chain_result = None

        self.result_text.delete(1.0, tk.END)
        self.progress_var.set(0)
        self.current_method_label.configure(text="")
        self.best_method_label.configure(text="方法/处理链: 等待测试...")
        self.best_score_label.configure(text="匹配率: 0%")
        self.round_info_label.configure(text="")
        self.save_best_btn.configure(state=tk.DISABLED)

        self._update_image_count()

    def _open_api_web(self):
        """打开API网页"""
        webbrowser.open("http://localhost:8000")

    def _start_api_server(self):
        """启动API服务器"""
        import subprocess
        import os

        # 检查API是否已运行
        try:
            result = subprocess.run(
                ['netstat', '-ano'],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if ':8000' in result.stdout and 'LISTENING' in result.stdout:
                messagebox.showinfo("提示", "API服务器已在运行中")
                return
        except:
            pass

        # 启动API服务
        api_service_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "api_service.py"
        )

        try:
            subprocess.Popen(
                ['python', api_service_path],
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            messagebox.showinfo("成功", "API服务器已启动，请等待几秒后访问")
        except Exception as e:
            messagebox.showerror("错误", f"启动失败: {str(e)}")

    def _stop_api_server(self):
        """关闭API服务器"""
        try:
            import subprocess

            result = subprocess.run(
                ['netstat', '-ano'],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            for line in result.stdout.split('\n'):
                if ':8000' in line and 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        pid = parts[-1]
                        try:
                            subprocess.run(
                                ['taskkill', '/F', '/PID', pid],
                                capture_output=True,
                                creationflags=subprocess.CREATE_NO_WINDOW
                            )
                            messagebox.showinfo("成功", "API服务器已关闭")
                            return
                        except:
                            pass

            messagebox.showwarning("提示", "未找到运行中的API服务器")
        except Exception as e:
            messagebox.showerror("错误", f"关闭失败: {str(e)}")

    # ============ 批量识别 ============

    def _on_result_frame_configure(self, event):
        """更新结果滚动区域"""
        self.result_canvas.configure(scrollregion=self.result_canvas.bbox("all"))

    def _on_result_canvas_configure(self, event):
        """调整结果内部frame宽度"""
        self.result_canvas.itemconfig(self.result_canvas_window, width=event.width)

    def _on_result_mousewheel(self, event):
        """结果区域鼠标滚轮"""
        # 检查鼠标是否在结果canvas区域内
        widget = event.widget
        if hasattr(self, 'result_canvas'):
            self.result_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _refresh_params_list(self):
        """刷新参数列表"""
        params = self.config_manager.get_all_saved_params()
        self.saved_params_data = params

        if params:
            display_list = [f"{i+1}. {name} ({score*100:.0f}%)" for i, name, method, score in params]
            self.param_combo["values"] = display_list
            if display_list:
                self.param_combo.current(0)
                self._on_param_selected(None)
        else:
            self.param_combo["values"] = ["(无保存的参数)"]
            self.param_combo.current(0)
            self.param_detail_label.configure(text="请先在暴力测试中保存参数")

    def _on_param_selected(self, event):
        """参数选择变化"""
        if not hasattr(self, 'saved_params_data') or not self.saved_params_data:
            return

        idx = self.param_combo.current()
        if 0 <= idx < len(self.saved_params_data):
            _, save_name, method_name, score = self.saved_params_data[idx]

            # 获取完整参数信息
            param = self.config_manager.get_param_by_index(idx)
            if param:
                method_info = param.get("method_info", {})
                ocr_charset = method_info.get("ocr_charset", "")
                ocr_length = method_info.get("ocr_length", "")

                # 自动填充OCR设置（检查变量是否存在）
                if hasattr(self, 'batch_charset_var'):
                    self.batch_charset_var.set(ocr_charset)
                if hasattr(self, 'batch_ocr_length_var'):
                    self.batch_ocr_length_var.set(ocr_length)

                # 更新详情显示
                detail_text = f"方法: {method_name}  |  匹配率: {score*100:.1f}%"
                if ocr_charset:
                    detail_text += f"  |  字符: {ocr_charset[:15]}{'...' if len(ocr_charset) > 15 else ''}"
                if ocr_length:
                    detail_text += f"  |  长度: {ocr_length}"

                self.param_detail_label.configure(text=detail_text, foreground="green")
                
                # 生成可复制的代码（纯JSON格式）
                try:
                    import json
                    is_chain = method_info.get("is_chain", False)
                    if is_chain:
                        method_chain = method_info.get("method_chain", [])
                        full_params = {
                            "type": "chain",
                            "chain": [[m_name, m_params] for m_name, m_params in method_chain]
                        }
                        code_str = json.dumps(full_params, ensure_ascii=False, indent=4)
                    else:
                        func_name = method_info.get("func_name")
                        func_params = method_info.get("func_params", {})
                        full_params = {
                            "type": "single",
                            "method_name": method_name
                        }
                        if func_name:
                            full_params["func_name"] = func_name
                            full_params["func_params"] = func_params
                        code_str = json.dumps(full_params, ensure_ascii=False, indent=4)

                    if hasattr(self, 'param_code_text'):
                        self.param_code_text.delete(1.0, tk.END)
                        self.param_code_text.insert(tk.END, code_str)
                except Exception as e:
                    if hasattr(self, 'param_code_text'):
                        self.param_code_text.delete(1.0, tk.END)
                        self.param_code_text.insert(tk.END, f"# 代码生成失败: {e}")

            else:
                self.param_detail_label.configure(
                    text=f"方法: {method_name}  |  匹配率: {score*100:.1f}%",
                    foreground="green"
                )

    def _delete_selected_param(self):
        """删除选中的参数"""
        if not hasattr(self, 'saved_params_data') or not self.saved_params_data:
            messagebox.showwarning("警告", "没有可删除的参数")
            return

        idx = self.param_combo.current()
        if 0 <= idx < len(self.saved_params_data):
            _, save_name, _, _ = self.saved_params_data[idx]
            if messagebox.askyesno("确认", f"确定要删除参数 '{save_name}' 吗?"):
                self.config_manager.delete_param(idx)
                self._refresh_params_list()

    def _get_selected_method_name(self):
        """获取选中的方法信息"""
        if not hasattr(self, 'saved_params_data') or not self.saved_params_data:
            return None

        idx = self.param_combo.current()
        if 0 <= idx < len(self.saved_params_data):
            param = self.config_manager.get_param_by_index(idx)
            if param:
                method_info = param.get("method_info", {})
                # 检查是否是链式处理
                is_chain = method_info.get("is_chain", False)
                if is_chain:
                    # 链式处理
                    return {
                        "method_name": param.get("method_name"),
                        "is_chain": True,
                        "method_chain": method_info.get("method_chain", [])
                    }
                else:
                    # 单个方法
                    return {
                        "method_name": param.get("method_name"),
                        "is_chain": False,
                        "func_name": method_info.get("func_name"),
                        "func_params": method_info.get("func_params", {})
                    }
        return None

    def _select_folder(self):
        """选择文件夹"""
        folder = filedialog.askdirectory(title="选择验证码文件夹")
        if folder:
            self.folder_path_var.set(folder)

    def _start_batch(self):
        """开始批量识别"""
        folder = self.folder_path_var.get().strip()
        if not folder or not os.path.isdir(folder):
            messagebox.showwarning("警告", "请选择有效的文件夹")
            return

        method_data = self._get_selected_method_name()
        if not method_data:
            messagebox.showwarning("警告", "请先选择一个识别参数")
            return

        method_name = method_data["method_name"]
        is_chain = method_data.get("is_chain", False)

        self.batch_start_btn.configure(state=tk.DISABLED)
        self.batch_stop_btn.configure(state=tk.NORMAL)

        # 清空结果区域
        self._clear_batch_results()

        self.batch_current_label.configure(text="正在初始化...")

        thread_count = int(self.batch_thread_var.get())
        ocr_charset = self.batch_charset_var.get().strip()
        ocr_length = self.batch_ocr_length_var.get().strip()
        
        # 根据是否链式处理创建不同的识别器
        if is_chain:
            # 链式处理
            method_chain = method_data.get("method_chain", [])
            self.batch_recognizer = BatchRecognizer(
                method_name, 
                max_workers=thread_count,
                ocr_charset=ocr_charset,
                ocr_length=ocr_length,
                method_chain=method_chain
            )
        else:
            # 单个方法
            func_name = method_data.get("func_name")
            func_params = method_data.get("func_params", {})
            self.batch_recognizer = BatchRecognizer(
                method_name, 
                max_workers=thread_count,
                ocr_charset=ocr_charset,
                ocr_length=ocr_length,
                func_name=func_name,
                func_params=func_params
            )

        # 保存文件夹路径用于显示图片
        self.current_batch_folder = folder

        thread = threading.Thread(
            target=self._run_batch,
            args=(folder, method_name),
            daemon=True
        )
        thread.start()

    def _clear_batch_results(self):
        """清空批量结果"""
        for widget in self.result_inner_frame.winfo_children():
            widget.destroy()
        self.result_photo_images = []

    def _run_batch(self, folder, method_name):
        """运行批量识别"""
        try:
            results = self.batch_recognizer.recognize_folder(
                folder,
                progress_callback=self._update_batch_progress
            )
            self.root.after(0, lambda: self._show_batch_results_with_images(results, method_name, folder))
        except Exception as e:
            self.root.after(0, lambda: self._show_batch_error(str(e)))

    def _update_batch_progress(self, progress, current_file):
        """更新批量进度"""
        self.root.after(0, lambda: self._update_batch_progress_ui(progress, current_file))

    def _update_batch_progress_ui(self, progress, current_file):
        """更新批量进度UI"""
        self.batch_progress_var.set(progress)
        self.batch_current_label.configure(text=f"当前: {current_file}")

    def _add_to_test_list(self, image_path, ocr_result):
        """将批量识别的图片添加到测试列表"""
        # 弹窗输入正确答案
        input_window = tk.Toplevel(self.root)
        input_window.title("输入正确答案")
        input_window.geometry("400x450")
        
        # 居中
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 200
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 225
        input_window.geometry(f"+{x}+{y}")
        
        # 显示图片预览
        try:
            img = Image.open(image_path)
            # 缩放以适应窗口
            display_size = (300, 100)
            img.thumbnail(display_size, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            img_label = ttk.Label(input_window, image=photo)
            img_label.image = photo
            img_label.pack(pady=20)
        except Exception:
            ttk.Label(input_window, text="图片预览失败").pack(pady=20)
            
        ttk.Label(input_window, text=f"文件: {os.path.basename(image_path)}").pack(pady=5)
        
        ttk.Label(input_window, text="请输入正确答案:").pack(pady=5)
        answer_var = tk.StringVar(value=ocr_result)
        entry = ttk.Entry(input_window, textvariable=answer_var, font=("Arial", 12))
        entry.pack(pady=5, padx=20, fill=tk.X)
        entry.select_range(0, tk.END)
        entry.focus_set()
        
        def on_confirm():
            answer = answer_var.get().strip()
            if not answer:
                messagebox.showwarning("提示", "请输入正确答案")
                return
                
            # 添加到测试列表
            # 查找第一个空行
            empty_index = -1
            for i in range(len(self.image_paths)):
                if not self.image_paths[i]:
                    empty_index = i
                    break
            
            # 如果没有空行，追加新行
            if empty_index == -1:
                empty_index = len(self.image_paths)
                self._create_image_upload_row(self.upload_inner_frame, empty_index)
                
            # 设置数据
            self._load_image(empty_index, image_path)
            self.answer_vars[empty_index].set(answer)
            
            input_window.destroy()
            
            # 切换到测试页签
            self.notebook.select(0)
            
            # 滚动到底部
            self.upload_canvas.yview_moveto(1.0)
            
            messagebox.showinfo("成功", "已添加到测试列表")

        ttk.Button(input_window, text="确认添加", command=on_confirm).pack(pady=20)
        
        # 绑定回车键
        input_window.bind('<Return>', lambda e: on_confirm())

    def _show_batch_results_with_images(self, results, method_name, folder):
        """显示带图片的批量结果"""
        self.batch_start_btn.configure(state=tk.NORMAL)
        self.batch_stop_btn.configure(state=tk.DISABLED)
        self.batch_progress_var.set(100)
        self.batch_current_label.configure(text=f"识别完成! 共 {len(results)} 张图片")

        self.batch_results = results
        self.batch_method_name = method_name

        # 清空并重新显示结果
        self._clear_batch_results()

        # 添加标题行
        header_frame = ttk.Frame(self.result_inner_frame)
        header_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(header_frame, text="序号", width=6, font=("微软雅黑", 10, "bold")).pack(side=tk.LEFT)
        ttk.Label(header_frame, text="图片预览", width=15, font=("微软雅黑", 10, "bold")).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(header_frame, text="文件名", width=25, font=("微软雅黑", 10, "bold")).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(header_frame, text="正常识别", width=12, font=("微软雅黑", 10, "bold")).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(header_frame, text="处理后识别", width=12, font=("微软雅黑", 10, "bold")).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(header_frame, text="状态", width=8, font=("微软雅黑", 10, "bold")).pack(side=tk.LEFT, padx=(10, 0))

        ttk.Separator(self.result_inner_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)

        # 显示每个结果
        for i, (filename, orig_result, result, success) in enumerate(results):
            self._add_result_row(i + 1, folder, filename, orig_result, result, success)

    def _add_result_row(self, index, folder, filename, orig_result, result, success):
        """添加一行结果"""
        row_frame = ttk.Frame(self.result_inner_frame)
        row_frame.pack(fill=tk.X, pady=2)

        # 序号
        ttk.Label(row_frame, text=str(index), width=6).pack(side=tk.LEFT)

        # 图片预览 (小图)
        img_path = os.path.join(folder, filename)
        try:
            img = Image.open(img_path)
            img.thumbnail((100, 30), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            img_label = ttk.Label(row_frame, image=photo)
            img_label.image = photo  # 保持引用
            img_label.pack(side=tk.LEFT, padx=(10, 0))
        except Exception:
            ttk.Label(row_frame, text="无法显示", width=15).pack(side=tk.LEFT, padx=(10, 0))

        # 文件名
        ttk.Label(row_frame, text=filename, width=25, anchor="w").pack(side=tk.LEFT, padx=(10, 0))

        # 正常识别结果
        ttk.Label(row_frame, text=orig_result, width=12, font=("Courier New", 9)).pack(side=tk.LEFT, padx=(10, 0))

        # 处理后识别结果
        result_color = "green" if success and orig_result != result else "black"
        tk.Label(row_frame, text=result, width=12, font=("Courier New", 10, "bold"), fg=result_color).pack(side=tk.LEFT, padx=(10, 0))

        # 状态
        status_text = "成功" if success else "失败"
        status_color = "green" if success else "red"
        status_label = tk.Label(row_frame, text=status_text, width=8, fg=status_color)
        status_label.pack(side=tk.LEFT, padx=(10, 0))

        # 添加到测试按钮（使用预处理后的结果）
        add_btn = ttk.Button(row_frame, text="添加到测试", width=10,
                           command=lambda p=img_path, r=result: self._add_to_test_list(p, r))
        add_btn.pack(side=tk.LEFT, padx=(10, 0))

    def _show_batch_error(self, error_msg):
        """显示批量错误"""
        self.batch_start_btn.configure(state=tk.NORMAL)
        self.batch_stop_btn.configure(state=tk.DISABLED)
        messagebox.showerror("错误", f"批量识别出错:\n{error_msg}")

    def _stop_batch(self):
        """停止批量识别"""
        if self.batch_recognizer:
            self.batch_recognizer.stop()
        self.batch_start_btn.configure(state=tk.NORMAL)
        self.batch_stop_btn.configure(state=tk.DISABLED)
        self.batch_current_label.configure(text="已停止")

    def _export_results(self):
        """导出结果"""
        if not hasattr(self, 'batch_results') or not self.batch_results:
            messagebox.showwarning("警告", "没有可导出的结果")
            return

        file_path = filedialog.asksaveasfilename(
            title="导出结果",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("CSV文件", "*.csv")]
        )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    if file_path.endswith(".csv"):
                        f.write("文件名,正常识别,处理后识别,状态\n")
                        for filename, orig_result, result, success in self.batch_results:
                            status = "成功" if success else "失败"
                            f.write(f"{filename},{orig_result},{result},{status}\n")
                    else:
                        f.write(format_batch_results(self.batch_results, self.batch_method_name))
                messagebox.showinfo("成功", f"结果已导出到:\n{file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")


def main():
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = CaptchaTesterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
