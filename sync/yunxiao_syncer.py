"""
云效同步模块
"""
import os
import json
import yaml
import requests
from pathlib import Path
from loguru import logger
from typing import Dict, Any, List, Optional
from .html_to_markdown import format_description


class YunxiaoSyncer:
    """云效同步器"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化云效同步器
        
        Args:
            config_path: YAML配置文件路径
        """
        if config_path is None:
            base_dir = Path(__file__).parent.parent
            config_path = base_dir / "config" / "yunxiao_mappings.yaml"
        
        self.config = self._load_config(config_path)
        self.api_url = self.config.get("api", {}).get("url", "")
        self.api_token = os.getenv("YUNXIAO_API_TOKEN", self.config.get("api", {}).get("token", ""))
        self.fixed_fields = self.config.get("fixed_fields", {})
        self.field_mappings = self.config.get("field_mappings", {})
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置文件"""
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
            logger.info(f"成功加载云效配置: {config_path}")
            return config
        except Exception as e:
            logger.error(f"加载配置失败: {e}")
            return {}
    
    def _map_priority(self, bangwo_priority: str) -> Optional[str]:
        """映射优先级到云效identifier"""
        priority_map = self.field_mappings.get("priority", {})
        return priority_map.get(bangwo_priority)
    
    def _map_serious_level(self, bangwo_level: str) -> Optional[str]:
        """映射严重程度到云效identifier"""
        level_map = self.field_mappings.get("seriousLevel", {})
        return level_map.get(bangwo_level)
    
    def _map_defect_type(self, bangwo_defect_type: str) -> Optional[str]:
        """映射缺陷类型到云效值 - 云效用的是'功能问题'，帮我吧是'功能性问题'"""
        defect_type_map = {
            "功能性问题": "功能问题",
            "稳定性问题": "稳定性问题",
            "性能问题": "性能问题",
            "新场景适配": "新场景适配",
            "兼容性问题": "兼容性问题",
            "交互问题": "交互问题",
            "环境问题": "环境问题",
            "服务不可用": "服务不可用",
            "需求问题": "需求问题"
        }
        return defect_type_map.get(bangwo_defect_type)
    
    def _map_business_domain(self, bangwo_business_domain: str) -> Optional[str]:
        """映射业务域到云效值"""
        business_domain_map = self.field_mappings.get("businessDomain", {})
        return business_domain_map.get(bangwo_business_domain)
    
    def create_workitem(self, processed_ticket: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        创建云效工作项
        
        Args:
            processed_ticket: 处理后的帮我吧工单
            
        Returns:
            云效返回的响应
        """
        custom_fields = processed_ticket.get("custom_fields", {})
        
        # 获取映射后的值
        priority_value = custom_fields.get("优先级")
        serious_level_value = custom_fields.get("严重程度")
        defect_type_value = custom_fields.get("缺陷类型")
        business_domain_value = custom_fields.get("业务域")
        version_value = custom_fields.get("发现版本")
        customer_name_value = custom_fields.get("客户名称")
        
        # 打印所有字段的值
        logger.info(f"原始字段值:")
        logger.info(f"  优先级: {priority_value}")
        logger.info(f"  严重程度: {serious_level_value}")
        logger.info(f"  缺陷类型: {defect_type_value}")
        logger.info(f"  业务域: {business_domain_value}")
        logger.info(f"  发现版本: {version_value}")
        logger.info(f"  客户名称: {customer_name_value}")
        
        # 映射字段
        yunxiao_priority = self._map_priority(priority_value) or "09dbb8bf7ee54cba5f2523d1ff"
        yunxiao_serious_level = self._map_serious_level(serious_level_value) or "3ece6291aeeb739c3402b99fbe"
        yunxiao_defect_type = self._map_defect_type(defect_type_value) or "功能问题"
        
        # 打印映射后的字段
        logger.info(f"映射后的字段值:")
        logger.info(f"  优先级: {yunxiao_priority}")
        logger.info(f"  严重程度: {yunxiao_serious_level}")
        logger.info(f"  缺陷类型: {yunxiao_defect_type}")
        
        # 业务域处理：直接使用帮我吧返回的文本
        yunxiao_business_domain = business_domain_value
        
        logger.info(f"  业务域 (映射后): {yunxiao_business_domain}")
        
        yunxiao_version = version_value or "7.3.5"
        yunxiao_customer_name = customer_name_value or "XX科技有限公司"
        
        # 提取纯文本描述
        raw_descript = processed_ticket.get("descript", "")
        # 直接使用原始HTML或者纯文本
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(raw_descript, 'html.parser')
            formatted_descript = soup.get_text(separator='\n').strip()
            if not formatted_descript:
                formatted_descript = raw_descript
        except:
            formatted_descript = raw_descript
        
        # 按照test_yunxiao.py完全一样的格式构建
        payload = {
            "assignedTo": self.fixed_fields.get("assignedTo"),
            "customFieldValues": {
                "priority": yunxiao_priority,
                "seriousLevel": yunxiao_serious_level,
                "7e6cd145b1edbec004adbae072": "线上环境",
                "4d648eddab44f0076c80b1702e": yunxiao_defect_type,
                "a94d7092ee53ccce25fd4cfd30": yunxiao_business_domain,
                "c40f474ad6abfa8022e2a5b0d1": yunxiao_version,
                "76b8870aefe54984080cb85ed3": "内部反馈",
                "b02f4077cea90eab1a18b74194": "不涉及",
                "5acdc85ec65b3b695b2d70cb1e": yunxiao_customer_name
            },
            "description": formatted_descript,
            "formatType": "RICHTEXT",
            "operatorId": self.fixed_fields.get("operatorId"),
            "spaceId": self.fixed_fields.get("spaceId"),
            "subject": processed_ticket.get("subject", ""),
            "verifier": self.fixed_fields.get("verifier"),
            "workitemTypeId": self.fixed_fields.get("workitemTypeId")
        }
        
        # 发送请求
        headers = {
            "x-yunxiao-token": self.api_token,
            "Content-Type": "application/json"
        }
        
        try:
            logger.info(f"上传工单到云效: {processed_ticket.get('ticketId')}")
            logger.debug(f"请求体: {json.dumps(payload, ensure_ascii=False)}")
            
            response = requests.post(
                self.api_url,
                headers=headers,
                data=json.dumps(payload)
            )
            
            result = response.json()
            logger.info(f"云效响应: {json.dumps(result, ensure_ascii=False)}")
            
            return result
        except Exception as e:
            logger.error(f"上传失败: {e}")
            return None
    
    def sync_tickets(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        同步多个工单到云效
        
        Args:
            tickets: 处理后的工单列表
            
        Returns:
            同步结果列表
        """
        results = []
        
        for i, ticket in enumerate(tickets, 1):
            logger.info(f"同步进度: {i}/{len(tickets)}")
            result = self.create_workitem(ticket)
            
            results.append({
                "ticket_id": ticket.get("ticketId"),
                "success": result is not None and ("id" in result or result.get("success", False)),
                "response": result
            })
        
        return results
