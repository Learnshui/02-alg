#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
日志服务
"""

import os
import logging
from datetime import datetime
from typing import Optional


class LoggerService:

    @staticmethod
    def get_logger(name: Optional[str] = None) -> logging.Logger:
        # 如果没有传入名称，使用模块路径作为唯一标识
        if name is None:
            name = __name__

        logger = logging.getLogger(name)

        if logger.handlers:
            return logger

        logger.setLevel(logging.INFO)

        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")

        os.makedirs(log_dir, exist_ok=True)

        log_file = os.path.join(log_dir, f"log_{datetime.now().strftime('%Y%m%d')}.log")

        formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)

        logger.addHandler(stream_handler)
        logger.addHandler(file_handler)

        return logger
