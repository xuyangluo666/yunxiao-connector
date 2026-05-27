"""
幂等性工具函数
确保重复请求不会产生副作用
"""
import hashlib
import json
from typing import Any, Dict


def generate_idempotency_key(data: Dict[str, Any]) -> str:
    """
    根据数据生成幂等性键

    Args:
        data: 要同步的数据

    Returns:
        幂等性键（MD5哈希值）
    """
    sorted_data = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.md5(sorted_data.encode('utf-8')).hexdigest()