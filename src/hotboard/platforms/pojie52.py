import asyncio
from enum import StrEnum
from typing import Annotated

import feedparser
import typer

from hotboard.cli_options import OutputFormatOption
from hotboard.logger import logger
from hotboard.types import HotItem, OutputFormat
from hotboard.utils import format_items_json, get_time, http_get_text

PLATFORM_NAME = "吾爱破解"


class ListType(StrEnum):
    """榜单类型"""

    DIGEST = "digest"
    HOT = "hot"
    NEW = "new"
    NEWTHREAD = "newthread"


LIST_CONFIGS: dict[str, str] = {
    ListType.DIGEST: "最新精华",
    ListType.HOT: "最新热门",
    ListType.NEW: "最新回复",
    ListType.NEWTHREAD: "最新发表",
}


async def fetch(list_type: str = "digest") -> list[HotItem]:
    """获取吾爱破解榜单"""
    url: str = f"https://www.52pojie.cn/forum.php?mod=guide&view={list_type}&rss=1"
    headers: dict[str, str] = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36",
    }
    # 获取 GBK 编码的内容并转换为 UTF-8
    content: str = await http_get_text(url, headers, encoding="gbk")
    # 解析 RSS
    feed: feedparser.util.FeedParserDict = feedparser.parse(content)
    items: list[HotItem] = []
    for entry in feed.get("entries") or []:
        link: str = str(entry.get("link"))
        hot_item: HotItem = HotItem(
            title=str(entry.get("title")),
            desc=str(entry.get("summary")),
            author=str(entry.get("author")),
            time=get_time(str(entry.get("published"))),
            url=link,
            mobile_url=link,
        )
        items.append(hot_item)
    return items


def format_output(items: list[HotItem], type_name: str, format: OutputFormat) -> str:
    """格式化输出"""
    if format == OutputFormat.JSON:
        return format_items_json(PLATFORM_NAME, items, type_name)
    else:
        lines: list[str] = [
            f"# {PLATFORM_NAME} - {type_name}\n",
            f"**总数**: {len(items)} 条\n",
        ]
        for item in items:
            lines.append(f"## {item.title}\n")
            if item.author:
                lines.append(f"- **作者**: {item.author}")
            if item.time:
                lines.append(f"- **时间**: {item.time}")
            if item.desc:
                desc_preview: str = item.desc[:100] + "..." if len(item.desc) > 100 else item.desc
                lines.append(f"- **摘要**: {desc_preview}")
            lines.append(f"- **链接**: {item.url}\n")
        return "\n".join(lines)


def main(
    type: Annotated[
        ListType,
        typer.Option(help="榜单类型：" + ", ".join([f"{k}={v}" for k, v in LIST_CONFIGS.items()])),
    ] = ListType.DIGEST,
    format: OutputFormatOption = OutputFormat.MARKDOWN,
) -> None:
    """吾爱破解论坛"""
    items: list[HotItem] = asyncio.run(fetch(type))
    type_name = LIST_CONFIGS[type]
    print(format_output(items, type_name, format))
    logger.info(f"获取 [{PLATFORM_NAME} - {type_name}] 成功，共 {len(items)} 条")
