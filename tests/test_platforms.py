import asyncio
import importlib
from unittest.mock import AsyncMock

import pytest

from hotboard.cli import PLATFORMS
from hotboard.platforms import qqnews
from hotboard.utils import get_time


@pytest.mark.parametrize("platform", PLATFORMS.keys())
def test_platform_import(platform: str):
    """测试所有平台模块可以正常导入"""
    module = importlib.import_module(f"hotboard.platforms.{platform}")
    assert hasattr(module, "main")


def test_qqnews_keeps_items_without_publication_time(monkeypatch: pytest.MonkeyPatch) -> None:
    published_at = 1797143563
    newslist = [
        {"id": "featured"},
        {"id": "without-time", "title": "发布时间缺失", "timestamp": -62135596800},
        {"id": "with-time", "title": "发布时间有效", "timestamp": published_at},
    ]
    response = {"idlist": [{"newslist": newslist}]}
    monkeypatch.setattr(qqnews, "http_get", AsyncMock(return_value=response))

    items = asyncio.run(qqnews.fetch())

    assert [(item.id, item.time) for item in items] == [
        ("without-time", None),
        ("with-time", get_time(published_at)),
    ]
