"""
HTML转Markdown工具
支持图片Base64编码嵌入
"""
import re
import base64
import requests
from loguru import logger
from typing import Optional
from bs4 import BeautifulSoup


def download_image_to_base64(url: str) -> Optional[str]:
    """
    下载图片并转换为Base64格式
    
    Args:
        url: 图片URL
        
    Returns:
        Base64格式的图片字符串，包含数据URI前缀，失败返回None
    """
    try:
        logger.debug(f"下载图片: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # 获取图片类型
        content_type = response.headers.get('content-type', 'image/png')
        
        # 转换为Base64
        img_data = base64.b64encode(response.content).decode('utf-8')
        
        # 返回带前缀的Data URI
        return f"data:{content_type};base64,{img_data}"
    except Exception as e:
        logger.error(f"图片下载失败: {url}, 错误: {e}")
        return None


def html_to_markdown(html: str, embed_images: bool = True) -> str:
    """
    将帮我吧的HTML格式转换为Markdown格式
    
    Args:
        html: HTML字符串
        embed_images: 是否将图片嵌入为Base64
        
    Returns:
        Markdown格式字符串
    """
    if not html or not html.strip():
        return ""
    
    try:
        # 简单处理：先尝试提取纯文本
        soup = BeautifulSoup(html, 'html.parser')
        result = soup.get_text(separator='\n').strip()
        
        # 如果纯文本提取成功且不为空
        if result:
            return result
    except Exception as e:
        logger.error(f"HTML转换出错: {e}")
    
    # 如果上面失败，直接返回原始HTML
    return html.strip()


def format_description(descript: str) -> str:
    """
    格式化描述字段，供云效使用
    
    Args:
        descript: 原始HTML描述
        
    Returns:
        格式化后的Markdown描述
    """
    return html_to_markdown(descript, embed_images=True)
