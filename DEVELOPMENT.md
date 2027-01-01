# 开发指南

本文档描述 Hotboard 平台实现的统一规范和最佳实践。

## 1. 文件结构

每个平台模块应遵循以下结构：

```python
# import 顺序：标准库 -> 第三方库 -> 本地库
import asyncio
from enum import StrEnum
from typing import Annotated

import typer

from hotboard.cli_options import OutputFormatOption
from hotboard.types import HotItem, OutputFormat
from hotboard.utils import http_get, http_post, get_time, format_items_json
from hotboard.logger import logger

# 常量定义
PLATFORM_NAME = "平台名称"

# 枚举定义（可选，用于多榜单类型）
class RankType(StrEnum):
    """榜单类型枚举"""
    DEFAULT = "default"
    POPULAR = "popular"

# 核心函数
async def fetch(rank_type: str = "default") -> list[HotItem]:
    """获取热榜数据"""
    ...

def format_output(items: list[HotItem], type_name: str, format: OutputFormat) -> str:
    """格式化输出"""
    ...

def main(...):
    """CLI 主函数"""
    ...
```

## 2. 常量定义

- `PLATFORM_NAME`：平台名称，用于日志和输出标题
- `RankType`：榜单类型枚举（可选，仅当平台有多个榜单时定义）

## 3. fetch 函数

`fetch` 函数负责从数据源获取热榜数据并转换为标准格式：

```python
async def fetch(rank_type: str = "default") -> list[HotItem]:
    """获取热榜数据
    
    Args:
        rank_type: 榜单类型标识
        
    Returns:
        标准化的 HotItem 列表
    """
    # 1. 构建请求参数
    url: str = "https://api.example.com/hotlist"
    headers: dict[str, str] = {"User-Agent": "..."}
    
    # 2. 发送 HTTP 请求
    result: dict[str, Any] = await http_get(url, headers)
    
    # 3. 解析响应数据
    raw_items: list[dict[str, Any]] = result.get("data", [])
    
    # 4. 转换为标准 HotItem 格式
    items: list[HotItem] = []
    for raw in raw_items:
        items.append(HotItem(
            id=raw.get("id"),
            title=raw.get("title"),
            url=raw.get("url"),
            mobile_url=raw.get("mobile_url"),
            hot=raw.get("hot_score"),
            time=get_time(raw.get("publish_time")),
            cover=raw.get("image"),
            author=raw.get("author"),
            desc=raw.get("description"),
        ))
    return items
```

**实现要点：**

- 完整的类型注解
- 使用 `dict.get()` 安全访问字段，避免 KeyError
- 时间字段统一使用 `get_time()` 转换
- 字段映射：将数据源字段映射到 HotItem 标准字段
- 避免冗余代码：直接返回字段值，不要写 `value if value else None`

## 4. format_output 函数

`format_output` 函数负责将 HotItem 列表格式化为指定输出格式：

```python
def format_output(items: list[HotItem], type_name: str, format: OutputFormat) -> str:
    """格式化输出
    
    Args:
        items: HotItem 列表
        type_name: 榜单类型名称
        format: 输出格式（JSON 或 Markdown）
        
    Returns:
        格式化后的字符串
    """
    if format == OutputFormat.JSON:
        return format_items_json(PLATFORM_NAME, items, type_name)
    
    # Markdown 格式
    lines: list[str] = [
        f"# {PLATFORM_NAME} - {type_name}\n",
        f"**总数**: {len(items)} 条\n",
    ]
    for item in items:
        lines.append(f"## {item.title}\n")
        if item.hot:
            lines.append(f"- **热度**: {item.hot}")
        if item.author:
            lines.append(f"- **作者**: {item.author}")
        if item.time:
            lines.append(f"- **时间**: {item.time}")
        lines.append(f"- **链接**: {item.url}\n")
    return "\n".join(lines)
```

**实现要点：**

- JSON 格式统一使用 `format_items_json()` 工具函数
- Markdown 格式可根据平台特点自定义显示字段
- 条件显示：仅当字段有值时才输出

## 5. main 函数

`main` 函数是 CLI 的入口，负责参数解析和流程控制：

```python
def main(
    type: Annotated[RankType, typer.Option(help="榜单类型")] = RankType.DEFAULT,
    format: OutputFormatOption = OutputFormat.MARKDOWN,
) -> None:
    """获取热榜数据"""
    items: list[HotItem] = asyncio.run(fetch(type))
    type_name = RANK_CONFIGS[type]["name"]
    print(format_output(items, type_name, format))
    logger.info(f"获取 [{PLATFORM_NAME} - {type_name}] 成功，共 {len(items)} 条")
```

**实现要点：**

- 使用 `Annotated` 声明 Typer 选项，将默认值写在等号右侧。
- 所有平台的 `--format` 复用 `hotboard.cli_options.OutputFormatOption`。
- 参数类型使用枚举提供类型安全和自动补全
- 使用 `asyncio.run()` 调用异步函数
- 日志记录使用 `logger.info()`

## 6. 类型注解规范

- 所有函数参数和返回值必须有完整的类型注解
- 局部变量建议添加类型注解以提高代码可读性
- 使用 Python 3.10+ 原生类型：`list[str]`、`dict[str, Any]`、`X | None`
- 使用 `StrEnum` 定义字符串枚举类型

## 7. 命名规范

- 常量：`UPPER_CASE`（如 `PLATFORM_NAME`）
- 类名：`PascalCase`（如 `RankType`、`HotItem`）
- 函数和变量：`snake_case`（如 `fetch`、`format_output`）
- 枚举成员：`UPPER_CASE`（如 `RankType.DEFAULT`）
- 私有函数：`_snake_case`（如 `_parse_data`）

## 8. 中英文排版规范

- 中英文之间必须添加空格（如：`获取 GitHub 热榜`）
- 中文使用全角标点：`，。：；！？`
- 英文使用半角标点：`, . : ; ! ?`
- 数字与单位之间添加空格（如：`100 条`）

## 9. 代码质量要求

- 禁止使用 try-except 捕获异常（让异常自然抛出，由调用方处理）
- 禁止在函数内部 import（所有 import 应在文件顶部）
- 禁止冗余代码：`value if value else None` 应简化为 `value`
- 及时清理未使用的变量、import 语句和注释
- 减少中间变量：对于只使用一次的变量，考虑内联

## 10. HTTP 请求工具

核心库提供了统一的 HTTP 请求工具：

- `http_get(url, headers=None, *, ssl_context=None)` 获取 JSON。只有贴吧传入专用的 `ssl.create_default_context()`，保留证书和主机名校验。
- `http_post(url, headers=None, body=None)` 发送请求体并获取 JSON。

所有 HTTP 工具的连接超时设为 5 秒，单次请求总超时设为 10 秒。HTTP 4xx 和 5xx 响应在解析前抛出异常。超时、网络错误和解析异常由调用方处理。

## 11. 时间处理

使用 `get_time()` 工具函数统一处理时间字段：

```python
from hotboard.utils import get_time

# 自动识别时间戳或时间字符串
time_str = get_time(raw_data.get("publish_time"))
```

腾讯新闻接口用 `-62135596800` 表示缺少发布时间。解析时将其转为 `None`，榜单仍保留该条新闻。

## 12. 日志记录

使用统一的 logger 进行日志记录：

```python
from hotboard.logger import logger

logger.info("操作成功")
logger.warning("警告信息")
logger.error("错误信息")
```

## 13. 测试建议

- 每个平台模块应可独立运行和测试
- 使用 `python -m hotboard.platforms.<platform>` 测试模块
- 使用 `hotboard <platform>` 测试 CLI
- 验证输出格式（JSON 和 Markdown）是否正确
- 检查字段映射是否完整（id、title、url 等）
