"""拟人化节奏的单元测试。"""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from app import humanize


@pytest.mark.asyncio
async def test_human_pause_within_range(monkeypatch) -> None:
    """停顿时长落在指定区间内，且走 page.wait_for_timeout（便于测试注入）。"""
    monkeypatch.setenv("DOUYIN_HUMANIZE", "1")
    seen: list[int] = []

    async def record(ms: int) -> None:
        seen.append(ms)

    page = AsyncMock()
    page.wait_for_timeout = record
    await humanize.human_pause(page, 250, 700)
    assert len(seen) == 1
    assert 250 <= seen[0] <= 700


@pytest.mark.parametrize("value", ["0", "false", "NO", "off", "Off "])
@pytest.mark.asyncio
async def test_human_pause_disabled(monkeypatch, value: str) -> None:
    """环境变量关闭时完全不停顿（追求速度/调试用）。"""
    monkeypatch.setenv("DOUYIN_HUMANIZE", value)
    page = AsyncMock()
    await humanize.human_pause(page, 250, 700)
    page.wait_for_timeout.assert_not_awaited()


@pytest.mark.asyncio
async def test_human_pause_swaps_reversed_range(monkeypatch) -> None:
    """区间写反时自动纠正，不会出现负等待。"""
    monkeypatch.setenv("DOUYIN_HUMANIZE", "1")
    seen: list[int] = []

    async def record(ms: int) -> None:
        seen.append(ms)

    page = AsyncMock()
    page.wait_for_timeout = record
    await humanize.human_pause(page, 700, 250)
    assert 250 <= seen[0] <= 700


def test_enabled_defaults_true(monkeypatch) -> None:
    monkeypatch.delenv("DOUYIN_HUMANIZE", raising=False)
    assert humanize.humanize_enabled() is True
