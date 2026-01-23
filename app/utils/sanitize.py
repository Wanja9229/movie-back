"""
XSS 방지 유틸리티
- HTML 특수문자 이스케이프
"""

import html
import re


def sanitize_html(text: str | None) -> str | None:
    """
    HTML 특수문자 이스케이프
    - XSS 공격 방지

    Args:
        text: 원본 텍스트

    Returns:
        이스케이프된 텍스트
    """
    if text is None:
        return None

    # HTML 특수문자 이스케이프
    sanitized = html.escape(text)

    return sanitized


def strip_tags(text: str | None) -> str | None:
    """
    HTML 태그 제거

    Args:
        text: 원본 텍스트

    Returns:
        태그가 제거된 텍스트
    """
    if text is None:
        return None

    # HTML 태그 제거
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text)
