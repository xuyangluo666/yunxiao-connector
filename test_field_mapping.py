"""
测试字段映射功能
"""
import json
from sync.field_mappings import FieldMapper
from sync.extractor import Bangwo8Extractor
from utils.logging_config import setup_logging


def main():
    setup_logging()
    
    print("=" * 80)
    print("完整测试 - 查询工单并获取详情")
    print("=" * 80)
    
    try:
        # 1. 初始化提取器和映射器
        logger.info("初始化提取器和映射器...")
        extractor = Bangwo8Extractor()
        mapper = FieldMapper()
        
        # 2. 查询工单列表
        print("\n" + "-" * 80)
        print("步骤 1/3: 查询工单列表")
        print("-" * 80)
        
        tickets = extractor.fetch_tickets(
            days_ago=30,
            field_2156="5218544",
            field_2157="5218547",
            fetch_details=False
        )
        
        print(f"\n成功获取 {len(tickets)} 条工单")
        
        if not tickets:
            print("无工单数据，测试结束")
            return
        
        # 显示工单列表概要
        print("\n工单列表概要:")
        for idx, ticket in enumerate(tickets, 1):
            ticket_id = ticket.get("ticketId", "N/A")
            subject = ticket.get("subject", "N/A")
            create_dt = ticket.get("createDT", "N/A")
            print(f"  {idx}. [{ticket_id}] {subject} ({create_dt})")
        
        # 3. 循环获取工单详情
        print("\n" + "-" * 80)
        print("步骤 2/3: 获取工单详情")
        print("-" * 80)
        
        # 获取第一个工单详情
        ticket_id = tickets[0]["ticketId"]
        print(f"\n获取工单详情: {ticket_id}")
        ticket_detail = extractor.fetch_ticket_by_id(ticket_id)
        
        # 4. 处理字段映射
        print("\n" + "-" * 80)
        print("步骤 3/3: 处理字段映射")
        print("-" * 80)
        
        processed = mapper.process_ticket(ticket_detail)
        
        print(f"\n工单ID: {processed.get('ticketId')}")
        print(f"标题: {processed.get('subject')}")
        
        print("\n处理后的自定义字段:")
        print("-" * 50)
        for key, value in processed.get("custom_fields", {}).items():
            print(f"  {key:20} = {value}")
        
        # 保存到文件
        with open("test_field_mapping_result.json", "w", encoding="utf-8") as f:
            json.dump(processed, f, ensure_ascii=False, indent=2)
        
        print("\n" + "=" * 80)
        print("结果已保存到: test_field_mapping_result.json")
        print("=" * 80)
        
    except Exception as e:
        logger.error(f"测试失败: {e}")
        import traceback
        print("\n堆栈跟踪:")
        print(traceback.format_exc())


if __name__ == "__main__":
    from loguru import logger
    main()
