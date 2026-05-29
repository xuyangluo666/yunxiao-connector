"""
字段映射配置和处理模块
"""
import os
import yaml
from typing import Dict, Any, List, Optional
from pathlib import Path
from loguru import logger


def load_mappings_from_yaml(yaml_path: Optional[str] = None) -> tuple[Dict[str, str], Dict[str, Dict[str, str]]]:
    """
    从YAML文件加载映射配置
    
    Args:
        yaml_path: YAML配置文件路径，如果为None则使用默认路径
        
    Returns:
        (field_key_mappings, field_value_mappings)
    """
    if yaml_path is None:
        # 默认配置文件路径
        base_dir = Path(__file__).parent.parent
        yaml_path = base_dir / "config" / "field_mappings.yaml"
    
    try:
        if os.path.exists(yaml_path):
            with open(yaml_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
            key_mappings = config.get("field_key_mappings", {})
            value_mappings = config.get("field_value_mappings", {})
            logger.info(f"成功加载字段映射配置: {yaml_path}")
            return key_mappings, value_mappings
    except Exception as e:
        logger.warning(f"加载YAML配置失败，使用默认配置: {e}")
    
    # 默认配置作为后备
    return FIELD_KEY_MAPPINGS, FIELD_VALUE_MAPPINGS


# ==================== 默认字段映射配置（作为后备）
FIELD_KEY_MAPPINGS = {
    "field_14": "客户名称",
    "field_2156": "是否同步云效",
    "field_2157": "云效同步状态",
    "field_2158": "严重程度",
    "field_2159": "缺陷类型",
    "field_2160": "业务域",
    "field_2161": "发现版本",
    "field_2162": "优先级"
}

FIELD_VALUE_MAPPINGS = {
    "field_2156": {
        "5218544": "是",
        "5218545": "否",
    },
    "field_2157": {
        "5218547": "待同步",
        "5218546": "已同步",
    },
    "field_2158": {
        "5219144": "1-致命",
        "5219145": "2-严重",
        "5219146": "3-一般",
        "5219147": "4-轻微",
    },
    "field_2159": {#缺陷类型
        "5219151": "稳定性问题",
        "5219150": "功能性问题",
        "5219152": "性能问题",
        "5219153": "新场景适配",
        "5219154": "兼容性问题",
        "5219155":"交互问题",
        "5219156":"环境问题",
        "5219157":"服务不可用",  
        "5219158":"需求问题",     
    },
    "field_2160": {#业务域
        "5219159": "RPA-编辑侧",
        "5219160": "AI算法",
        "5219161": "comman-公共基建",
        "5219162": "控制器&运营平台",
        "5219163": "Agent-业务",
        "5219164": "RPA-核心引擎",
        "5219165": "RPA-执行侧",
    },
    "field_2161": {#发现版本
        "5219166": "7.3.5",
        "5219167": "7.3.4",
        "5219168": "7.3.3",
        "5219169": "7.3.0",
        "5219170": "7.2.0",
        "5219171": "7.1.0",
        "5219172": "7.0.0",
        "5219173": "6.9.0",
        "5219174": "6.8.0",
        "5219175": "6.7.0",
        "5219176": "6.6.0",
        "5219177": "6.5.0",
        "5219178": "6.5.0之前版本",
    },
    "field_2162": {#优先级
        "5219180": "低",
        "5219181": "中",
        "5219182": "高",
        "5219183": "紧急",
    }
}


class FieldMapper:
    """
    字段映射处理器
    """
    
    def __init__(
        self,
        key_mappings: Optional[Dict[str, str]] = None,
        value_mappings: Optional[Dict[str, Dict[str, str]]] = None,
        yaml_config_path: Optional[str] = None
    ):
        """
        初始化字段映射器
        
        Args:
            key_mappings: 字段键名映射表
            value_mappings: 字段值映射表
            yaml_config_path: YAML配置文件路径（优先使用）
        """
        if yaml_config_path or key_mappings is None:
            # 从YAML文件加载配置
            loaded_key_mappings, loaded_value_mappings = load_mappings_from_yaml(yaml_config_path)
            self.key_mappings = key_mappings or loaded_key_mappings
            self.value_mappings = value_mappings or loaded_value_mappings
        else:
            self.key_mappings = key_mappings or FIELD_KEY_MAPPINGS
            self.value_mappings = value_mappings or FIELD_VALUE_MAPPINGS
    
    def map_field_key(self, field_key: str) -> str:
        """
        映射字段键名
        
        Args:
            field_key: 原始字段键名
            
        Returns:
            映射后的字段名
        """
        return self.key_mappings.get(field_key, field_key)
    
    def map_field_value(self, field_key: str, field_value: Any) -> Any:
        """
        映射字段值
        
        Args:
            field_key: 字段键名
            field_value: 原始字段值
            
        Returns:
            映射后的字段值
        """
        # 如果是列表或字典，直接返回不映射
        if isinstance(field_value, (list, dict)):
            return field_value
        
        # 转换为字符串后查找映射
        str_value = str(field_value)
        field_mappings = self.value_mappings.get(field_key, {})
        
        if str_value in field_mappings:
            return field_mappings[str_value]
        
        return field_value
    
    def process_custom_fields(self, custom_fields: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        处理自定义字段列表，转换为字典格式并映射值
        
        Args:
            custom_fields: 原始自定义字段列表
            
        Returns:
            处理后的字段字典
        """
        result = {}
        
        for field in custom_fields:
            key = field.get("key")
            value = field.get("value")
            
            if not key:
                continue
                
            # 映射键名和值
            mapped_key = self.map_field_key(key)
            mapped_value = self.map_field_value(key, value)
            
            result[mapped_key] = mapped_value
            
        return result
    
    def process_ticket(self, ticket: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理单个工单详情，转换自定义字段
        
        Args:
            ticket: 原始工单详情
            
        Returns:
            处理后的工单详情
        """
        processed_ticket = ticket.copy()
        
        # 处理自定义字段
        if "custom_fields" in ticket:
            custom_fields = ticket["custom_fields"]
            processed_fields = self.process_custom_fields(custom_fields)
            
            # 替换原始custom_fields
            processed_ticket["custom_fields"] = processed_fields
            
        return processed_ticket
    
    def process_tickets(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量处理工单列表
        
        Args:
            tickets: 原始工单列表
            
        Returns:
            处理后的工单列表
        """
        return [self.process_ticket(ticket) for ticket in tickets]


# 默认映射器实例（从YAML加载）
default_mapper = FieldMapper()
