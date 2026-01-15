# -*- coding: utf-8 -*-
"""
多线程暴力测试核心模块 - 增强版
使用字符匹配率评分，支持链式叠加测试策略
"""

import os
# 【强制修复】在导入任何 ONNX 相关库之前，设置环境变量
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

# 【黑魔法修复】通过替换类定义来强制单线程
try:
    import onnxruntime
    
    # 保存原始类
    _OriginalSession = onnxruntime.InferenceSession

    class SingleThreadSession(_OriginalSession):
        def __init__(self, path_or_bytes, **kwargs):
            # 强制创建或修改 SessionOptions
            sess_options = kwargs.get("sess_options")
            if sess_options is None:
                sess_options = onnxruntime.SessionOptions()
                kwargs["sess_options"] = sess_options
            
            # 核心设置：限制算子内部和算子间的并行数为 1
            sess_options.intra_op_num_threads = 1
            sess_options.inter_op_num_threads = 1
            sess_options.execution_mode = onnxruntime.ExecutionMode.ORT_SEQUENTIAL
            
            # 【屏蔽警告】设置日志级别为 Error (3)，屏蔽 Warning (2)
            sess_options.log_severity_level = 3
            
            # 使用原始类进行初始化
            super().__init__(path_or_bytes, **kwargs)

    # 替换 onnxruntime 模块中的 InferenceSession 类
    # 这样 ddddocr 在导入时就会使用这个被修改过的类
    onnxruntime.InferenceSession = SingleThreadSession
except ImportError:
    pass

import ddddocr
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
from image_processor import ImageProcessor, generate_all_methods, get_method_by_name

# 全局锁，防止多线程同时初始化OCR导致资源竞争卡死
_ocr_init_lock = Lock()

def calculate_char_match_rate(ocr_result, correct_answer):
    """
    计算字符匹配率
    完全正确 = 100%
    不完全正确 = 1-10% (根据匹配程度)

    ocr_result: OCR识别结果
    correct_answer: 正确答案
    返回: 匹配率 (0.0 - 1.0)
    """
    ocr_result = ocr_result.lower()
    correct_answer = correct_answer.lower()

    if not correct_answer:
        return 0.0

    # 完全正确 = 100%
    if ocr_result == correct_answer:
        return 1.0

    # 不完全正确，计算部分匹配分数 (1-10%)
    matched = 0
    ocr_chars = list(ocr_result)
    correct_chars = list(correct_answer)

    for i, char in enumerate(correct_chars):
        if i < len(ocr_chars) and ocr_chars[i] == char:
            matched += 1

    # 计算匹配比例，映射到 1-10%
    max_len = max(len(correct_answer), len(ocr_result))
    match_ratio = matched / max_len  # 0.0 - 1.0

    # 映射到 0.01 - 0.10 (1% - 10%)
    score = 0.01 + match_ratio * 0.09

    return score


class BruteTester:
    """多线程暴力测试器 - 使用字符匹配率评分，支持链式叠加"""

    def __init__(self, max_workers=4, ocr_charset="", ocr_length=""):
        self.max_workers = max_workers
        self.results = []
        self.results_lock = Lock()
        self.progress_callback = None
        self.total_tests = 0
        self.completed_tests = 0
        self.is_running = False

        # OCR设置
        self.ocr_charset = ocr_charset  # 字符范围
        self.ocr_length = ocr_length    # 识别长度限制

        # 实时最佳结果
        self.best_result = None
        self.best_score = 0.0

        # 链式测试相关
        self.method_chain = []  # 处理链: [(方法名, 方法函数, 参数), ...]
        self.current_round = 0  # 当前轮次

    def set_progress_callback(self, callback):
        """设置进度回调"""
        self.progress_callback = callback

    def _create_ocr(self):
        """创建OCR实例"""
        # 加锁！强制排队初始化，避免32线程同时读取模型导致卡死
        with _ocr_init_lock:
            ocr = ddddocr.DdddOcr(show_ad=False)
            # 设置字符范围
            if self.ocr_charset:
                ocr.set_ranges(self.ocr_charset)
        return ocr

    def _process_ocr_result(self, result):
        """处理OCR结果（应用长度限制）"""
        if self.ocr_length:
            try:
                length = int(self.ocr_length)
                if length > 0:
                    return result[:length]
            except ValueError:
                pass
        return result

    def _test_single_method(self, method_info, images, answers, ocr):
        """
        测试单个方法在所有图片上的表现
        返回: (方法名, 总匹配率, 详细结果, 函数名, 参数)
        """
        method_name, method_func, params = method_info
        # 获取函数名用于保存
        func_name = method_func.__name__
        total_match_rate = 0.0
        details = []

        for i, (image, answer) in enumerate(zip(images, answers)):
            if not self.is_running:
                break

            try:
                # 应用预处理
                processed = method_func(image, **params)
                img_bytes = ImageProcessor.to_bytes(processed)
                # OCR识别
                result = ocr.classification(img_bytes)
                # 应用长度限制
                result = self._process_ocr_result(result)
                # 计算匹配率
                match_rate = calculate_char_match_rate(result, answer)
                total_match_rate += match_rate

                details.append({
                    "image_index": i + 1,
                    "correct_answer": answer,
                    "ocr_result": result,
                    "match_rate": match_rate,
                    "matched_chars": int(match_rate * len(answer))
                })
            except Exception as e:
                details.append({
                    "image_index": i + 1,
                    "correct_answer": answer,
                    "ocr_result": f"错误: {str(e)}",
                    "match_rate": 0.0,
                    "matched_chars": 0
                })

        # 平均匹配率
        avg_match_rate = total_match_rate / len(images) if images else 0.0

        return (method_name, avg_match_rate, details, func_name, params)

    def _worker(self, methods_chunk, images, answers):
        """工作线程"""
        ocr = self._create_ocr()
        results = []

        for method_info in methods_chunk:
            if not self.is_running:
                break

            result = self._test_single_method(method_info, images, answers, ocr)
            results.append(result)

            # 更新进度和最佳结果
            with self.results_lock:
                self.completed_tests += 1

                # 检查是否是新的最佳
                if result[1] > self.best_score:
                    self.best_score = result[1]
                    self.best_result = result

                if self.progress_callback:
                    progress = self.completed_tests / self.total_tests * 100
                    self.progress_callback(
                        progress,
                        result[0],
                        self.best_result[0] if self.best_result else "",
                        self.best_score * 100
                    )

        return results

    def run_iterative_test(self, images, answers, progress_callback=None):
        """
        运行迭代测试
        策略：测试全部 -> 取最高 -> 测试剩余 -> 如果没有更高就停止
        """
        self.progress_callback = progress_callback
        self.is_running = True
        self.best_result = None
        self.best_score = 0.0
        self.completed_tests = 0

        all_methods = generate_all_methods()
        self.total_tests = len(all_methods)

        all_results = []
        remaining_methods = all_methods.copy()
        iteration = 1
        previous_best_score = -1.0

        while self.is_running and remaining_methods:
            if progress_callback:
                progress_callback(
                    0, f"开始第{iteration}轮测试",
                    self.best_result[0] if self.best_result else "无",
                    self.best_score * 100
                )

            # 分配任务到线程
            chunk_size = max(1, len(remaining_methods) // self.max_workers)
            chunks = [remaining_methods[i:i + chunk_size]
                      for i in range(0, len(remaining_methods), chunk_size)]

            round_results = []

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = [executor.submit(self._worker, chunk, images, answers)
                           for chunk in chunks]

                for future in as_completed(futures):
                    if not self.is_running:
                        break
                    try:
                        results = future.result()
                        round_results.extend(results)
                    except Exception:
                        pass

            if not self.is_running:
                break

            # 按匹配率排序
            round_results.sort(key=lambda x: x[1], reverse=True)
            all_results.extend(round_results)

            # 获取本轮最佳
            if round_results:
                round_best = round_results[0]
                round_best_score = round_best[1]

                # 检查是否有提升
                if round_best_score <= previous_best_score:
                    # 没有提升，停止迭代
                    break

                previous_best_score = round_best_score

                # 移除已测试的最佳方法，继续测试剩余
                remaining_methods = [m for m in remaining_methods
                                     if m[0] != round_best[0]]

                # 如果达到100%匹配率，停止
                if round_best_score >= 1.0:
                    break

            iteration += 1

            # 最多迭代3轮
            if iteration > 3:
                break

        # 汇总所有结果
        all_results.sort(key=lambda x: x[1], reverse=True)

        return {
            "all_results": all_results,
            "best": self.best_result,
            "best_score": self.best_score,
            "total_methods": len(all_methods),
            "tested_methods": self.completed_tests
        }

    def run_full_test(self, images, answers, progress_callback=None):
        """
        运行完整测试（测试所有方法）
        """
        self.progress_callback = progress_callback
        self.is_running = True
        self.best_result = None
        self.best_score = 0.0
        self.completed_tests = 0

        all_methods = generate_all_methods()
        self.total_tests = len(all_methods)

        # 分配任务
        chunk_size = max(1, len(all_methods) // self.max_workers)
        chunks = [all_methods[i:i + chunk_size]
                  for i in range(0, len(all_methods), chunk_size)]

        all_results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [executor.submit(self._worker, chunk, images, answers)
                       for chunk in chunks]

            for future in as_completed(futures):
                if not self.is_running:
                    break
                try:
                    results = future.result()
                    all_results.extend(results)
                except Exception:
                    pass

        # 按匹配率排序
        all_results.sort(key=lambda x: x[1], reverse=True)

        return {
            "all_results": all_results,
            "best": self.best_result,
            "best_score": self.best_score,
            "total_methods": len(all_methods),
            "tested_methods": self.completed_tests
        }

    def _apply_chain_to_images(self, images):
        """对图片应用当前处理链"""
        if not self.method_chain:
            return images

        processed_images = []
        for img in images:
            processed = img.copy()
            for method_name, method_func, params in self.method_chain:
                processed = method_func(processed, **params)
            processed_images.append(processed)
        return processed_images

    def run_chain_test(self, images, answers, max_rounds=5, progress_callback=None):
        """
        运行链式叠加测试
        每轮找出最佳方法，叠加到处理链中，用处理后的图片进行下一轮测试

        images: 原始图片列表
        answers: 正确答案列表
        max_rounds: 最大轮次
        progress_callback: 进度回调 (progress, current_method, best_method, best_score, round_info)
        """
        self.progress_callback = progress_callback
        self.is_running = True
        self.method_chain = []
        self.current_round = 0

        all_methods = generate_all_methods()
        original_images = [img.copy() for img in images]
        current_images = original_images

        previous_best_score = -1.0
        chain_results = []

        for round_num in range(1, max_rounds + 1):
            if not self.is_running:
                break

            self.current_round = round_num
            self.best_result = None
            self.best_score = 0.0
            self.completed_tests = 0
            self.total_tests = len(all_methods)

            # 通知开始新一轮
            if progress_callback:
                chain_str = " → ".join([m[0] for m in self.method_chain]) if self.method_chain else "无"
                progress_callback(
                    0, f"第{round_num}轮开始",
                    chain_str,
                    previous_best_score * 100 if previous_best_score >= 0 else 0,
                    f"第{round_num}轮 / 共{max_rounds}轮 (共{len(all_methods)}种方法)"
                )

            # 分配任务到线程
            chunk_size = max(1, len(all_methods) // self.max_workers)
            chunks = [all_methods[i:i + chunk_size]
                      for i in range(0, len(all_methods), chunk_size)]

            round_results = []

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = [executor.submit(self._worker_chain, chunk, current_images, answers, round_num)
                           for chunk in chunks]

                for future in as_completed(futures):
                    if not self.is_running:
                        break
                    try:
                        results = future.result()
                        round_results.extend(results)
                    except Exception:
                        pass

            if not self.is_running:
                break

            # 按匹配率排序
            round_results.sort(key=lambda x: x[1], reverse=True)

            if round_results:
                round_best = round_results[0]
                round_best_name = round_best[0]
                round_best_score = round_best[1]

                # 记录本轮结果
                chain_results.append({
                    "round": round_num,
                    "best_method": round_best_name,
                    "score": round_best_score,
                    "top_results": round_results[:10]
                })

                # 检查是否有提升
                if round_best_score <= previous_best_score:
                    # 没有提升，停止
                    break

                # 达到100%匹配率，停止
                if round_best_score >= 1.0:
                    # 将最佳方法加入处理链
                    method_info = get_method_by_name(round_best_name)
                    if method_info:
                        func, params = method_info
                        self.method_chain.append((round_best_name, func, params))
                    break

                previous_best_score = round_best_score

                # 将最佳方法加入处理链
                method_info = get_method_by_name(round_best_name)
                if method_info:
                    func, params = method_info
                    self.method_chain.append((round_best_name, func, params))

                    # 用新的处理链处理原始图片，作为下一轮的输入
                    current_images = self._apply_chain_to_images(original_images)

        # 用最终处理链对原图进行识别，获取详细结果
        final_details = self._get_final_details(original_images, answers)

        # 返回结果
        return {
            "method_chain": [(m[0], m[2]) for m in self.method_chain],  # [(方法名, 参数), ...]
            "chain_str": " → ".join([m[0] for m in self.method_chain]),
            "final_score": previous_best_score,
            "rounds": len(chain_results),
            "chain_results": chain_results,
            "total_methods_per_round": len(all_methods),
            "final_details": final_details
        }

    def _get_final_details(self, original_images, answers):
        """用最终处理链识别所有图片，返回详细结果"""
        if not self.method_chain:
            return []

        ocr = self._create_ocr()
        details = []

        for i, (image, answer) in enumerate(zip(original_images, answers)):
            try:
                # 应用处理链
                processed = image.copy()
                for method_name, method_func, params in self.method_chain:
                    processed = method_func(processed, **params)

                # OCR识别
                img_bytes = ImageProcessor.to_bytes(processed)
                result = ocr.classification(img_bytes)

                # 计算匹配率
                match_rate = calculate_char_match_rate(result, answer)

                details.append({
                    "image_index": i + 1,
                    "correct_answer": answer,
                    "ocr_result": result,
                    "match_rate": match_rate
                })
            except Exception as e:
                details.append({
                    "image_index": i + 1,
                    "correct_answer": answer,
                    "ocr_result": f"错误: {str(e)}",
                    "match_rate": 0.0
                })

        return details

    def _worker_chain(self, methods_chunk, images, answers, round_num):
        """链式测试的工作线程"""
        ocr = self._create_ocr()
        results = []
        
        # 缓存当前处理链字符串，避免每次都重新生成
        chain_str_cache = " → ".join([m[0] for m in self.method_chain]) if self.method_chain else "无"
        local_completed = 0  # 本线程完成数

        for method_info in methods_chunk:
            if not self.is_running:
                break

            result = self._test_single_method(method_info, images, answers, ocr)
            results.append(result)
            local_completed += 1

            # 更新进度和最佳结果
            with self.results_lock:
                self.completed_tests += 1
                current_completed = self.completed_tests

                # 检查是否是新的最佳
                if result[1] > self.best_score:
                    self.best_score = result[1]
                    self.best_result = result

                # 每10个测试或最后一个才更新一次进度（减少UI压力）
                should_update = (current_completed % 10 == 0 or 
                                current_completed == self.total_tests or
                                local_completed == len(methods_chunk))
                
                if self.progress_callback and should_update:
                    progress = current_completed / self.total_tests * 100
                    current_best = self.best_result[0] if self.best_result else ""
                    # 添加数量信息：已完成/总数
                    count_info = f"{current_completed}/{self.total_tests}"
                    self.progress_callback(
                        progress,
                        result[0],
                        f"{chain_str_cache} → {current_best}" if chain_str_cache != "无" else current_best,
                        self.best_score * 100,
                        f"第{round_num}轮 ({count_info})"
                    )

        return results

    def run_fast_chain_test(self, images, answers, max_rounds=5, progress_callback=None):
        """
        运行快速链式测试（剪枝策略）

        策略：
        - 第一轮：测试精简方法集，找出 Top 100
        - 后续轮次：只测试 Top 100 的组合
        - 每轮内部：分层筛选（粗筛→精筛）
        """
        self.progress_callback = progress_callback
        self.is_running = True
        self.method_chain = []
        self.current_round = 0

        from image_processor import generate_fast_methods
        all_methods = generate_fast_methods()
        original_images = [img.copy() for img in images]
        current_images = original_images

        previous_best_score = -1.0
        chain_results = []

        total_tested = 0

        for round_num in range(1, max_rounds + 1):
            if not self.is_running:
                break

            self.current_round = round_num
            self.best_result = None
            self.best_score = 0.0
            self.completed_tests = 0

            if round_num == 1:
                test_methods = all_methods
                round_info_text = f"第{round_num}轮 / 共{max_rounds}轮 (共{len(all_methods)}种精简方法)"
            else:
                # 【修复】确保 top_100_methods 存在且不为空
                if not hasattr(self, 'top_100_methods') or not self.top_100_methods:
                    test_methods = all_methods
                    round_info_text = f"第{round_num}轮 / 共{max_rounds}轮 (Top 100为空，重新测试全部)"
                else:
                    test_methods = self.top_100_methods
                    round_info_text = f"第{round_num}轮 / 共{max_rounds}轮 (只测试Top 100，共{len(test_methods)}种)"

            self.total_tests = len(test_methods)

            if progress_callback:
                chain_str = " → ".join([m[0] for m in self.method_chain]) if self.method_chain else "无"
                progress_callback(
                    0, f"第{round_num}轮开始",
                    chain_str,
                    previous_best_score * 100 if previous_best_score >= 0 else 0,
                    round_info_text
                )

            chunk_size = max(1, len(test_methods) // self.max_workers)
            chunks = [test_methods[i:i + chunk_size]
                      for i in range(0, len(test_methods), chunk_size)]

            round_results = []

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = [executor.submit(self._worker_fast_chain, chunk, current_images, answers, round_num)
                           for chunk in chunks]

                for future in as_completed(futures):
                    if not self.is_running:
                        break
                    try:
                        results = future.result()
                        round_results.extend(results)
                    except Exception:
                        pass

            if not self.is_running:
                break

            round_results.sort(key=lambda x: x[1], reverse=True)
            total_tested += len(test_methods)

            # 如果没有结果（都被粗筛淘汰），测试全部方法（不使用粗筛）
            if not round_results:
                # 强制测试所有方法，不使用粗筛
                for method_info in test_methods:
                    if not self.is_running:
                        break
                    try:
                        result = self._test_single_method(method_info, images, answers, self._create_ocr())
                        round_results.append(result)
                    except Exception:
                        pass

                round_results.sort(key=lambda x: x[1], reverse=True)

            if round_results:
                round_best = round_results[0]
                round_best_name = round_best[0]
                round_best_score = round_best[1]

                chain_results.append({
                    "round": round_num,
                    "best_method": round_best_name,
                    "score": round_best_score,
                    "top_results": round_results[:10]
                })

                # 【修复】先初始化 top_100_methods，防止第二轮出错
                self.top_100_methods = []
                for name, score, _, _, _ in round_results[:100]:
                    method_info = get_method_by_name(name)
                    if method_info:
                        func, params = method_info
                        # 【修复】排除已在处理链中的方法
                        chain_names = [m[0] for m in self.method_chain]
                        if name not in chain_names:
                            self.top_100_methods.append((name, func, params))

                if round_best_score <= previous_best_score:
                    break

                if round_best_score >= 1.0:
                    method_info = get_method_by_name(round_best_name)
                    if method_info:
                        func, params = method_info
                        self.method_chain.append((round_best_name, func, params))
                    break

                previous_best_score = round_best_score

                method_info = get_method_by_name(round_best_name)
                if method_info:
                    func, params = method_info
                    self.method_chain.append((round_best_name, func, params))

                    current_images = self._apply_chain_to_images(original_images)

        final_details = self._get_final_details(original_images, answers)

        return {
            "method_chain": [(m[0], m[2]) for m in self.method_chain],
            "chain_str": " → ".join([m[0] for m in self.method_chain]),
            "final_score": previous_best_score,
            "rounds": len(chain_results),
            "chain_results": chain_results,
            "total_methods_per_round": len(all_methods) if chain_results else 0,
            "final_details": final_details,
            "is_fast_mode": True,
            "total_tested": total_tested
        }

    def _worker_fast_chain(self, methods_chunk, images, answers, round_num):
        """快速链式测试的工作线程（分层筛选）"""
        ocr = self._create_ocr()
        results = []

        chain_str_cache = " → ".join([m[0] for m in self.method_chain]) if self.method_chain else "无"
        local_completed = 0
        passed_coarse_filter = 0

        # 【优化】第一轮禁用粗筛，确保测试全面
        use_coarse_filter = (round_num > 1)

        for method_info in methods_chunk:
            if not self.is_running:
                break

            try:
                method_name, method_func, params = method_info

                # 只在后续轮次使用粗筛
                if use_coarse_filter:
                    processed = method_func(images[0], **params)
                    img_bytes = ImageProcessor.to_bytes(processed)
                    result = ocr.classification(img_bytes)
                    result = self._process_ocr_result(result)
                    coarse_score = calculate_char_match_rate(result, answers[0])

                    # 【优化】提高粗筛阈值到0.3，更保守
                    if coarse_score < 0.3:
                        local_completed += 1
                        with self.results_lock:
                            self.completed_tests += 1
                            current_completed = self.completed_tests

                            if current_completed % 10 == 0:
                                progress = current_completed / self.total_tests * 100
                                if self.progress_callback:
                                    count_info = f"{current_completed}/{self.total_tests}"
                                    self.progress_callback(
                                        progress,
                                        f"{method_name} (粗筛淘汰)",
                                        chain_str_cache,
                                        self.best_score * 100,
                                        f"第{round_num}轮 ({count_info})"
                                    )
                        continue

                # 测试全部图片（精筛）
                    local_completed += 1
                    with self.results_lock:
                        self.completed_tests += 1
                        current_completed = self.completed_tests

                        if current_completed % 10 == 0:
                            progress = current_completed / self.total_tests * 100
                            if self.progress_callback:
                                count_info = f"{current_completed}/{self.total_tests}"
                                self.progress_callback(
                                    progress,
                                    f"{method_name} (粗筛淘汰)",
                                    chain_str_cache,
                                     self.best_score * 100,
                                     f"第{round_num}轮 ({count_info})"
                                 )
                    continue
            except Exception:
                local_completed += 1
                with self.results_lock:
                    self.completed_tests += 1
                continue

            # 测试全部图片（不使用粗筛，或已通过粗筛）
            result = self._test_single_method(method_info, images, answers, ocr)
            results.append(result)
            local_completed += 1
            passed_coarse_filter += 1

            with self.results_lock:
                self.completed_tests += 1
                current_completed = self.completed_tests

                if result[1] > self.best_score:
                    self.best_score = result[1]
                    self.best_result = result

                should_update = (current_completed % 10 == 0 or
                                current_completed == self.total_tests or
                                local_completed == len(methods_chunk))

                if self.progress_callback and should_update:
                    progress = current_completed / self.total_tests * 100
                    current_best = self.best_result[0] if self.best_result else ""
                    count_info = f"{current_completed}/{self.total_tests}"
                    self.progress_callback(
                        progress,
                        current_best,
                        f"{chain_str_cache} → {current_best}" if chain_str_cache != "无" else current_best,
                        self.best_score * 100,
                        f"第{round_num}轮 ({count_info})"
                    )

        return results

    def run_random_chain_test(self, images, answers, progress_callback=None):
        """
        运行随机组合测试
        策略：随机生成2-5个方法的组合，保留高分，一直测试直到手动停止
        """
        self.progress_callback = progress_callback
        self.is_running = True
        self.method_chain = []

        from image_processor import generate_fast_methods
        all_methods = generate_fast_methods()
        original_images = [img.copy() for img in images]

        import random
        self.best_result = None
        self.best_score = 0.0
        self.best_chain = []
        self.best_count = 0
        test_count = 0

        # 初始测试：测试一些随机的2-5个方法组合
        while self.is_running:
            # 随机生成组合长度
            chain_length = random.randint(2, 5)

            # 随机选择方法（不重复）
            selected_indices = random.sample(range(len(all_methods)), min(chain_length, len(all_methods)))
            chain = [all_methods[i] for i in selected_indices]

            # 应用组合并测试
            current_images = original_images
            try:
                for method_name, method_func, params in chain:
                    current_images = [method_func(img.copy(), **params) for img in current_images]

                # 测试这个组合
                total_score = 0.0
                details = []

                for img, answer in zip(current_images, answers):
                    img_bytes = ImageProcessor.to_bytes(img)
                    result = self._create_ocr().classification(img_bytes)
                    result = self._process_ocr_result(result)
                    score = calculate_char_match_rate(result, answer)
                    total_score += score
                    details.append({
                        "correct_answer": answer,
                        "ocr_result": result,
                        "match_rate": score
                    })

                avg_score = total_score / len(images)
                test_count += 1

                # 检查是否是新的最佳
                with self.results_lock:
                    if avg_score > self.best_score:
                        self.best_score = avg_score
                        self.best_chain = [(m[0], m[2]) for m in chain]
                        self.best_count += 1
                        self.best_result = (f"组合#{test_count}", avg_score, details)

                    # 更新进度
                    chain_str = " → ".join([m[0] for m in self.best_chain]) if self.best_chain else "无"
                    if self.progress_callback and test_count % 5 == 0:
                        self.progress_callback(
                            50,  # 进度条始终在50%
                            f"{' → '.join([m[0] for m in chain])}",
                            chain_str,
                            self.best_score * 100,
                            test_count,
                            self.best_count
                        )

            except Exception as e:
                pass

        # 返回最佳结果
        chain_str = " → ".join([m[0] for m in self.best_chain]) if self.best_chain else "无"

        # 用最佳组合对原图进行最终测试
        final_details = []
        if self.best_chain:
            current_images = original_images
            for method_name, params in self.best_chain:
                method_info = get_method_by_name(method_name)
                if method_info:
                    func, _ = method_info
                    current_images = [func(img.copy(), **params) for img in current_images]

            for img, answer in zip(current_images, answers):
                try:
                    img_bytes = ImageProcessor.to_bytes(img)
                    result = self._create_ocr().classification(img_bytes)
                    result = self._process_ocr_result(result)
                    score = calculate_char_match_rate(result, answer)
                    final_details.append({
                        "image_index": len(final_details) + 1,
                        "correct_answer": answer,
                        "ocr_result": result,
                        "match_rate": score
                    })
                except Exception as e:
                    final_details.append({
                        "image_index": len(final_details) + 1,
                        "correct_answer": answer,
                        "ocr_result": f"错误: {str(e)}",
                        "match_rate": 0.0
                    })

        return {
            "method_chain": self.best_chain,
            "chain_str": chain_str,
            "final_score": self.best_score,
            "test_count": test_count,
            "best_count": self.best_count,
            "final_details": final_details,
            "is_random_mode": True
        }

    def stop(self):
        """停止测试"""
        self.is_running = False

    def get_current_best(self):
        """获取当前最佳结果"""
        with self.results_lock:
            return self.best_result, self.best_score


def format_results(results):
    """格式化结果"""
    output = []

    best = results.get("best")
    best_score = results.get("best_score", 0)

    output.append("=" * 50)
    if best:
        output.append(f"最佳方法: {best[0]}")
        output.append(f"平均匹配率: {best_score * 100:.1f}%")
    output.append(f"测试方法数: {results.get('tested_methods', 0)}/{results.get('total_methods', 0)}")
    output.append("=" * 50)

    # 显示前50个结果 (避免界面卡死)
    all_results = results.get("all_results", [])
    output.append("\n【匹配率排行 Top 50】")
    output.append("-" * 40)

    for i, (name, score, details, *_) in enumerate(all_results[:50], 1):
        output.append(f"{i:2}. {name}: {score * 100:.1f}%")

    return "\n".join(output)


def format_chain_results(results):
    """格式化链式测试结果"""
    output = []

    output.append("=" * 50)
    output.append("【链式叠加测试结果】")
    output.append("=" * 50)

    chain_str = results.get("chain_str", "无")
    final_score = results.get("final_score", 0)
    rounds = results.get("rounds", 0)

    output.append(f"\n最终处理链: {chain_str}")
    output.append(f"最终匹配率: {final_score * 100:.1f}%")
    output.append(f"测试轮次: {rounds}")
    output.append(f"每轮测试方法数: {results.get('total_methods_per_round', 0)}")

    # 显示每张图片的识别结果对比
    final_details = results.get("final_details", [])
    if final_details:
        # 统计完全正确的数量
        correct_count = sum(1 for d in final_details if d.get("correct_answer", "") == d.get("ocr_result", ""))
        total_count = len(final_details)

        output.append("\n" + "=" * 50)
        output.append(f"【最终识别结果对比】 完全正确: {correct_count}/{total_count}")
        output.append("=" * 50)
        for detail in final_details:
            idx = detail.get("image_index", 0)
            correct = detail.get("correct_answer", "")
            ocr_result = detail.get("ocr_result", "")
            match_rate = detail.get("match_rate", 0)
            status = "✓" if correct == ocr_result else "✗"
            output.append(f"  图片{idx}: 正确={correct}  识别={ocr_result}  {status} ({match_rate*100:.0f}%)")

    output.append("\n" + "-" * 50)
    output.append("【各轮详情】")
    output.append("-" * 50)

    chain_results = results.get("chain_results", [])
    accumulated_chain = []

    for r in chain_results:
        round_num = r.get("round", 0)
        best_method = r.get("best_method", "")
        score = r.get("score", 0)
        accumulated_chain.append(best_method)

        output.append(f"\n第{round_num}轮:")
        output.append(f"  本轮最佳: {best_method}")
        output.append(f"  匹配率: {score * 100:.1f}%")
        output.append(f"  累计处理链: {' → '.join(accumulated_chain)}")

        # 显示本轮Top10
        top_results = r.get("top_results", [])[:10]
        if top_results:
            output.append(f"  本轮Top10:")
            for i, (name, s, *_) in enumerate(top_results, 1):
                output.append(f"    {i}. {name}: {s * 100:.1f}%")

    return "\n".join(output)


def format_random_results(results):
    """格式化随机组合测试结果"""
    output = []

    output.append("=" * 50)
    output.append("【随机组合测试结果🎲】")
    output.append("=" * 50)

    chain_str = results.get("chain_str", "无")
    final_score = results.get("final_score", 0)
    test_count = results.get("test_count", 0)
    best_count = results.get("best_count", 0)

    output.append(f"\n最终组合: {chain_str}")
    output.append(f"最终匹配率: {final_score * 100:.1f}%")
    output.append(f"总测试次数: {test_count}")
    output.append(f"高分组合数: {best_count}")
    output.append(f"命中率: {best_count / test_count * 100:.1f}%" if test_count > 0 else "命中率: 0%")

    # 显示每张图片的识别结果
    final_details = results.get("final_details", [])
    if final_details:
        correct_count = sum(1 for d in final_details if d.get("correct_answer", "") == d.get("ocr_result", ""))
        total_count = len(final_details)

        output.append("\n" + "=" * 50)
        output.append(f"【最终识别结果对比】 完全正确: {correct_count}/{total_count}")
        output.append("=" * 50)
        for detail in final_details:
            idx = detail.get("image_index", 0)
            correct = detail.get("correct_answer", "")
            ocr_result = detail.get("ocr_result", "")
            match_rate = detail.get("match_rate", 0)
            status = "✓" if correct == ocr_result else "✗"
            output.append(f"  图片{idx}: 正确={correct}  识别={ocr_result}  {status} ({match_rate*100:.0f}%)")

    output.append("\n" + "-" * 50)
    output.append("【说明】")
    output.append("- 随机生成2-5个方法的组合")
    output.append("- 持续测试直到手动停止")
    output.append("- 自动保留高分组合")
    output.append("=" * 50)

    return "\n".join(output)
