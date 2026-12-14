"""拟人化节奏：让自动发送的操作间隔不再机械固定。

设计原则：
- 只加"停顿"，不改变任何发送/确认逻辑；失败判定和防重复完全不受影响。
- 所有停顿都通过 ``page.wait_for_timeout`` 实现，因此测试里的 AsyncMock /
  虚拟时钟能原样兼容，无需专门打桩。
- 用环境变量 ``DOUYIN_HUMANIZE=0`` 可一键关闭（调试或追求速度时）。
"""

from __future__ import annotations

import os
import random

from playwright.async_api import Page

# 是否启用拟人化。默认开启；设为 0/false/no 关闭。
_DISABLED = {"0", "false", "no", "off"}


def humanize_enabled() -> bool:
    return os.getenv("DOUYIN_HUMANIZE", "1").strip().lower() not in _DISABLED


async def human_pause(page: Page, lo_ms: int, hi_ms: int) -> None:
    """在给定区间内等待一段随机时间，模拟真人的操作节奏。

    lo_ms <= hi_ms 由调用方保证；这里再做一次保护，避免配置写反导致负等待。
    """
    if not humanize_enabled():
        return
    if hi_ms < lo_ms:
        lo_ms, hi_ms = hi_ms, lo_ms
    await page.wait_for_timeout(random.randint(lo_ms, hi_ms))
