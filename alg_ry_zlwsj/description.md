# 算法检测系统逻辑流程

## 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        main.py                                  │
│                     程序入口 (camera_001)                        │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Application                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 初始化阶段                                                │   │
│  │  1. 加载 config.yaml                                     │   │
│  │  2. 初始化 LoggerService                                  │   │
│  │  3. 初始化 RedisService                                   │   │
│  │  4. 初始化 AlertService                                   │   │
│  │  5. AlgorithmConfigValidator 验证配置                     │   │
│  │     → 返回 (has_intra, has_inter)                        │   │
│  │  6. 初始化 AlgorithmProcessor                            │   │
│  └──────────────────────────────────────────────────────────┘   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    run() 主循环                                  │
│                 max_process_loops 次迭代                         │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AlgorithmDetector.process()                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │
          ┌─────────────────┼─────────────────┐
          ▼                 ▼                 ▼
┌──────────────────┐ ┌──────────────┐ ┌──────────────────┐
│  WindowManager    │ │  RedisService│ │  计算 segment    │
│  获取窗口状态     │ │  获取帧数据   │ │  segment_frames    │⬅──────────────────────│
│  (window_start,   │ │  get_frames()│ │  segment_count   │                        │
│   window_subnum)  │ │              │ │                  │                        │
└──────────────────┘ └──────┬───────┘ └──────────────────┘                         │
                            │                                                      │
                            ▼                                                      │
┌─────────────────────────────────────────────────────────────────┐                │
│              WindowManager.check_continuity()                    │               │
│                  检查帧序列连续性                                 │                │
│  ┌──────────────────────────────────────────────────────────┐   │                │
│  │ • 验证帧号连续                                             │   │                │
│  │ • 验证帧数量充足                                           │   │                │
│  │ • 若不连续：重试 max_retries 次                            │   │                 │
│  │ • 重试间隔 retry_interval 秒                               │   │                │
│  └──────────────────────────────────────────────────────────┘   │                 │
└───────────────────────────┬─────────────────────────────────────┘                 │
                            │连续？                                                  │
            ┌───────────────┴───────────────┐                                       │
            │                               │                                       │
            ▼                               ▼                                       │
         Yes                                No                                      │
            │                               │                                       │
            ▼                               ▼                                       │
┌───────────────────┐            ┌─────────────────────────┐                        │
│ AlgorithmProcessor│            │ 返回 status:continue     │                        │
│ .evaluate_segment │            │ 更新 window_start        │─────────────────────────
│                   │            │ 重置 window_subnum=0    │
└─────────┬─────────┘            └─────────────────────────┘
          │                  
          ▼                  
┌─────────────────────────────────────────────────────────────────┐
│               evaluate_segment() 检测路径                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ 检测路径决策                                               │    │
│  │                                                          │    │
│  │   has_intra=F, has_inter=F → 路径1: 仅标签检测           │    │
│  │   has_intra=T, has_inter=F → 路径2: 标签+帧内检测        │    │
│  │   has_intra=F, has_inter=T → 路径3: 标签+帧间检测        │    │
│  │   has_intra=T, has_inter=T → 路径4: 标签+帧内+帧间检测  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      检测结果处理                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  segment_satisfied ?                                            │
│                                                                  │
│  ┌─────────────────────────┐    ┌─────────────────────────────┐ │
│  │ True                    │    │ False                       │ │
│  │ window_subnum++         │    │ window_subnum = 0           │ │
│  └────────────┬───────────┘    └────────────┬───────────────┘ │
│               │                             │                  │
│               ▼                             │                  │
│  ┌─────────────────────────┐               │                  │
│  │ window_subnum >=        │               │                  │
│  │ segment_count ?          │               │                  │
│  │                         │               │                  │
│  │  Yes → 触发告警         │               │                  │
│  │       AlertService      │               │                  │
│  │       .send()           │               │                  │
│  │       重置 window       │               │                  │
│  │       _subnum=0         │               │                  │
│  │                         │               │                  │
│  │  No → 继续下一窗口     │               │                  │
│  └────────────┬───────────┘               │                  │
│               │                             │                  │
│               └──────────────┬──────────────┘                  │
│                              ▼                                  │
│                   ┌─────────────────────┐                      │
│                   │ 更新窗口状态         │                      │
│                   │ window_start =      │                      │
│                   │   window_end + 1    │                      │
│                   │ WindowManager       │                      │
│                   │ .set_state()        │                      │
│                   └─────────────────────┘                      │
└─────────────────────────────────────────────────────────────────┘
```


## 数据流

```
Redis (aio_infer_alg_redis_{camera_id})
  │  zrangebyscore(start, end)
  ▼
frames: List[Dict]
  │
  ├─ frameno: int
  ├─ fdfs: str
  └─ yolov5_result: List[Dict]
       │
       ├─ name: str  (标签名: "person", "phone")
       └─ location: [x1, y1, x2, y2]
```

## 窗口状态管理

```
WindowManager._window_cache[camera_id] = (window_start, window_subnum)

window_start:  窗口起始帧号
window_subnum: 连续满足条件的子窗口计数

窗口推进:
  window_end = window_start + segment_frames - 1
  window_start = window_end + 1  (下一窗口)
```

## 告警返回接口格式

### AlertService.send() 告警Payload

```json
{
  "n8n_feedback": {
    "draw_boxs": [
      {
        "name": "算法名称 (alg_name)",
        "location": [x1, y1, x2, y2]
      }
    ],
    "fdfs": "文件路径字符串",
    "device_ip": "摄像头ID (camera_id)"
  }
}
```

### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `n8n_feedback` | object | 告警反馈根对象 |
| `n8n_feedback.draw_boxs` | array | 需要绘制的框列表 |
| `n8n_feedback.draw_boxs[].name` | string | 算法名称，来自 `alg_name` 配置 |
| `n8n_feedback.draw_boxs[].location` | array | 框坐标 `[x1, y1, x2, y2]`，来自帧间检测匹配的框 |
| `n8n_feedback.fdfs` | string | 文件路径，来自触发告警的帧数据 |
| `n8n_feedback.device_id` | string | 摄像头设备ID，来自 `camera_id` |



### HTTP 请求详情

- **Method**: POST
- **Content-Type**: application/json
- **Timeout**: 5秒
- **Payload示例**:
```json
{
  "n8n_feedback": {
    "draw_boxs": [
      {
        "name": "ry_zlwsj",
        "location": [100, 200, 350, 480]
      }
    ],
    "fdfs": "/path/to/video/frame_001.jpg",
    "device_id": "camera_001"
  }
}
```

# Web端接口字段   
| 字段 | 类型 | 说明 |
|------|------|------|
| `algorithms` | array  | 算法名称列表 |
| `device_id` | string | 摄像头设备ID，来自 `camera_id` |
| `alg_configs` | Dict | 算法配置对象 |
```
  "alg_name": "alg_ry_csjwsj",
  "alg_labels": ["ry_wsj", "person"],

  # 帧内
  "intra_iou_thres": 0.01,
  "intra_iou_labels": ["person", "ry_wsj"],

  # 帧间
  "inter_iou_thres": 0.8,
  "inter_iou_labels": "ry_wsj",

  # 窗口
  "window_minutes": 2,
  "segment_count": 2,
  "segment_threshold": 0.1,
  "frames_per_minute": 30
  ```

