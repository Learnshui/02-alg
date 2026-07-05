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
    # 帧内 IOA 检测，在此修改代码
    ####################################
    def intra_check(self,frame: Dict) -> Tuple[bool,Optional[Dict]]:
        """
        帧内person的个数判断。
        如果person数 >= 阈值，则匹配成功。

        Args:
            frame: 帧数据

        Returns:
            Tuple[bool, Optional[Dict]]: (是否匹配, 匹配框信息)
        """
        boxes_dict = group_boxes_by_name(frame.get("yolov5_result",[]))

        if not boxes_dict:
            return False, None

        fdfs = frame.get("fdfs", [])

        person_count = len(boxes_dict["person"])

        if person_count >= self.config["person_count_threshold"]:
            boxes_all = []
            for boxs in boxes_dict["person"]:
                boxes_all.append(boxs["location"])
            matched_box = {
                        "name":self.config["alg_name"],
                        "location": boxes_all}
            self.logger.info(f"[{self.device_id}] intra_check matched, person_count | threshold | fdfs = {person_count} | {self.config['person_count_threshold']} | {fdfs}")
            return True, matched_box

            

        self.logger.info(f"[{self.device_id}] intra_check dismatched, person_count | threshold | fdfs = {person_count} | {self.config['person_count_threshold']} | {fdfs}") 
        return False, None
    ####################################
    # 帧间 IOA 检测，在此修改代码
    ####################################
    def inter_check(self, frames: List[Dict], boxes: Optional[Dict]) -> Tuple[int, Optional[Dict], str]:
        """
        在已过滤（满足 label_check 和 intra_check）的帧列表上执行帧间检测。

        Args:
            filtered_frames: 经过 label_check 和 intra_check 过滤后的帧列表
            boxes: 帧内检测的匹配框信息
        规则：
        - 满足任意一组 IOA <= threshold，即有效帧 +1

        Returns:
            Tuple[int, Optional[Dict], str]: (有效帧数, 最后一个匹配框, fdfs)
        """
        valid_count = len(frames)

        fdfs = frames[-1].get("fdfs", [])

        self.logger.info(f"[{self.device_id}] inter_check finished, valid_count | fdfs = {valid_count} | {fdfs}")

        return valid_count, boxes, fdfs

    def evaluate_segment(self, frames: List[Dict], has_intra: bool, has_inter: bool) -> Tuple[bool, Optional[Dict], str]:
        """
        根据配置执行不同的检测路径,其中帧间检测包含窗口检测

        检测路径：
        1. 仅标签检测：标签判断
        2. 帧内检测：标签判断 → 帧内检测
        3. 帧间检测：标签判断 → 帧间检测
        4. 帧内+帧间检测：标签判断 → 帧内检测 → 帧间检测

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

        valid_count, inter_box, fdfs = self.inter_check(filtered_frames, boxes)
        
        ratio = valid_count / len(frames)

        segment_satisfied = ratio >= self.config["segment_threshold"]

        self.logger.info(f"[{self.device_id}] segment_satisfied= {segment_satisfied}, valid_count= {valid_count}, ratio= {ratio:.4f}, fdfs = {fdfs}")

        return segment_satisfied, inter_box, fdfs
