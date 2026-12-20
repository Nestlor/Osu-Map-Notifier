import logging

import discord
from discord.ext import commands

from .embeds import EMBED_COLOR

async def send_error(ctx: commands.Context, text: str) -> None:
    embed = discord.Embed(title="Command error", description=text, color=EMBED_COLOR)
    embed.set_author(name=str(ctx.author), icon_url=ctx.author.display_avatar.url)
    await ctx.reply(embed=embed, mention_author=False, delete_after=10)


def create_bot() -> commands.Bot:
    intents = discord.Intents.default()
    intents.message_content = True

    bot = commands.Bot(
        command_prefix="!",
        intents=intents,
    )

    @bot.event
    async def on_ready():
        logging.info("Серверов: %s", len(bot.guilds))
        for guild in bot.guilds:
            logging.info("  %s (%s), участников: %s", guild.name, guild.id, guild.member_count)

    @bot.event
    async def on_guild_join(guild):
        logging.info("Бот добавлен на сервер %s (%s)", guild.name, guild.id)

    @bot.event
    async def on_guild_remove(guild):
        logging.info("Бот удалён с сервера %s (%s)", guild.name, guild.id)

    @bot.event
    async def on_command_error(ctx: commands.Context, error: commands.CommandError,):
        if isinstance(error, commands.CommandNotFound):
            return

        if isinstance(error, commands.CommandOnCooldown):
            await send_error(ctx,
                             f"{ctx.author.mention}, попробуй еще раз"
                             f"через **{error.retry_after:.1f} сек.**")

        elif isinstance(error, commands.MissingPermissions):
            await send_error(
                ctx, f"{ctx.author.mention}, у тебя недостаточно прав для этой команды"
            )

        elif isinstance(error, commands.NoPrivateMessage):
            await send_error(ctx, "Эту команду можно использовать только на сервере")

        elif isinstance(error, commands.UserInputError):
            await send_error(
                ctx,
                f"Неверные аргументы. Пример: '{ctx.command} {ctx.command.signature}' "
            )

        else:
            logging.error(
                "Ошибка команды %s: %r", ctx.command, error, exc_info=error
            )

    return bot