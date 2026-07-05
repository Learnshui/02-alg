# services/redis_service.py
from venv import logger
"""
Redis 数据获取模块

提供从 Redis 获取检测数据的函数
"""

import json
import redis
from typing import Dict, List, Tuple
from .logger_service import LoggerService


class RedisService:

    def __init__(self, redis_cfg):

        self.logger = LoggerService.get_logger("alg_ry_csjwsj.services.redis_service")

        self.client = redis.Redis(
            host=redis_cfg["host"],
            port=redis_cfg["port"],
            password=redis_cfg["password"],
            db=redis_cfg["db"],
            decode_responses=False
        )

        self.logger.info(f" [redis] Redis connected: {redis_cfg['host']}:{redis_cfg['port']}")

    def ping(self):

        self.client.ping()
        self.logger.info(f"[redis] Redis ping success")

    def get_frames(
        self,
        device_id,
        start_frame,
        end_frame
    ) -> List[Dict]:
        """
        从 Redis 获取指定帧范围的数据

        Args:
            device_id: 摄像头 ID
            start_frame: 起始帧号
            end_frame: 结束帧号

        Returns:
            List[Dict]: 帧数据列表
        """
        key = f"aio_infer_alg_redis_{device_id}"

        raw_frames = self.client.zrangebyscore(key, start_frame, end_frame)

        frames = []

        for item in raw_frames:
            frames.append(json.loads( item.decode("utf-8")))

        return frames
    def clear_frames(self, device_id: str) -> int:
        """
        清空指定摄像头的所有帧数据（保留 key）

        Args:
            device_id: 摄像头 ID

        Returns:
            int: 删除的元素数量
        """
        key = f"aio_infer_alg_redis_{device_id}"
        try:
            # 删除所有分数范围内的数据（从负无穷到正无穷）
            removed_count = self.client.zremrangebyscore(key, '-inf', '+inf')
            self.logger.info(f"Cleared {removed_count} frames from {device_id}")
            return removed_count
        except Exception as e:
            self.logger.error(f"clear_device_frames({device_id}) failed: {e}")
            return 0
        
    def get_algorithms_from_device(self, device_id):

        return self.client.get(f"active_devices:{device_id}")

    def get_device_trigger(self, device_id: str) -> bool:
        """
        判断摄像头是否在 Redis 中已激活

        Args:
            device_id: 摄像头 ID

        Returns:
            bool: 是否已激活
        """
        key = "active_devices"
        try:
            result = self.client.sismember(key, device_id)
            if result is None:
                self.logger.warning(f"get_device_trigger({device_id}) returned None")
                return False
            self.logger.info(f"get_device_trigger({device_id}): {result}")
            return bool(result)
        except Exception as e:
            self.logger.error(f"get_device_trigger({device_id}) failed: {e}")
            return False

    def set_device_trigger(self, device_id: str) -> bool:
        """
        将摄像头和算法列表添加到 Redis 激活集合中

        Args:
            device_id: 摄像头 ID

        Returns:
            bool: 是否成功执行
        """
        key = "active_devices"
        try:
            result = self.client.sadd(key, device_id)
            self.logger.info(f"set_device_trigger({device_id}) -> {result}")
            return True
        except Exception as e:
            self.logger.error(f"set_device_trigger({device_id}) failed: {e}")
            return False

    def activate_device(self, device_id: str) -> Tuple[bool, str]:
        """
        激活摄像头

        Args:
            device_id: 摄像头 ID

        Returns:
            bool: 是否已激活（True=已激活，False=新激活）
        """
        self.logger.info(f"Received activate device request for: {device_id}")          
        self.ping()
        if self.get_device_trigger(device_id):
            self.logger.info(f"Device {device_id} is already activated")
            return True, device_id

        self.set_device_trigger(device_id)
        self.logger.info(f"Device {device_id} has been activated")
        return False, device_id
