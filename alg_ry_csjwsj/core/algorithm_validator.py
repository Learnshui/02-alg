#!/usr/bin/env python3
# -*- coding:utf-8 -*-

"""
Algorithm configuration validator.

用于校验算法配置合法性。
"""

import logging
from typing import Any, Dict, Tuple


class AlgorithmConfigValidator:
    """算法配置校验器"""

    REQUIRED_FIELDS = {
        "alg_name": str,
        "labels_required": list,
    }

    INTRA_FIELDS = {
        "intra_labels": list,
        "intra_threshold": (int, float, list, str),
    }

    INTER_FIELDS = {
        "duration_seconds": int,
        "segment_count": int,
        "segment_threshold": (int, float),
        "fps": (int, float),
        "inter_labels": (list, str),
        "inter_threshold": (int, float, list, str),
    }

    def __init__(self, config: Dict[str, Any], logger: logging.Logger, device_id: str):
        self.config = config
        self.logger = logger
        self.device_id = device_id

    def validate(self) -> Tuple[bool, bool]:
        """
        校验算法配置

        Returns:
            has_intra, has_inter
        """

        self.logger.info(f"[{self.device_id}] Start validating algorithm config, config={self.config}")

        self._validate_required()

        has_intra = self._validate_optional(
            self.INTRA_FIELDS,
            self._check_intra
        )

        has_inter = self._validate_optional(
            self.INTER_FIELDS,
            self._check_inter
        )

        self.logger.info(
            f"[{self.device_id}] Validation passed (intra=%s, inter=%s)",
            has_intra,
            has_inter,
        )

        return has_intra, has_inter

    def _validate_required(self) -> None:
        """校验必填字段"""

        self._validate_types(self.REQUIRED_FIELDS)

        labels = self.config["labels_required"]

        if not labels:
            raise ValueError(f"[{self.device_id}] labels_required cannot be empty")

        if not all(isinstance(label, str) for label in labels):
            raise TypeError(f"[{self.device_id}] labels_required items must be str")

    def _validate_optional(
        self,
        fields: Dict[str, Any],
        validator,
    ) -> bool:
        """
        校验可选配置

        Returns:
            bool:
                是否启用该功能
        """

        if not fields.keys() <= self.config.keys():
            return False

        self._validate_types(fields)

        return validator()

    def _check_intra(self) -> bool:
        """校验intra配置"""

        labels = self.config["intra_labels"]
        threshold = self.config["intra_threshold"]

        if not labels or not threshold:
            return False

        if len(labels) % 2 != 0:
            raise ValueError(f"[{self.device_id}] intra_labels must contain label pairs")

        return True


    def _check_inter(self) -> bool:
        """校验inter配置"""

        labels = self.config["inter_labels"]
        threshold = self.config["inter_threshold"]

        if not labels or not threshold:
            return False

        if isinstance(labels, list) and not labels:
            return False

        return True

    def _validate_types(self, fields: Dict[str, Any]) -> None:
        """字段类型校验"""

        for field, expected in fields.items():

            if field not in self.config:
                raise ValueError(f"[{self.device_id}] Missing config key: {field}")

            value = self.config[field]

            if not isinstance(value, expected):
                raise TypeError(
                    f"[{self.device_id}] {field} type error, expect {expected}, got {type(value)}"
                )