"""
售后服务管理平台与阿里云效平台对接系统主入口
持续运行模式，定时执行同步任务
"""
import time
import json
import gc
from loguru import logger
from sync.extractor import Bangwo8Extractor
from sync.field_mappings import FieldMapper
from sync.yunxiao_syncer import YunxiaoSyncer
from sync.config import settings
from utils.logging_config import setup_logging


def sync_once():
    """
    执行一次同步任务
    """
    try:
        logger.info("=" * 60)
        logger.info("开始新的同步周期")
        
        # 初始化组件
        extractor = Bangwo8Extractor()
        mapper = FieldMapper()
        syncer = YunxiaoSyncer()
        
        # 查询工单列表
        logger.info("步骤 1: 查询帮我吧工单列表")
        tickets = extractor.fetch_tickets(fetch_details=False)
        
        logger.info(f"成功获取 {len(tickets)} 条工单")
        
        if not tickets:
            logger.info("没有工单需要同步")
            return
        
        # 获取工单详情并处理
        logger.info("步骤 2: 获取工单详情并处理字段映射")
        processed_tickets = []
        
        for i, ticket in enumerate(tickets, 1):
            ticket_id = ticket.get("ticketId")
            logger.info(f"处理工单 {i}/{len(tickets)}: {ticket_id}")
            
            try:
                ticket_detail = extractor.fetch_ticket_by_id(ticket_id)
                if ticket_detail:
                    processed = mapper.process_ticket(ticket_detail)
                    processed_tickets.append(processed)
                    logger.info(f"  ✓ 处理成功: {ticket.get('subject')}")
                else:
                    logger.error(f"  ✗ 获取详情失败: {ticket_id}")
            except Exception as e:
                logger.error(f"  ✗ 处理失败: {ticket_id} - {str(e)}")
        
        logger.info(f"成功处理 {len(processed_tickets)}/{len(tickets)} 条工单")
        
        if not processed_tickets:
            logger.info("没有工单可以同步")
            return
        
        # 同步到云效
        logger.info("步骤 3: 同步到云效")
        results = syncer.sync_tickets(processed_tickets)
        
        # 更新帮我吧字段
        logger.info("步骤 4: 更新帮我吧工单状态")
        for idx, (processed_ticket, result) in enumerate(zip(processed_tickets, results)):
            ticket_id = processed_ticket.get("ticketId")
            success = result.get("success", False)
            
            if success:
                logger.info(f"  更新帮我吧工单 [{ticket_id}] 的同步状态...")
                try:
                    extractor.update_ticket_field(ticket_id, "field_2157", "5218546")
                    result["bangwo8_updated"] = True
                except Exception as e:
                    logger.error(f"  更新帮我吧工单失败: {e}")
                    result["bangwo8_updated"] = False
                    result["bangwo8_update_error"] = str(e)
            else:
                result["bangwo8_updated"] = False
        
        # 显示结果
        success_count = sum(1 for r in results if r.get("success", False))
        updated_count = sum(1 for r in results if r.get("bangwo8_updated", False))
        logger.info(f"同步完成: {success_count}/{len(results)} 成功同步，{updated_count}/{len(results)} 更新帮我吧状态")
        
        for result in results:
            ticket_id = result.get("ticket_id")
            success = result.get("success", False)
            updated = result.get("bangwo8_updated", False)
            
            if success and updated:
                logger.info(f"✓ [{ticket_id}] 同步成功且已更新帮我吧状态")
            elif success:
                logger.info(f"✓ [{ticket_id}] 同步成功但帮我吧状态更新失败")
            else:
                logger.info(f"✗ [{ticket_id}] 同步失败")
        
        # 保存结果
        with open("last_sync_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"同步周期完成，等待 {settings.SYNC_INTERVAL_SECONDS} 秒后继续")
        
    except Exception as e:
        logger.error(f"同步失败: {e}")
        import traceback
        logger.error(traceback.format_exc())


def main():
    """
    持续运行服务，定时执行同步
    """
    setup_logging()
    logger.info("售后服务管理平台与阿里云效平台对接系统启动（持续运行模式）")
    logger.info(f"同步间隔设置: {settings.SYNC_INTERVAL_SECONDS} 秒")
    
    try:
        while True:
            try:
                sync_once()
                
                # 执行垃圾回收，释放内存
                gc.collect()
                
            except Exception as e:
                logger.error(f"同步周期发生错误: {e}")
                import traceback
                logger.error(traceback.format_exc())
            
            logger.info("=" * 60)
            time.sleep(settings.SYNC_INTERVAL_SECONDS)
            
    except KeyboardInterrupt:
        logger.info("收到中断信号，服务正在关闭...")


if __name__ == "__main__":
    main()
