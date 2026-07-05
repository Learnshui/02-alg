#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
核心处理模块

提供算法检测的核心逻辑：
- 标签检测
- 帧内检测
- 子窗口评估
"""


import logging

from typing import Dict
from typing import List
from typing import Tuple
from typing import Optional

from .utils import compute_ioa, merge_box, group_boxes_by_name


class AlgorithmProcessor:

    def __init__(self, config: Dict, logger: logging.Logger, device_id: str):
        self.config = config
        self.logger = logger
        self.device_id = device_id

    def label_check(self, frame: Dict, required_algorithm: str) -> bool:
        """
        标签判断：检查帧中是否包含所有必需的标签

        Args:
            frame: 帧数据，包含 yolov5_result 字段
            required_algorithm: 算法名称，用于获取配置中的标签

        Returns:
            bool: 所有标签都存在返回 True，否则返回 False
        """
        boxes_dict = group_boxes_by_name(frame.get("yolov5_result", []))

        if not boxes_dict:
            return False

        # 必须全部存在
        for label in self.config.get(required_algorithm, {}).get("labels_required", []):
            if label not in boxes_dict:
                return False

        # 至少存在一个
        required_any = self.config.get(required_algorithm, {}).get("labels_required_any", [])
        if required_any:
            if not any(label in boxes_dict for label in required_any):
                return False

        # 一个都不能存在
        exclude_labels = self.config.get(required_algorithm, {}).get("labels_exclude", [])
        if exclude_labels:
            if any(label in boxes_dict for label in exclude_labels):
                return False

        return True

    ####################################
    # 帧内 IOA 检测，可再次修改逻辑
    ####################################
    def intra_check(self, frame: Dict, required_algorithm: str) -> Tuple[bool, Optional[Dict]]:
        """
        帧内 IOA 检测

        支持检测两个标签类别之间的空间重叠关系。
        如果任意一对框的 IOA >= 阈值，则匹配成功。

        Args:
            frame: 帧数据，包含 yolov5_result 字段
            required_algorithm: 算法名称，用于获取配置中的标签

        Returns:
            Tuple[bool, Optional[Dict]]: (是否匹配, 匹配框信息)
        """
        boxes_dict = group_boxes_by_name(frame.get("yolov5_result", []))

        if not boxes_dict:
            return False, None

        label_a, label_b = self.config[required_algorithm]["intra_labels"][0], self.config[required_algorithm]["intra_labels"][1]

        if (label_a not in boxes_dict or label_b not in boxes_dict):
            return False, None

        boxes_a = boxes_dict[label_a]
        boxes_b = boxes_dict[label_b]

        threshold = self.config[required_algorithm]["intra_threshold"]
        threshold = threshold[0] if type(threshold) == list else float(threshold)

        fdfs = frame.get("fdfs", [])

        for box_a in boxes_a:
            for box_b in boxes_b:
                ioa = compute_ioa(box_a, box_b)
                if ioa >= threshold:
                    matched_box = {
                        "name": required_algorithm,
                        "location": merge_box(box_a, box_b)}
                    self.logger.info(f"[{self.device_id}] intra_check matched, ioa | threshold | fdfs = {ioa:.4f} | {threshold:.4f} | {fdfs}")
                    return True, matched_box
        self.logger.info(f"[{self.device_id}] intra_check dismatched, ioa | threshold | fdfs = {ioa:.4f} | {threshold:.4f} | {fdfs}")
        return False, None

    def evaluate_segment(self, frame: Dict, has_intra: bool, required_algorithm: str) -> Tuple[bool, Optional[Dict], str]:
        """
        根据配置执行不同的检测路径（两段式：先过滤后决策）

        第一段：统一过滤
            - label_check
            - intra_check（可选）

        第二段：决策
            - 根据 has_intra 决定返回匹配框

        Args:
            frame: 帧数据，包含 yolov5_result 字段
            has_intra: 是否启用帧内检测
            required_algorithm: 算法名称，用于获取配置中的标签

        Returns:
            Tuple[bool, Optional[Dict], str]: (是否满足条件, 匹配框, fdfs)
        """
        fdfs = frame.get("fdfs", [])

        # 标签检测
        if not self.label_check(frame, required_algorithm):
            return False, None, ""

        # 帧内检测
        if has_intra:
            ok, matched_box = self.intra_check(frame, required_algorithm)
            if not ok:
                return False, None, ""
            self.logger.info(f"[{self.device_id}] intra_check matched, matched_box={matched_box}, fdfs={fdfs}")
            return True, matched_box, fdfs

        self.logger.info(f"[{self.device_id}] label_check matched, fdfs={fdfs}")
        return True, frame["yolov5_result"][-1].get("location", []), fdfs
