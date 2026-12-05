
import random
import sqlite3
import time
from pathlib import Path

import discord
from discord.ext import commands

LEVEL_ROLES = {
    5: 1572753340087926784,    # The Speaker
    10: 1572753795644137573,   # The Forgemaster
    20: 1572753942998163517,   # The Dhampir
    35: 1572754226960932954,   # The Noble
    50: 1572754321714446388    # The Vampire Messiah
}

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data" / "olrox.db"
)


def create_database():
    """Create the experience table if it does not exist."""
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS experience (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                xp INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, user_id)
            )
            """
        )


def credit_xp(connection, guild_id, user_id, amount):
    """Credit XP inside an existing transaction."""
    connection.execute(
        "INSERT INTO experience (guild_id, user_id, xp) VALUES (?, ?, ?) "
        "ON CONFLICT(guild_id, user_id) DO UPDATE SET xp = xp + excluded.xp",
        (guild_id, user_id, amount),
    )


def add_experience(guild_id, user_id, amount):
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        credit_xp(connection, guild_id, user_id, amount)


def grant_admin_xp(guild_id, user_id, amount):
    if not 1 <= amount <= 100:
        return False
    now = int(time.time())
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(
            "CREATE TABLE IF NOT EXISTS admin_xp_log (guild_id INTEGER, "
            "user_id INTEGER, amount INTEGER, granted_at INTEGER)"
        )
        connection.execute(
            "DELETE FROM admin_xp_log WHERE granted_at <= ?", (now - 86400,)
        )
        total = connection.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM admin_xp_log "
            "WHERE guild_id = ? AND user_id = ?", (guild_id, user_id)
        ).fetchone()[0]
        if total + amount > 300:
            return False
        credit_xp(connection, guild_id, user_id, amount)
        connection.execute(
            "INSERT INTO admin_xp_log VALUES (?, ?, ?, ?)",
            (guild_id, user_id, amount, now),
        )
        return True


async def notify_earned_xp(bot, member, channel, amount):
    cog = bot.get_cog("Levels")
    if cog is None:
        return
    total = get_experience(member.guild.id, member.id)
    level = calculate_level(total)[0]
    previous = calculate_level(max(0, total - amount))[0]
    try:
        await cog.update_level_role(member, level)
    except discord.HTTPException as error:
        print(f"Role update failed: {error}")
    try:
        if level > previous:
            await send_level_up(bot, member, channel, previous, level, total)
    except discord.HTTPException as error:
        print(f"Level notification failed: {error}")


async def send_level_up(bot, member, channel, previous, level, total):
    """Display the shared level-up announcement."""
    embed = discord.Embed(
        title="✦ ───── LEVEL UP ───── ✦",
        description=(
            f"꒰ Congratulations, {member.mention}! ꒱\n\n"
            f"☾ **Previous Level:** {previous}\n"
            f"☾ **New Level:** {level}\n"
            f"☾ **Total Experience:** {total} XP\n\n"
            "*Keep working and chatting!*"
        ),
        color=0x74459A,
    )
    gif_dir = Path(__file__).resolve().parent.parent / "assets" / "gifs"
    files = []
    for name, setter in (
        ("olrox5.gif", embed.set_thumbnail),
        ("divider1.gif", embed.set_image),
    ):
        path = gif_dir / name
        if path.is_file():
            files.append(discord.File(path, filename=name))
            setter(url=f"attachment://{name}")
    embed.set_footer(
        text="THE REAL OLROX • I hate Julia Belmont.",
        icon_url=bot.user.display_avatar.url,
    )
    await channel.send(embed=embed, files=files)


def get_experience(guild_id, user_id):
    """Retrieve a member's experience points."""
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT xp
            FROM experience
            WHERE guild_id = ? AND user_id = ?
            """,
            (guild_id, user_id)
        )

        result = cursor.fetchone()

        if result is None:
            return 0

        return result[0]


def calculate_level(xp):
    """Calculate a user's level and XP thresholds."""
    level = 1
    previous_xp = 0
    next_xp = 100

    while xp >= next_xp:
        level += 1
        previous_xp = next_xp
        next_xp += 50 * (level + 1)

    return level, previous_xp, next_xp


def get_leaderboard(guild_id):
    """Retrieve the ten members with the most XP."""
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT user_id, xp
            FROM experience
            WHERE guild_id = ?
            ORDER BY xp DESC, user_id ASC
            LIMIT 10
            """,
            (guild_id,)
        )

        return cursor.fetchall()


class Levels(commands.Cog):
    """Manage experience and ranks."""

    def __init__(self, bot):
        self.bot = bot
        create_database()
        self.xp_cooldowns = {}

    async def update_level_role(self, member, level):
        """Assign the appropriate role for a member's level."""
        eligible_levels = [
            required_level
            for required_level in LEVEL_ROLES
            if level >= required_level
        ]

        role_id = (
            LEVEL_ROLES[max(eligible_levels)]
            if eligible_levels
            else None
        )

        available_roles = [
            role for role in member.roles
            if role.id in LEVEL_ROLES.values()
        ]

        if role_id is None:
            if available_roles:
                await member.remove_roles(
                    *available_roles,
                    reason="Level role update"
                )
            return

        new_role = member.guild.get_role(role_id)

        if new_role is None:
            return

        old_roles = [
            role for role in available_roles
            if role.id != role_id
        ]

        if old_roles:
            await member.remove_roles(
                *old_roles,
                reason="Level progression"
            )

        if new_role not in member.roles:
            await member.add_roles(
                new_role,
                reason=f"Reached level {level}"
            )

    @commands.command(name="rank")
    @commands.guild_only()
    async def rank(self, ctx, member: discord.Member = None):
        """Display a member's experience points."""
        if member is None:
            member = ctx.author

        xp = get_experience(
            ctx.guild.id,
            member.id
        )

        level, previous_xp, next_xp = calculate_level(xp)

        progress = xp - previous_xp
        required = next_xp - previous_xp
        remaining_xp = next_xp - xp

        filled = int((progress / required) * 10)
        bar = "▰" * filled + "▱" * (10 - filled)

        embed = discord.Embed(
            title="✦ ───── RANKING ───── ✦",
            description=(
                f"☾ **Member:** {member.display_name}\n"
                f"☾ **Experience:** {xp} XP\n"
                f"☾ **Level:** {level}\n"
                f"☾ **Progress:** {bar}\n"
                f"☾ **Next Level:** {remaining_xp} XP remaining\n\n"
                "*At least you're trying.*"
            ),
            color=0x74459A
        )

        embed.set_footer(
            text="THE REAL OLROX • Richter's childhood nightmare.",
            icon_url=member.display_avatar.url
        )

        image = discord.File(
            "assets/gifs/of_course.gif",
            filename="of_course.gif"
        )

        divider = discord.File(
            "assets/gifs/divider1.gif",
            filename="divider1.gif"
        )

        embed.set_thumbnail(
            url="attachment://of_course.gif"
        )

        embed.set_image(
            url="attachment://divider1.gif"
        )

        await ctx.send(embed=embed, files=[image, divider])

    @commands.command(name="addxp")
    @commands.guild_only()
    @commands.has_permissions(administrator=True)
    async def addxp(
        self,
        ctx,
        member: discord.Member,
        amount: int
    ):
        """Grant experience points to another member."""

        if member.id == ctx.author.id:
            await ctx.send("You cannot grant XP to yourself.")
            return

        if member.bot:
            await ctx.send("You cannot grant XP to bots.")
            return

        if not 1 <= amount <= 100:
            await ctx.send("Enter an amount between 1 and 100 XP.")
            return

        if not grant_admin_xp(ctx.guild.id, member.id, amount):
            await ctx.send(
                "Limit: 100 XP per grant and "
                "300 XP per member every 24 hours."
            )
            return

        total_xp = get_experience(
            ctx.guild.id,
            member.id
        )

        level, _, _ = calculate_level(total_xp)

        try:
            await self.update_level_role(member, level)
        except discord.Forbidden:
            print("Role update failed: missing permissions.")
        except discord.HTTPException as error:
            print(f"Role update failed: {error}")

        embed = discord.Embed(
            title="✦ ───── EXPERIENCE GRANTED ───── ✦",
            description=(
                f"☾ **Member:** {member.mention}\n"
                f"☾ **XP added:** +{amount}\n"
                f"☾ **Total experience:** {total_xp} XP\n\n"
                "*Experience successfully granted.*"
            ),
            color=0x74459A
        )

        image = discord.File(
            "assets/gifs/olrox2.gif",
            filename="olrox2.gif"
        )

        divider = discord.File(
            "assets/gifs/divider1.gif",
            filename="divider1.gif"
        )

        embed.set_thumbnail(
            url="attachment://olrox2.gif"
        )

        embed.set_image(
            url="attachment://divider1.gif"
        )

        embed.set_footer(
            text="THE REAL OLROX • Experience System",
            icon_url=self.bot.user.display_avatar.url
        )

        await ctx.send(
            embed=embed,
            files=[image, divider]
        )

    @commands.command(name="leaderboard", aliases=["top"])
    @commands.guild_only()
    async def leaderboard(self, ctx):
        """Display the ten members with the most XP."""
        ranking = get_leaderboard(ctx.guild.id)

        if not ranking:
            description = (
                "No experience has been recorded yet.\n\n"
                "*How terribly disappointing.*"
            )
        else:
            positions = []

            for position, (user_id, xp) in enumerate(
                ranking, start=1
            ):
                member = ctx.guild.get_member(user_id)

                if member:
                    name = discord.utils.escape_markdown(
                        member.display_name
                    )
                else:
                    name = f"User {user_id}"

                positions.append(
                    f"☾ **{position}.** {name} — **{xp} XP**"
                )

            description = "\n".join(positions)

        embed = discord.Embed(
            title="✦ ───── LEADERBOARD ───── ✦",
            description=description,
            color=0x74459A
        )

        image = discord.File(
            "assets/gifs/laugh.gif",
            filename="laugh.gif"
        )

        divider = discord.File(
            "assets/gifs/divider5.gif",
            filename="divider5.gif"
        )

        embed.set_thumbnail(
            url="attachment://laugh.gif"
        )

        embed.set_image(
            url="attachment://divider5.gif"
        )

        embed.set_footer(
            text="THE REAL OLROX • Richter's childhood nightmare.",
            icon_url=self.bot.user.display_avatar.url
        )

        await ctx.send(
            embed=embed,
            files=[image, divider]
        )

    @commands.Cog.listener()
    async def on_message(self, message):
        """Award XP for regular server activity."""
        if message.author.bot:
            return

        if message.guild is None:
            return

        if message.content.startswith("$"):
            return

        guild_id = message.guild.id
        user_id = message.author.id
        user_key = (guild_id, user_id)

        current_time = time.monotonic()
        last_message = self.xp_cooldowns.get(user_key, 0)

        if current_time - last_message < 60:
            return

        old_xp = get_experience(guild_id, user_id)
        old_level, _, _ = calculate_level(old_xp)

        amount = random.randint(5, 15)
        add_experience(guild_id, user_id, amount)

        new_xp = get_experience(guild_id, user_id)
        new_level, _, _ = calculate_level(new_xp)

        self.xp_cooldowns[user_key] = current_time

        try:
            await self.update_level_role(
                message.author,
                new_level
            )
        except discord.Forbidden:
            print(
                "Role update failed: "
                "missing permissions or role hierarchy."
            )
        except discord.HTTPException as error:
            print(f"Role update failed: {error}")

        if new_level > old_level:
            await send_level_up(
                self.bot, message.author, message.channel,
                old_level, new_level, new_xp,
            )


async def setup(bot):
    """Register the levels Cog."""
    await bot.add_cog(Levels(bot))
