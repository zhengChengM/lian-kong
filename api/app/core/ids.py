from uuid import uuid4


def new_id(prefix: str = "") -> str:
    """生成跨库通用的字符串主键。"""
    value = uuid4().hex
    return f"{prefix}-{value}" if prefix else value
