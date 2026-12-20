import asyncio
import logging
from pathlib import Path

from components.database.connection import create_tables, engine
from components.database.repository import BeatmapRepository
from components.osu.auth import OsuAuth
from components.osu.client import OsuClient
from components.tracker.monitor import BeatmapMonitor

from config import (
    DISCORD_TOKEN,
    OSU_CLIENT_ID,
    OSU_CLIENT_SECRET,
    validate_config,
)

from discord_bot.commands import register_commands
from discord_bot.bot import create_bot
 
LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_DIR / "bot.log", encoding="utf-8"),
    ],
)


async def main() -> None:
    validate_config()
    await create_tables()

    osu_client = OsuClient(OsuAuth(OSU_CLIENT_ID, OSU_CLIENT_SECRET)) 
    repository = BeatmapRepository()
    bot = create_bot()
    monitor = BeatmapMonitor(osu_client, repository, bot)
    register_commands(bot, osu_client, monitor)

    monitor_task: asyncio.Task | None = None

    async def setup_hook() -> None:
        nonlocal monitor_task

        synced = await bot.tree.sync()
        logging.info(
            "Синхронизировано Slash-command: %s", len(synced))

        monitor_task = asyncio.create_task(monitor.run())

    bot.setup_hook = setup_hook

    try:
        await bot.start(DISCORD_TOKEN)

    finally:
        if monitor_task is not None:
            monitor_task.cancel()

            await asyncio.gather(
                monitor_task,
                return_exceptions=True
            )


        await bot.close()
        await osu_client.close()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())