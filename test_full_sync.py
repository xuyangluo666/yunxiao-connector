"""
完整同步测试
"""
from sync.extractor import Bangwo8Extractor
from sync.field_mappings import FieldMapper
from sync.yunxiao_syncer import YunxiaoSyncer
from utils.logging_config import setup_logging
from loguru import logger


def main():
    setup_logging()
    
    logger.info("开始完整同步流程")
    
    # 1. 获取工单列表
    extractor = Bangwo8Extractor()
    tickets = extractor.fetch_tickets(fetch_details=False)
    logger.info(f"获取到 {len(tickets)} 个工单")
    
    if not tickets:
        logger.warning("没有工单需要同步")
        return
    
    # 2. 处理每个工单
    processed_tickets = []
    for ticket in tickets:
        ticket_id = ticket.get("ticketId")
        detail = extractor.fetch_ticket_by_id(ticket_id)
        if detail:
            mapper = FieldMapper()
            processed = mapper.process_ticket(detail)
            processed_tickets.append(processed)
    
    logger.info(f"成功处理 {len(processed_tickets)} 个工单")
    
    if not processed_tickets:
        logger.warning("没有工单可以同步")
        return
    
    # 3. 同步到云效
    syncer = YunxiaoSyncer()
    results = syncer.sync_tickets(processed_tickets)
    
    # 4. 更新帮我吧状态
    for result, ticket in zip(results, processed_tickets):
        ticket_id = ticket.get("ticketId")
        if result.get("success", False):
            logger.info(f"同步成功，更新帮我吧状态: {ticket_id}")
            extractor.update_ticket_field(ticket_id, "field_2157", "5218546")
    
    logger.info("同步完成")


if __name__ == "__main__":
    main()
