
"""Gift and currency transfer system for The Real Olrox."""

import sqlite3
import time

import discord
from discord.ext import commands

from commands.jobs import DB_PATH
from commands.shop import SHOP_ITEMS

GIFT_MAX_LIVRES = 500
GIFT_COOLDOWN = 60


def create_gift_database():
    """Create the persistent gift cooldown table."""
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS gift_cooldowns (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                last_gift INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, user_id)
            )
            """
        )


def check_gift_cooldown(connection, guild_id, user_id):
    """Check the sender's gift cooldown inside a transaction."""
    now = int(time.time())

    result = connection.execute(
        """
        SELECT last_gift
        FROM gift_cooldowns
        WHERE guild_id = ? AND user_id = ?
        """,
        (guild_id, user_id)
    ).fetchone()

    if result is None:
        return 0

    remaining = GIFT_COOLDOWN - (now - result[0])

    return max(0, remaining)


def update_gift_cooldown(connection, guild_id, user_id):
    """Record a successful gift inside the same transaction."""
    now = int(time.time())

    connection.execute(
        """
        INSERT INTO gift_cooldowns (
            guild_id, user_id, last_gift
        )
        VALUES (?, ?, ?)
        ON CONFLICT(guild_id, user_id)
        DO UPDATE SET last_gift = excluded.last_gift
        """,
        (guild_id, user_id, now)
    )


def build_gift_embed(bot, sender, recipient, gift_text):
    """Create Olrox's animated gift confirmation."""
    embed = discord.Embed(
        title="✦ ───── GIFT DELIVERED ───── ✦",
        description=(
            f"☾ **From:** {sender.mention}\n"
            f"☾ **To:** {recipient.mention}\n\n"
            f"{gift_text}\n\n"
            "*A rather charming gesture.*"
        ),
        color=0x74459A
    )

    embed.set_thumbnail(
        url="attachment://flattered.gif"
    )

    embed.set_image(
        url="attachment://divider1.gif"
    )

    embed.set_footer(
        text=(
            "THE REAL OLROX • "
            "Generosity looks suspicious on you."
        ),
        icon_url=bot.user.display_avatar.url
    )

    return embed


def transfer_livres(guild_id, sender_id, recipient_id, amount):
    """Transfer Livres securely between two server members."""
    if amount <= 0:
        return "invalid_amount", 0

    if amount > GIFT_MAX_LIVRES:
        return "limit_exceeded", 0

    if sender_id == recipient_id:
        return "same_user", 0

    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute("BEGIN IMMEDIATE")
        remaining = check_gift_cooldown(
            connection,
            guild_id,
            sender_id
        )

        if remaining > 0:
            return "cooldown", remaining

        result = connection.execute(
            """
            UPDATE economy
            SET balance = balance - ?
            WHERE guild_id = ?
                AND user_id = ?
                AND balance >= ?
            """,
            (amount, guild_id, sender_id, amount)
        )

        if result.rowcount != 1:
            return "insufficient_funds", 0

        connection.execute(
            """
            INSERT INTO economy (guild_id, user_id, balance)
            VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id)
            DO UPDATE SET balance = balance + excluded.balance
            """,
            (guild_id, recipient_id, amount)
        )

        update_gift_cooldown(
            connection,
            guild_id,
            sender_id
        )

    return "success", 0


def transfer_item(guild_id, sender_id, recipient_id, item_id):
    """Transfer one giftable item between two inventories."""
    item = SHOP_ITEMS.get(item_id)

    if item is None:
        return "invalid_item", 0

    if not item["giftable"]:
        return "not_giftable", 0

    if sender_id == recipient_id:
        return "same_user", 0

    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute("BEGIN IMMEDIATE")
        remaining = check_gift_cooldown(
            connection,
            guild_id,
            sender_id
        )

        if remaining > 0:
            return "cooldown", remaining

        result = connection.execute(
            """
            UPDATE inventory
            SET quantity = quantity - 1
            WHERE guild_id = ?
                AND user_id = ?
                AND item_id = ?
                AND quantity >= 1
            """,
            (guild_id, sender_id, item_id)
        )

        if result.rowcount != 1:
            return "not_owned", 0

        connection.execute(
            """
            INSERT INTO inventory (
                guild_id, user_id, item_id, quantity
            )
            VALUES (?, ?, ?, 1)
            ON CONFLICT(guild_id, user_id, item_id)
            DO UPDATE SET quantity = quantity + 1
            """,
            (guild_id, recipient_id, item_id)
        )

        update_gift_cooldown(
            connection,
            guild_id,
            sender_id
        )

    return "success", 0


class Gifts(commands.Cog):
    """Handle gifts and currency transfers."""

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="gift")
    @commands.guild_only()
    async def gift(
        self,
        ctx,
        member: discord.Member = None,
        gift: str = None
    ):
        """Transfer Livres or gift an inventory item."""
        if member is None or gift is None:
            await ctx.send(
                "Specify a recipient and a gift, darling.\n"
                "Examples:\n"
                "`$gift @user 100`\n"
                "`$gift @user roses`"
            )
            return

        if member.bot:
            await ctx.send(
                "Bots have no use for your generosity, thanks though"
            )
            return

        if member.id == ctx.author.id:
            await ctx.send(
                "Giving yourself gifts? Creative"
            )
            return

        gift = gift.lower().strip()

        if gift.lstrip("-").isdigit():
            amount = int(gift)

            if amount > GIFT_MAX_LIVRES:
                await ctx.send(
                    "You reached the limit, unfortunate.\n"
                    f"Maximum transfer: **{GIFT_MAX_LIVRES:,} Livres**."
                )
                return

            status, remaining = transfer_livres(
                ctx.guild.id,
                ctx.author.id,
                member.id,
                gift
            )

            if status == "cooldown":
                await ctx.send(
                    "Patience, dear.\n"
                    f"Try again in **{remaining} seconds**."
                )
                return

            if status == "insufficient_funds":
                await ctx.send(
                    "Your purse is rather empty, poor thing."
                )
                return

            if status != "success":
                await ctx.send(
                    "The transfer could not be completed."
                )
                return

            livre_emoji = "<:livre:1573206463147544586>"

            embed = build_gift_embed(
                self.bot,
                ctx.author,
                member,
                f"{livre_emoji} **{amount:,} Livres**"
            )

            image = discord.File(
                "assets/gifs/flattered.gif",
                filename="flattered.gif"
            )

            divider = discord.File(
                "assets/gifs/divider1.gif",
                filename="divider1.gif"
            )

            await ctx.send(
                embed=embed,
                files=[image, divider]
            )
            return

        item = SHOP_ITEMS.get(gift)

        if item is None:
            await ctx.send(
                "That item doesn't exist, monsieur.\n"
                "Consult `$shop`."
            )
            return

        status, remaining = transfer_item(
            ctx.guild.id,
            ctx.author.id,
            member.id,
            gift
        )

        if status == "cooldown":
            await ctx.send(
                "Patience, dear.\n"
                f"Try again in **{remaining} seconds**."
            )
            return

        if status == "not_giftable":
            await ctx.send(
                "Some treasures are simply not meant to be shared."
            )
            return

        if status == "not_owned":
            await ctx.send(
                "You cannot give away what you do not possess."
            )
            return

        if status != "success":
            await ctx.send(
                "The gift could not be delivered."
            )
            return

        embed = build_gift_embed(
            self.bot,
            ctx.author,
            member,
            f"{item['emoji']} **{item['name']}** ×1"
        )

        image = discord.File(
            "assets/gifs/flattered.gif",
            filename="flattered.gif"
        )

        divider = discord.File(
            "assets/gifs/divider1.gif",
            filename="divider1.gif"
        )

        await ctx.send(
            embed=embed,
            files=[image, divider]
        )


async def setup(bot):
    """Register the Gifts Cog."""
    create_gift_database()
    await bot.add_cog(Gifts(bot))
