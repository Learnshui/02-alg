#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志管理模块
创建日志目录，按日期命名日志文件
"""

import os
import logging
import threading
from datetime import datetime
from typing import Optional


class LoggerManager:
    _instance: Optional['LoggerManager'] = None
    _logger: Optional[logging.Logger] = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_logger(cls, name: str = "algorithm_scheduler") -> logging.Logger:
        if cls._logger is None:
            with cls._lock:
                if cls._logger is None:
                    cls._logger = cls._create_logger(name)
        return cls._logger

    @staticmethod
    def _create_logger(name: str) -> logging.Logger:
        logger = logging.getLogger(name)
        logger.setLevel(logging.DEBUG)

        if logger.handlers:
            return logger

        log_dir = os.path.join(os.path.dirname(__file__), "logs")
        os.makedirs(log_dir, exist_ok=True)

        today = datetime.now().strftime("%Y%m%d")
        log_file = os.path.join(log_dir, f"log_{today}.log")

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

        return logger


def get_logger(name: str = "algorithm_scheduler") -> logging.Logger:
    return LoggerManager.get_logger(name)