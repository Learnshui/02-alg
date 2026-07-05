#!/usr/bin/env python3
# -*- coding:utf-8 -*-

"""
Algorithm configuration validator.

用于校验共享线程算法配置合法性。
"""

import logging
from typing import Any, Dict, List, Tuple


class AlgorithmConfigValidator:
    """共享线程算法配置校验器"""

    REQUIRED_FIELDS = {
        "labels_required": list,
    }

    INTRA_FIELDS = {
        "intra_labels": list,
        "intra_threshold": (int, float, list, str),
    }

    def __init__(
        self,
        config: Dict[str, Any],
        logger: logging.Logger,
        algorithms: List[str],
        device_id: str,
    ):
        self.config = config
        self.logger = logger
        self.algorithms = algorithms
        self.device_id = device_id

    def validate(self) -> Tuple[Dict[str, bool], List[str]]:
        """
        校验算法配置

        Returns:
            (
                {
                    algorithm_name: has_intra
                },
                required_algorithms
            )
        """

        self.logger.info( f"[{self.device_id}] Start validating algorithms: {self.algorithms}: {self.config}")

        alg_required_config = {}

        for algorithm in self.algorithms:

            algorithm_config = self._get_algorithm_config(algorithm)

            self._validate_required(algorithm_config)

            alg_required_config[algorithm] = self._validate_optional(
                algorithm_config,
                self.INTRA_FIELDS,
                self._check_intra,
            )

        self.logger.info(f"[{self.device_id}] Validation passed")

        return alg_required_config, self.algorithms

    def _get_algorithm_config(
        self,
        algorithm: str,
    ) -> Dict[str, Any]:
        """获取算法配置"""

        if algorithm not in self.config:
            raise ValueError(f"[{self.device_id}] Missing algorithm config: {algorithm}")

        algorithm_config = self.config[algorithm]

        if not isinstance(algorithm_config, dict):
            raise TypeError(f"[{self.device_id}] {algorithm} config must be dict")

        return algorithm_config

    def _validate_required(
        self,
        config: Dict[str, Any],
    ) -> None:
        """校验基础字段"""

        self._validate_types(config, self.REQUIRED_FIELDS, self.device_id)

        labels = config["labels_required"]

        if not labels:
            raise ValueError(f"[{self.device_id}] labels_required cannot be empty")

        if not all(isinstance(label, str) for label in labels):
            raise TypeError(f"[{self.device_id}] labels_required items must be str")

    def _validate_optional(
        self,
        config: Dict[str, Any],
        fields: Dict[str, Any],
        validator,
    ) -> bool:
        """校验可选配置"""

        if not fields.keys() <= config.keys():
            return False

        self._validate_types(config, fields, self.device_id)

        return validator(config, self.device_id)

    @staticmethod
    def _check_intra(
        config: Dict[str, Any],
        device_id: str,
    ) -> bool:
        """校验intra配置"""

        labels = config["intra_labels"]
        threshold = config["intra_threshold"]

        if not labels or not threshold:
            return False
        if not all(isinstance(label, str) for label in labels):
            raise TypeError(f"[{device_id}] intra_labels items must be str")

        if len(labels) % 2 != 0:
            raise ValueError(f"[{device_id}] intra_labels must contain label pairs")

        return True

    @staticmethod
    def _validate_types(
        config: Dict[str, Any],
        fields: Dict[str, Any],
        device_id: str,
    ) -> None:
        """字段类型校验"""

        for field, expected in fields.items():

            if field not in config:
                raise ValueError(f"[{device_id}] Missing config key: {field}")

            value = config[field]

            if not isinstance(value, expected):
                raise TypeError(f"[{device_id}] {field} type error, expect {expected}, got {type(value)}")