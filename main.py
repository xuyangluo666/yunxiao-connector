"""
售后服务管理平台与阿里云效平台对接系统主入口
启动定时调度器，按配置间隔执行同步任务
"""
import sys
import time
from loguru import logger
from sync.scheduler import start_scheduler
from utils.logging_config import setup_logging


def main():
    setup_logging()
    logger.info("售后服务管理平台与阿里云效平台对接系统启动")

    scheduler = start_scheduler()
    logger.info("调度器已启动，按配置间隔执行同步任务")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("收到中断信号，正在关闭调度器...")
        scheduler.shutdown()
        logger.info("服务已关闭")
        sys.exit(0)


if __name__ == "__main__":
    main()