"""
定时调度器配置（框架模板）
使用 APScheduler 实现定时同步任务
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from loguru import logger
from sync.config import settings
from sync.extractor import SourceExtractor
from sync.transformer import transform_items
from sync.loader import TargetLoader

_scheduler = None


def run_sync():
    """执行一次完整同步流程"""
    logger.info("========== 开始执行同步任务 ==========")
    try:
        extractor = SourceExtractor()
        loader = TargetLoader()

        source_data = extractor.fetch_data()
        logger.info(f"从源系统获取到 {len(source_data)} 条数据")

        if not source_data:
            logger.info("无数据需要同步")
            return

        transformed_data = transform_items(source_data)

        result = loader.create_items_batch(transformed_data)
        logger.info(f"同步完成: 总数={result['total']}, 成功={result['success']}, 失败={len(result['failed'])}")

        if result['created']:
            logger.info("创建成功的数据列表:")
            for item in result['created']:
                logger.info(f"  - {item['title']} (ID: {item['id']})")

        if result['failed']:
            logger.warning(f"失败列表: {result['failed']}")

    except Exception as e:
        logger.exception(f"同步任务执行失败: {e}")
    finally:
        logger.info("========== 同步任务结束 ==========\n")


def start_scheduler(immediate: bool = True) -> BackgroundScheduler:
    """启动调度器

    Args:
        immediate: 是否在启动后立即执行一次同步任务（默认 True）
    """
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler()
        interval_minutes = settings.sync_interval_minutes
        _scheduler.add_job(
            run_sync,
            trigger=IntervalTrigger(minutes=interval_minutes),
            id='sync_job',
            max_instances=1,
            replace_existing=True
        )
        _scheduler.start()
        logger.info(f"调度器已启动，执行间隔: {interval_minutes} 分钟")

        if immediate:
            logger.info("启动后立即执行首次同步任务...")
            run_sync()
    return _scheduler