"""
完整测试：从帮我吧查询工单并同步到云效
"""
import json
from sync.extractor import Bangwo8Extractor
from sync.field_mappings import FieldMapper
from sync.yunxiao_syncer import YunxiaoSyncer
from utils.logging_config import setup_logging
from loguru import logger


def main():
    setup_logging()
    
    print("=" * 80)
    print("完整同步流程：帮我吧 -> 云效")
    print("=" * 80)
    
    try:
        # 1. 初始化组件
        logger.info("初始化组件...")
        extractor = Bangwo8Extractor()
        mapper = FieldMapper()
        syncer = YunxiaoSyncer()
        
        # 2. 查询工单列表
        print("\n" + "-" * 80)
        print("步骤 1: 查询帮我吧工单列表")
        print("-" * 80)
        
        tickets = extractor.fetch_tickets(
            days_ago=30,
            field_2156="5218544",  # 是
            field_2157="5218547",  # 待同步
            fetch_details=False
        )
        
        print(f"成功获取 {len(tickets)} 条工单")
        
        if not tickets:
            print("没有工单需要同步")
            return
        
        # 显示工单列表
        print("\n工单列表:")
        for i, ticket in enumerate(tickets, 1):
            ticket_id = ticket.get("ticketId")
            subject = ticket.get("subject", "")
            print(f"  {i}. [{ticket_id}] {subject}")
        
        # 3. 获取所有工单详情并处理
        print("\n" + "-" * 80)
        print("步骤 2: 获取工单详情并处理字段映射")
        print("-" * 80)
        
        processed_tickets = []
        for i, ticket in enumerate(tickets, 1):
            ticket_id = ticket.get("ticketId")
            print(f"处理工单 {i}/{len(tickets)}: {ticket_id}")
            
            try:
                ticket_detail = extractor.fetch_ticket_by_id(ticket_id)
                if ticket_detail:
                    processed = mapper.process_ticket(ticket_detail)
                    processed_tickets.append(processed)
                    print(f"  ✓ 处理成功")
                else:
                    print(f"  ✗ 获取详情失败")
            except Exception as e:
                logger.error(f"处理工单失败: {e}")
                print(f"  ✗ 处理失败: {e}")
        
        print(f"\n成功处理 {len(processed_tickets)}/{len(tickets)} 条工单")
        
        if not processed_tickets:
            print("没有工单可以同步")
            return
        
        # 显示处理后的工单
        print("\n处理后的工单:")
        for ticket in processed_tickets:
            ticket_id = ticket.get("ticketId")
            subject = ticket.get("subject")
            custom_fields = ticket.get("custom_fields", {})
            print(f"  [{ticket_id}] {subject}")
            print(f"    客户名称: {custom_fields.get('客户名称')}")
            print(f"    优先级: {custom_fields.get('优先级')}")
            print(f"    严重程度: {custom_fields.get('严重程度')}")
            print(f"    缺陷类型: {custom_fields.get('缺陷类型')}")
            print(f"    业务域: {custom_fields.get('业务域')}")
            print(f"    发现版本: {custom_fields.get('发现版本')}")
        
        # 4. 同步到云效
        print("\n" + "-" * 80)
        print("步骤 3: 同步到云效")
        print("-" * 80)
        
        results = syncer.sync_tickets(processed_tickets)
        
        # 5. 更新帮我吧字段
        print("\n" + "-" * 80)
        print("步骤 4: 更新帮我吧工单状态")
        print("-" * 80)
        for idx, (processed_ticket, result) in enumerate(zip(processed_tickets, results)):
            ticket_id = processed_ticket.get("ticketId")
            success = result.get("success", False)
            
            if success:
                print(f"  更新帮我吧工单 [{ticket_id}] 的同步状态...")
                try:
                    extractor.update_ticket_field(ticket_id, "field_2157", "5218546")
                    result["bangwo8_updated"] = True
                    print(f"  ✓ 帮我吧状态更新成功")
                except Exception as e:
                    logger.error(f"  更新帮我吧工单失败: {e}")
                    result["bangwo8_updated"] = False
                    result["bangwo8_update_error"] = str(e)
                    print(f"  ✗ 帮我吧状态更新失败: {e}")
            else:
                result["bangwo8_updated"] = False
        
        # 6. 显示结果
        print("\n" + "-" * 80)
        print("同步结果")
        print("-" * 80)
        
        success_count = 0
        updated_count = 0
        for result in results:
            ticket_id = result.get("ticket_id")
            success = result.get("success", False)
            updated = result.get("bangwo8_updated", False)
            
            if success:
                success_count += 1
            if updated:
                updated_count += 1
                
            if success and updated:
                print(f"✓ [{ticket_id}] 同步成功且已更新帮我吧状态")
            elif success:
                print(f"✓ [{ticket_id}] 同步成功但帮我吧状态更新失败")
            else:
                print(f"✗ [{ticket_id}] 同步失败")
        
        print(f"\n同步完成: {success_count}/{len(results)} 成功同步，{updated_count}/{len(results)} 更新帮我吧状态")
        
        # 保存结果
        with open("sync_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print("\n结果已保存到: sync_results.json")
        
    except Exception as e:
        logger.error(f"同步失败: {e}")
        import traceback
        print(f"\n错误: {e}")
        print("\n堆栈跟踪:")
        print(traceback.format_exc())


if __name__ == "__main__":
    main()
