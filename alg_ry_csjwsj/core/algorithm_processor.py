#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
核心处理模块

提供算法检测的核心逻辑：
- 标签检测
- 帧内检测
- 帧间检测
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

    def label_check(self,frame: Dict) -> bool:
        """
        标签判断：检查帧中是否包含所有必需的标签、至少存在一个标签、一个都不能存在

        Args:
            frame: 帧数据，包含 yolov5_result 字段
    
        Returns:
            bool: 所有标签都存在返回 True，否则返回 False
        """
        boxes_dict = group_boxes_by_name(frame.get("yolov5_result",[]))

        if not boxes_dict:
            return False
            
        # 必须全部存在
        for label in self.config.get("labels_required", []):
            if label not in boxes_dict:
                return False

        # 至少存在一个
        required_any = self.config.get("labels_required_any", [])
        if required_any:
            if not any(label in boxes_dict for label in required_any):
                return False


        # 一个都不能存在
        exclude_labels = self.config.get("labels_exclude", [])
        if exclude_labels:
            if any(label in boxes_dict for label in exclude_labels):
                return False

        return True
    ####################################
    # 帧内 IOA 检测，可在此修改检测逻辑
    ####################################
    def intra_check(self,frame: Dict) -> Tuple[bool,Optional[Dict]]:
        """
        帧内 IOA 检测

        支持检测两个标签类别之间的空间重叠关系。
        如果任意一对框的 IOA >= 阈值，则匹配成功。

        Args:
            frame: 帧数据

        Returns:
            Tuple[bool, Optional[Dict]]: (是否匹配, 匹配框信息)
        """
        boxes_dict = group_boxes_by_name(frame.get("yolov5_result",[]))

        if not boxes_dict:
            return False, None
        
        label_a, label_b = self.config["intra_labels"][0], self.config["intra_labels"][1]

        if (label_a not in boxes_dict or label_b not in boxes_dict):
            return False, None

        boxes_a = boxes_dict[label_a]

        boxes_b = boxes_dict[label_b]

        threshold = self.config["intra_threshold"]

        threshold = threshold[0] if type(threshold) == list else float(threshold)

        fdfs = frame.get("fdfs", "")

        for box_a in boxes_a:

            for box_b in boxes_b:

                ioa = compute_ioa(box_a,box_b)

                if ioa >= threshold:
                    matched_box = {
                        "name":self.config["alg_name"],
                        "location": merge_box(box_a, box_b)}

                    self.logger.info(f"[{self.device_id}] intra_check matched, ioa | threshold | fdfs = {ioa:.4f} | {threshold:.4f} | {fdfs}")

                    return True, matched_box
        self.logger.info(f"[{self.device_id}] intra_check dismatched, ioa | threshold | fdfs = {ioa:.4f} | {threshold:.4f} | {fdfs}") 
        return False, None
    ####################################
    # 帧间 IOA 检测，可在此修改检测逻辑
    ####################################
    def inter_check(self, filtered_frames: List[Dict] ) -> Tuple[int, Optional[Dict], str]:
        """
        在已过滤（满足 label_check 和 intra_check）的帧列表上执行帧间检测。

        规则：
        - 满足任意一组 IOA >= threshold，即有效帧 +1

        Args:
            filtered_frames: 经过 label_check 和 intra_check 过滤后的帧列表

        Returns:
            Tuple[int, Optional[Dict], str]: (有效帧数, 最后一个匹配框, fdfs)
        """
        valid_count = 0
        last_valid_frame = None
        last_inter_box = None
        label = str(self.config["inter_labels"][0]) if type(self.config["inter_labels"]) == list else self.config["inter_labels"]
        threshold = float(self.config["inter_threshold"][0]) if type(self.config["inter_threshold"]) == list else float(self.config["inter_threshold"])  
        fdfs = ""
        for frame in filtered_frames:

            curr_boxes = group_boxes_by_name(frame.get("yolov5_result",[]))
    
            if label not in curr_boxes:
                continue

            if last_valid_frame:

                prev_boxes = group_boxes_by_name(last_valid_frame.get("yolov5_result",[]))

                if label not in prev_boxes:
                    continue

                matched = False

                for curr_box in curr_boxes[label]:

                    for prev_box in prev_boxes[label]:

                        ioa = compute_ioa(curr_box,prev_box)

                        if ioa >= threshold:
                            valid_count += 1
                            matched = True
                            last_inter_box = {
                                "name":self.config["alg_name"],
                                "location":curr_box["location"]}
                            fdfs = frame.get("fdfs", "")
                            self.logger.info(f"[{self.device_id}] inter_check matched, ioa | threshold | valid_count | fdfs = {ioa:.4f} | {threshold:.4f} | {valid_count} | {fdfs}")
                            break
                    if matched:
                        break
                if matched == False:
                    self.logger.info(f"[{self.device_id}] inter_check dismatched, ioa | threshold | valid_count | fdfs = {ioa:.4f} | {threshold:.4f} | {valid_count} | {fdfs}")
            last_valid_frame = frame
        return valid_count, last_inter_box, fdfs

    def evaluate_segment(self, frames: List[Dict], has_intra: bool, has_inter: bool) -> Tuple[bool, Optional[Dict], str]:
        """
        根据配置执行不同的检测路径（两段式：先过滤后决策）

        第一段：统一过滤
            - label_check
            - intra_check（可选）

        第二段：决策
            - 无 inter：filtered_frames 非空即通过
            - 有 inter：在 filtered_frames 上执行 _inter_check_on_frames

        Args:
            frames: 帧列表
            has_intra: 是否启用帧内检测
            has_inter: 是否启用帧间检测

        Returns:
            Tuple[bool, Optional[Dict], str]: (是否满足条件, 匹配框, fdfs)
        """
        if not frames:
            return False, None, ""


        # 标签检测和帧内检测
        filtered_frames = []
        for frame in frames:
            if not self.label_check(frame):
                continue
            if has_intra:
                ok, boxes = self.intra_check(frame)
                if not ok:
                    continue
            filtered_frames.append(frame)

        # 帧间检测
        if not has_inter:
            if filtered_frames:
                return True, boxes, filtered_frames[-1].get("fdfs", [])
            return False, None, ""
        if not filtered_frames:
            return False, None, ""

        valid_count, inter_box, fdfs = self.inter_check(filtered_frames)
       # 窗口阈值判断
        ratio = valid_count / len(frames)

        segment_satisfied = ratio >= self.config["segment_threshold"]

        self.logger.info(f"[{self.device_id}] segment_satisfied= {segment_satisfied}, valid_count= {valid_count}, ratio= {ratio:.4f}, fdfs = {fdfs}")

        return segment_satisfied, inter_box, fdfs
