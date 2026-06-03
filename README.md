# 帮我吧 - 云效 工单同步系统

## 概述

这是一个用于将帮我吧系统的工单同步到阿里云效平台的工具，采用持久化定时运行模式。

## 功能特性

- 从帮我吧查询工单（支持自定义查询条件）
- 处理自定义字段映射
- 同步工单到云效
- 同步成功后自动更新帮我吧工单状态
- 持久化定时运行
- 日志轮转和内存管理

## 项目结构

```
yunxiao-connector/
├── config/                  # 配置文件目录
│   ├── field_mappings.yaml  # 帮我吧字段映射配置
│   └── yunxiao_mappings.yaml # 云效字段映射配置
├── sync/                    # 同步模块
│   ├── config.py            # 配置加载
│   ├── extractor.py         # 帮我吧数据提取
│   ├── field_mappings.py    # 字段映射处理
│   └── yunxiao_syncer.py    # 云效同步器
├── utils/                   # 工具模块
│   └── logging_config.py    # 日志配置（支持轮转）
├── main.py                  # 主程序入口
├── test_sync_to_yunxiao.py # 完整流程测试
├── test_field_mapping.py    # 字段映射测试
└── test_yunxiao.py          # 云效API示例
```

## 配置

1. 复制 `.env.example` 为 `.env` 并配置：
   - `BANGWO8_AUTHORIZATION`: 帮我吧认证信息
   - `BANGWO8_COOKIE`: 帮我吧 Cookie（可选）
   - `BANGWO8_FIELD_2156`: 帮我吧字段 2156 查询值
   - `BANGWO8_FIELD_2157`: 帮我吧字段 2157 查询值
   - `BANGWO8_QUERY_DAYS`: 查询天数
   - `SYNC_INTERVAL_SECONDS`: 同步间隔（秒）

2. 编辑 `config/field_mappings.yaml` 配置字段映射

3. 编辑 `config/yunxiao_mappings.yaml` 配置云效字段

## 使用

### 启动服务

直接运行即可（持续运行模式）：

```bash
python main.py
```

### 测试

```bash
# 完整同步流程测试
python test_sync_to_yunxiao.py

# 字段映射测试
python test_field_mapping.py
```

## 日志管理

- 日志文件位于 `logs/` 目录
- 每天自动轮替
- 保留最近7天的日志
- 日志格式：`日期 时间 | 级别 | 模块 | 消息`

## 内存管理

- 每次同步周期结束自动执行垃圾回收
- 临时变量会在周期结束后自动释放

## 字段映射状态

- ✅ 优先级：使用云效identifier映射
- ✅ 严重程度：使用云效identifier映射
- ✅ 缺陷类型：直接使用显示值（"功能性问题"→"功能问题"）
- ✅ 业务域：直接使用帮我吧返回的文本
- ✅ 发现版本：直接使用显示值
- ✅ 客户名称：直接使用显示值

## 日志功能

同步过程中会打印：
- 原始字段值
- 映射后的字段值
- 业务域处理状态

## 内存管理

- 每次同步周期结束自动执行垃圾回收
- 临时变量会在周期结束后自动释放
