"""
帮我吧系统数据提取模块
"""
from typing import List, Dict, Any, Optional
from loguru import logger
import requests
from datetime import datetime, timedelta
from sync.config import settings


class Bangwo8Extractor:
    """帮我吧系统数据提取器"""

    def __init__(self):
        self.base_url = settings.BANGWO8_BASE_URL
        self.authorization = settings.BANGWO8_AUTHORIZATION
        self.cookie = settings.BANGWO8_COOKIE
        self.field_2156 = settings.BANGWO8_FIELD_2156
        self.field_2157 = settings.BANGWO8_FIELD_2157
        self.query_days = settings.BANGWO8_QUERY_DAYS
        self.session = requests.Session()
        self._setup_session()

    def _setup_session(self):
        """设置会话头部"""
        headers = {
            'Authorization': self.authorization,
            'Content-Type': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        if self.cookie:
            headers['Cookie'] = self.cookie
        self.session.headers.update(headers)

    def _build_query(self, days_ago: int = None, field_2156: Optional[str] = None, field_2157: Optional[str] = None) -> str:
        """
        构建查询字符串
        
        Args:
            days_ago: 多少天前（默认为配置文件中的值）
            field_2156: 自定义字段1（None=使用配置值，""=禁用该条件，其他值=使用该值）
            field_2157: 自定义字段2（None=使用配置值，""=禁用该条件，其他值=使用该值）
        
        Returns:
            查询字符串
        """
        query_days = days_ago if days_ago is not None else self.query_days
        start_date = (datetime.now() - timedelta(days=query_days)).strftime("%Y-%m-%d")
        
        # None=使用配置值，""=禁用，其他值=使用该值
        if field_2156 == "":
            f2156 = None
        elif field_2156 is not None:
            f2156 = field_2156
        else:
            f2156 = self.field_2156
            
        if field_2157 == "":
            f2157 = None
        elif field_2157 is not None:
            f2157 = field_2157
        else:
            f2157 = self.field_2157
        
        # 按用户期望的顺序构建查询条件: field_2156 -> field_2157 -> createDT
        conditions = []
        if f2156:
            conditions.append(f"field_2156:{f2156}")
        if f2157:
            conditions.append(f"field_2157:{f2157}")
        conditions.append(f"createDT>={start_date}")
        
        return " ".join(conditions)

    def fetch_tickets(self, days_ago: int = None, field_2156: Optional[str] = None, field_2157: Optional[str] = None, fetch_details: bool = True) -> List[Dict[str, Any]]:
        """
        从帮我吧系统获取指定条件的工单
        
        Args:
            days_ago: 多少天前（默认为配置文件中的值）
            field_2156: 自定义字段1（可选，优先使用参数值，否则使用配置值）
            field_2157: 自定义字段2（可选，优先使用参数值，否则使用配置值）
            fetch_details: 是否获取工单详情，默认为True
        
        Returns:
            工单数据列表（包含详情）
        """
        query = self._build_query(days_ago, field_2156, field_2157)
        url = f"{self.base_url}/api/v1/tickets/search.json?query={query}"

        logger.info(f"从帮我吧系统获取工单列表: query={query}")
        logger.debug(f"请求URL: {url}")

        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            logger.debug(f"响应状态码: {response.status_code}")
            logger.debug(f"响应内容: {response.text[:500]}")
            
            result = response.json()
            ticket_list = result.get("tickets", {}).get("results", [])
            
            if fetch_details and ticket_list:
                logger.info(f"获取到 {len(ticket_list)} 条工单，开始获取详情...")
                return self._fetch_tickets_with_details(ticket_list)
            
            return ticket_list
        
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP请求错误: {e}")
            raise
        except Exception as e:
            logger.error(f"获取工单失败: {e}")
            return []

    def _fetch_tickets_with_details(self, ticket_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量获取工单详情
        
        Args:
            ticket_list: 工单列表（需包含ticketId字段）
        
        Returns:
            包含详情的工单列表
        """
        detailed_tickets = []
        
        for idx, ticket in enumerate(ticket_list):
            ticket_id = ticket.get("ticketId")
            if not ticket_id:
                logger.warning(f"第 {idx+1} 条工单缺少 ticketId，跳过")
                continue
            
            try:
                detail = self.fetch_ticket_by_id(ticket_id)
                if detail:
                    detailed_tickets.append(detail)
                    logger.debug(f"第 {idx+1}/{len(ticket_list)} 条工单详情获取成功: {ticket_id}")
                else:
                    logger.warning(f"第 {idx+1} 条工单详情获取失败: {ticket_id}")
            except Exception as e:
                logger.error(f"获取工单 {ticket_id} 详情失败: {e}")
        
        logger.info(f"工单详情获取完成，成功 {len(detailed_tickets)} 条")
        return detailed_tickets

    def fetch_ticket_by_id(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        """
        根据ID获取单条工单详情
        
        Args:
            ticket_id: 工单ID
        
        Returns:
            工单详情，如果未找到返回None
        """
        url = f"{self.base_url}/api/v1/tickets/{ticket_id}_v2.json"
        
        logger.info(f"获取工单详情: ticket_id={ticket_id}")
        logger.debug(f"请求URL: {url}")
        
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            logger.debug(f"响应状态码: {response.status_code}")
            logger.debug(f"响应内容: {response.text[:500]}")
            
            result = response.json()
            return result.get("ticket")
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP请求错误: {e}")
            raise
        except Exception as e:
            logger.error(f"获取工单详情失败: {e}")
            return None
    
    def update_ticket_field(self, ticket_id: str, field_key: str, field_value: str) -> Optional[Dict[str, Any]]:
        """
        更新工单字段
        
        Args:
            ticket_id: 工单ID
            field_key: 字段Key（如 "field_2157"）
            field_value: 字段值（如 "5218546"）
        
        Returns:
            响应结果
        """
        url = f"{self.base_url}/api/v1/tickets/{ticket_id}.json"
        
        payload = {
            "ticket": {
                "custom_fields": [
                    {
                        "key": field_key,
                        "value": field_value
                    }
                ]
            }
        }
        
        logger.info(f"更新工单字段: ticket_id={ticket_id}, {field_key}={field_value}")
        logger.debug(f"请求URL: {url}")
        logger.debug(f"请求数据: {payload}")
        
        try:
            response = self.session.put(url, json=payload, timeout=30)
            response.raise_for_status()
            
            logger.debug(f"响应状态码: {response.status_code}")
            logger.debug(f"响应内容: {response.text[:500]}")
            
            result = response.json()
            logger.info(f"工单字段更新成功: {ticket_id}")
            return result
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP请求错误: {e}")
            raise
        except Exception as e:
            logger.error(f"更新工单字段失败: {e}")
            return None