from sqlalchemy import func, select, update, delete

from .connection import SessionFactory
import json
from .models import BeatmapSet, GuildSettings

class BeatmapRepository:
    async def count(self) -> int:
        async with SessionFactory() as session:
            result = await session.scalar(
                select(func.count()).select_from(BeatmapSet)
            )
            return result or 0

    async def add_or_update_status(self, data: dict, notification_status: str = "pending") -> bool:
        status = data.get("status") or ""

        async with SessionFactory() as session:
            existing = await session.get(BeatmapSet, data["id"])

            if existing is None:
                session.add(
                    BeatmapSet(
                        id=data["id"],
                        title=data["title"] or "",
                        artist=data["artist"] or "",
                        creator=data["creator"] or "",
                        status=status,
                        notification_status=notification_status
                    )
                )
            elif existing.status != status:
                existing.status = status
                existing.notification_status = notification_status
            else:
                return False
            await session.commit()
            return True

    async def get_pending(self) -> list[BeatmapSet]:
        async with SessionFactory() as session:
            result = await session.scalars(
                select(BeatmapSet).where(
                    BeatmapSet.notification_status == "pending"
                ).order_by(BeatmapSet.discovered_at, BeatmapSet.id)
            )
            return list(result.all())

    async def mark_sent(self, beatmapset_id: int) -> None:
        async with SessionFactory() as session:
            await session.execute(
                update(BeatmapSet).where(BeatmapSet.id == beatmapset_id).values(notification_status="sent")
            )
            await session.commit()


    async def set_channel(self, guild_id: int, channel_id: int):
        async with SessionFactory() as session:
            settings = await session.get(GuildSettings, guild_id)

            if settings is None:
                settings = GuildSettings(
                    guild_id=guild_id,
                    channel_id=channel_id
                )
                session.add(settings)
            else:
                settings.channel_id = channel_id

            await session.commit()


    async def get_all_guild_settings(self) -> list[GuildSettings]:
        async with SessionFactory() as session:
            result = await session.scalars(
                select(GuildSettings).where(
                    GuildSettings.channel_id.is_not(None)
                )
            )
            return list(result.all())

    async def get_guild_settings(self, guild_id: int) -> GuildSettings | None:
        async with SessionFactory() as session:
            return await session.get(GuildSettings, guild_id)

    async def delete_channel(self, channel_id: int) -> None:
        async with SessionFactory() as session:
            await session.execute(
                delete(GuildSettings).where(
                    GuildSettings.channel_id == channel_id
                )
            )
            await session.commit()

    async def set_enabled_modes(self, guild_id: int, modes: list[str]) -> None:
        async with SessionFactory() as session:
            settings = await session.get(GuildSettings, guild_id)

            if settings is None:
                settings = GuildSettings(
                    guild_id=guild_id,
                    enabled_modes=json.dumps(modes)
                )
                session.add(settings)
            else:
                settings.enabled_modes = json.dumps(modes)
            
            await session.commit()


    async def get_enabled_modes(self, guild_id: int) -> list[str]:
        async with SessionFactory() as session:
            settings = await session.get(GuildSettings, guild_id)

            if settings is None or not settings.enabled_modes:
                return ["osu", "taiko", "fruits", "mania"]

            return json.loads(settings.enabled_modes)