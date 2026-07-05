# ry_csjwsj 算法检测系统

## 项目概述

人员长时间玩手机检测系统，用于在视频帧序列中检测人员是否长时间玩手机（默认 2 分钟）。

## 项目结构

```
alg_ry_csjwsj/
├── config.yaml                  # 配置文件, 包含循环次数和取帧等待时间
├── app/
│   └── application.py           # 应用主类，初始化各服务并启动检测循环
├── core/
│   ├── algorithm_detector.py    # 算法检测器，主循环流程控制
│   ├── algorithm_processor.py   # 核心处理模块，帧内/帧间检测逻辑
│   ├── algorithm_validator.py   # 算法配置验证器
│   └── utils.py                  # 工具函数：IOA计算、框合并、分组等
├── services/
│   ├── logger_service.py        # 日志服务
│   ├── redis_service.py         # Redis 数据获取服务
│   └── alert_service.py         # 告警发送服务
└── manager/
    └── window_manager.py        # 窗口状态管理器
```

## 代码可更新模块说明
算法逻辑及参数需要修改时，只需修改以下文件即可，主框架保持不变：
- `core/algorithm_validator.py`的"算法配置校验器"部分
- `core/algorithm_processor.py`的"intra_check()"和"inter_check()"部分


## 组件说明

### app/application.py

应用主类，负责：
- 加载配置、初始化日志、Redis、告警服务
- 验证算法配置
- 启动检测循环（默认 10 次）

### core/algorithm_detector.py

算法检测器，核心流程：
1. 获取当前窗口状态（window_start, window_subnum）
2. 计算分段帧数 segment_frames
3. 从 Redis 获取帧数据并检查连续性（支持重试）
4. 调用 AlgorithmProcessor 评估分段
5. 根据评估结果更新窗口状态
6. 满足条件时触发告警

### core/algorithm_processor.py

核心处理模块，提供四级检测路径：
1. **仅标签检测**：帧中包含所有必需标签即通过
2. **帧内检测**：标签判断 → 计算两标签类别框之间的 IOA，满足阈值即匹配
3. **帧间检测**：标签判断 → 跨帧配对比较 IOA，计算有效帧比例
4. **帧内+帧间检测**：标签判断 → 帧内检测 → 帧间检测

针对长时间玩手机算法检测，通过algorithm_validator.py验证配置,判断是否开启帧内、帧间检测。

主要方法：
- `label_check()`: 检查帧是否包含所有必需标签
- `intra_check()`: 帧内 IOA 检测
- `inter_check()`: 帧间 IOA 检测，返回窗口内有效帧数
- `evaluate_segment()`: 判断窗口内有效帧数是否满足条件

### core/algorithm_validator.py

算法配置验证器，检查：
- 必需字段（alg_name, alg_labels）
- 帧内检测配置（intra_threshold, intra_labels）
- 帧间检测配置（window_minutes, segment_count, segment_threshold, frames_per_minute, inter_threshold, inter_labels）

### core/utils.py

工具函数：
- `compute_ioa()`: 计算两个框的 IOA
- `merge_box()`: 合并两个框取并集
- `group_boxes_by_name()`: 按标签名分组框列表
- `load_config()`: 加载 YAML 配置文件

### services/redis_service.py

Redis 服务：
- `ping()`: 连接测试
- `get_frames()`: 根据帧号范围获取检测数据（使用 ZRANGEBYSCORE）

Redis 数据格式：
- 检测数据 Key: `aio_infer_alg_redis_{device_id}`（ZSET，按 frameno 排序）

### services/alert_service.py

告警服务：
- `send()`: 发送告警请求（POST JSON，包含 draw_boxs、fdfs、device_id）

### services/logger_service.py

日志服务：
- `get_logger()`: 获取日志记录器，同时输出到控制台和文件
- 日志文件保存在 `logs/log_{timestamp}.log`

### manager/window_manager.py

窗口状态管理器：
- `get_state()`: 获取摄像头当前窗口状态 (window_start, window_subnum)
- `set_state()`: 更新窗口状态
- `check_continuity()`: 检查帧列表连续性，验证帧号是否连续且数量完整

## 工作流程

```
main.py
  └── Application.run()
        ├── RedisService.get_algorithms_from_device()  # 检查算法开关
        ├── AlgorithmConfigValidator.validate()       # 验证配置
        └── AlgorithmDetector.process() (循环)
              ├── WindowManager.get_state()           # 获取窗口状态
              ├── RedisService.get_frames()           # 获取帧数据
              ├── WindowManager.check_continuity()    # 检查连续性
              ├── AlgorithmProcessor.evaluate_segment() # 评估分段
              │     ├── label_check()                 # 标签检测
              │     ├── intra_check()                 # 帧内检测
              │     └── inter_check()                 # 帧间检测
              ├── WindowManager.set_state()           # 更新窗口
              └── AlertService.send()                 # 触发告警
```

## 依赖

- Python 3.x
- redis (redis-py)
- PyYAML
- requests