import asyncio
import logging

import discord

from components.database.repository import BeatmapRepository
from components.osu.client import OsuClient, filter_beatmaps_by_mode
from config import CHECK_INTERVAL
from discord_bot.embeds import build_beatmapset_embed

logger = logging.getLogger(__name__)

MAX_LIMIT = 15


class BeatmapMonitor:
    def __init__(self, osu_client: OsuClient, repository: BeatmapRepository, bot: discord.Client):
        self.osu_client = osu_client
        self.repository = repository
        self.bot = bot
        self.interval = CHECK_INTERVAL

    async def _load_beatmapset(self, beatmapset_id: int, mode: int | None = None) -> dict | None:

        data = await self.osu_client.get_beatmapset(beatmapset_id)

        beatmaps = filter_beatmaps_by_mode(
            data.get("beatmaps", []),
            mode=mode
        )

        if not beatmaps:
            return None

        data["beatmaps"] = beatmaps

        return data

    async def _send(self, channel_id: int, content: str, embed: discord.Embed) -> bool:
        try:
            channel = self.bot.get_channel(channel_id)
            if channel is None:
                channel = await self.bot.fetch_channel(channel_id)

            await channel.send(content=content, embed=embed)
            return True
        except discord.NotFound:
            logger.warning("Канал %s не найден. Удаляю его из базы данных", channel_id)

            await self.repository.delete_channel(channel_id)
            return False

    async def publish_pending(self) -> None:
        guild_settings = await self.repository.get_all_guild_settings()
        pending = await self.repository.get_pending()

        if not guild_settings:
            logger.warning("Нет настроенных каналов для уведомлений")
            return

        for beatmapset in pending:
            try:
                data = await self.osu_client.get_beatmapsets(beatmapset.id)

                if not data:
                    continue

                failed = False

                for settings in guild_settings.copy():
                    try:
                        enabled_modes = await self.repository.get_enabled_modes(
                            settings.guild_id
                        )

                        mode_ids = {
                            "osu": 0,
                            "taiko": 1,
                            "fruits": 2,
                            "mania": 3,
                        }

                        selected_modes = [
                            mode_ids[mode]
                            for mode in enabled_modes
                            if mode in mode_ids
                        ]

                        beatmaps = [
                            beatmap
                            for beatmap in data.get("beatmaps", [])
                            if beatmap.get("mode_int") in selected_modes
                        ]

                        if not beatmaps:
                            continue

                        guild_data = data.copy()
                        guild_data["beatmaps"] = beatmaps

                        embed = build_beatmapset_embed(guild_data)

                        success = await self._send(
                            settings.channel_id,
                            "New map detected",
                            embed
                        )

                        if not success:
                            failed = True

                    except discord.HTTPException:
                        failed = True
                        logger.exception(
                            "Ошибка отправки сета %s в канал %s",
                            beatmapset.id,
                            settings.channel_id
                        )

                if not failed:
                    await self.repository.mark_sent(beatmapset.id)

            except Exception:
                logger.exception(
                    "Не удалось отправить сет %s",
                    beatmapset.id
                )


    async def run(self) -> None:
        await self.bot.wait_until_ready()

        while True:
            try:
                first_run = await self.repository.count() == 0
                status = "sent" if first_run else "pending"

                beatmapsets = await self.osu_client.get_latest_beatmapsets()
                logger.info("Получено сетов от osu! API: %s", len(beatmapsets))

                for data in reversed(beatmapsets):
                    if await self.repository.add_or_update_status(data, notification_status=status):
                        logger.info(
                            "Новый/обновлённый сет %s (%s): %s",
                            data["id"], data.get("status"), data.get("title"),
                        )

                if not first_run:
                    await self.publish_pending()
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Неожиданная ошибка мониторинга")

            await asyncio.sleep(self.interval)

    async def check_beatmapsets(self, guild_id: int, limit: int = 10, modes: list[str] | None = None) -> int:
        limit = max(1, min(limit, MAX_LIMIT))

        settings = await self.repository.get_guild_settings(guild_id)

        if settings is None or settings.channel_id is None:
            logger.warning(
                "Для сервера %s не настроен канал уведомлений",
                guild_id,
            )
            return 0

        enabled_modes = await self.repository.get_enabled_modes(guild_id=guild_id)

        beatmapsets = await self.osu_client.get_latest_beatmapsets()
        sent = 0

        for beatmapset in beatmapsets:
            if sent >= limit:
                break

            beatmapset_id = beatmapset["id"]

            try:
                data = await self.osu_client.get_beatmapsets(beatmapset_id)
                
                if not data:
                    continue

                beatmaps = [
                    beatmap
                    for beatmap in data.get("beatmaps", [])
                    if beatmap.get("mode") in enabled_modes
                ]

                if not beatmaps:
                    continue

                data["beatmaps"] = beatmaps

                embed = build_beatmapset_embed(data)

                if await self._send(settings.channel_id, "New test map detected", embed):
                    sent += 1

            except Exception:
                logger.exception("Не удалось отправить сет %s", beatmapset_id)

        logger.info(
            "Проверка завершена | режимы: %s | отправлено: %s/%s",
            enabled_modes,
            sent,
            limit
        )

        return sent
