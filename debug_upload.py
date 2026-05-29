"""
调试上传流程，查看formatted_descript
"""
from sync.extractor import Bangwo8Extractor
from sync.field_mappings import FieldMapper
from sync.html_to_markdown import format_description
from sync.yunxiao_syncer import YunxiaoSyncer
from utils.logging_config import setup_logging
from loguru import logger


def main():
    setup_logging()
    
    logger.info("开始调试流程")
    
    # 1. 获取工单列表
    extractor = Bangwo8Extractor()
    logger.info("1. 获取工单列表")
    tickets = extractor.fetch_tickets(fetch_details=False)
    logger.info(f"获得 {len(tickets)} 个工单")
    
    if not tickets:
        logger.error("没有工单")
        return
    
    # 2. 取第一个工单
    ticket = tickets[0]
    ticket_id = ticket.get("ticketId")
    logger.info(f"处理工单: {ticket_id}")
    
    # 3. 获取详情
    logger.info("2. 获取工单详情")
    ticket_detail = extractor.fetch_ticket_by_id(ticket_id)
    
    # 打印原始描述
    raw_descript = ticket_detail.get("descript", "")
    logger.info(f"\n=== 原始描述 (HTML) ===\n{raw_descript}\n")
    
    # 4. 格式化
    logger.info("3. 格式化描述")
    formatted_descript = format_description(raw_descript)
    logger.info(f"\n=== 格式化后的描述 (Markdown) ===\n{formatted_descript}\n")
    
    # 5. 处理字段映射
    logger.info("4. 处理字段映射")
    mapper = FieldMapper()
    processed = mapper.process_ticket(ticket_detail)
    
    # 6. 尝试云效同步
    logger.info("5. 准备云效同步")
    syncer = YunxiaoSyncer()
    
    # 构建payload，打印出来看看
    custom_fields = processed.get("custom_fields", {})
    raw_descript_for_upload = processed.get("descript", "")
    formatted_descript_for_upload = format_description(raw_descript_for_upload)
    
    logger.info(f"\n=== 将要上传的格式化描述 ===\n{formatted_descript_for_upload}\n")
    logger.info(f"描述长度: {len(formatted_descript_for_upload)}")
    logger.info(f"描述为空? {not formatted_descript_for_upload}")


if __name__ == "__main__":
    main()
