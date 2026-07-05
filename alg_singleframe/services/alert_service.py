# services/alert_service.py
"""
告警服务
"""
import requests
from typing import Dict, Tuple

class AlertService:

    def __init__(
        self,
        alert_config,
        logger
    ):
        self.url = alert_config["url"]
        self.logger = logger

    def send(
        self,
        device_id,
        matched_boxs_dict,
        fdfs
    ) -> Dict:
        
        payload = {"n8n_feedback": {
                   "draw_boxes": [matched_boxs for matched_boxs in matched_boxs_dict.values()],
                   "fdfs": fdfs,
                   "device_id": device_id
                   }}

        try:
            response = requests.post(self.url, json=payload, timeout=5)

            self.logger.info(f"[alert] {response.status_code} {response.text}")

        except Exception as e:
            self.logger.error(f"[alert] {e}")
        return payload