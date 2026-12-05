"""Virtual-currency casino for The Real Olrox."""

import random
import sqlite3
import time
from pathlib import Path

import discord
from discord.ext import commands

from commands.blackjack_engine import BlackjackGame
from commands.blackjack_views import BlackjackView
from commands.economy import DB_PATH

GIF_DIR = Path(__file__).resolve().parent.parent / 'assets' / 'gifs'
DAILY_LIMIT = 100000
COOLDOWN = 0
RNG = random.SystemRandom()


def initialize():
    """Create casino ledger and refund interrupted hands on startup."""
    with sqlite3.connect(DB_PATH, timeout=10) as db:
        db.execute('BEGIN IMMEDIATE')
        db.execute(
            '''CREATE TABLE IF NOT EXISTS casino_rounds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            started INTEGER NOT NULL, wager INTEGER NOT NULL,
            fee INTEGER NOT NULL, loss INTEGER NOT NULL,
            pending INTEGER NOT NULL DEFAULT 1)''')
        rows = db.execute(
            '''SELECT id, guild_id, user_id, wager, fee
            FROM casino_rounds WHERE pending = 1'''
        ).fetchall()
        for rid, guild, user, wager, fee in rows:
            db.execute(
                '''UPDATE economy SET balance = balance + ?
                WHERE guild_id = ? AND user_id = ?''',
                (wager + fee, guild, user)
            )
            db.execute(
                '''UPDATE casino_rounds SET pending = 0, loss = 0
                WHERE id = ?''', (rid,))


def reserve(guild, user, wager, fee):
    """Reserve the maximum possible loss before accepting a wager."""
    now = int(time.time())
    with sqlite3.connect(DB_PATH, timeout=10) as db:
        db.execute('BEGIN IMMEDIATE')
        last, losses, pending = db.execute(
            '''SELECT MAX(started),
            COALESCE(SUM(CASE WHEN started > ? THEN loss ELSE 0 END), 0),
            COALESCE(SUM(pending), 0) FROM casino_rounds
            WHERE guild_id = ? AND user_id = ?''',
            (now - 86400, guild, user)
        ).fetchone()
        if pending:
            return None, 'You already have an active hand.'
        if last is not None and now - last < COOLDOWN:
            return None, f'Wait {COOLDOWN - now + last} seconds.'
        cost = wager + fee
        if losses + cost > DAILY_LIMIT:
            return None, 'This wager exceeds your daily loss allowance.'
        changed = db.execute(
            '''UPDATE economy SET balance = balance - ?
            WHERE guild_id = ? AND user_id = ? AND balance >= ?''',
            (cost, guild, user, cost)
        ).rowcount
        if not changed:
            return None, 'Insufficient Livres.'
        cursor = db.execute(
            '''INSERT INTO casino_rounds
            (guild_id, user_id, started, wager, fee, loss)
            VALUES (?, ?, ?, ?, ?, ?)''',
            (guild, user, now, wager, fee, cost)
        )
        return cursor.lastrowid, None


def settle(round_id, livres=0, gold=0, refund=False):
    """Credit a round once, in the same transaction as its closure."""
    with sqlite3.connect(DB_PATH, timeout=10) as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute(
            '''SELECT guild_id, user_id, wager, fee
            FROM casino_rounds WHERE id = ? AND pending = 1''',
            (round_id,)
        ).fetchone()
        if row is None:
            return
        guild, user, wager, fee = row
        if refund:
            livres, gold = wager + fee, 0
        loss = max(0, wager + fee - livres - gold * 1000)
        db.execute(
            '''UPDATE economy SET balance = balance + ?,
            louis_dor = louis_dor + ? WHERE guild_id = ? AND user_id = ?''',
            (livres, gold, guild, user)
        )
        db.execute(
            '''UPDATE casino_rounds SET pending = 0, loss = ?
            WHERE id = ?''', (loss, round_id)
        )


class Casino(commands.Cog):
    """Run the three virtual-currency games."""

    def __init__(self, bot):
        self.bot = bot
        initialize()

    def embed(self, title, description):
        embed = discord.Embed(
            title=f'✦ ───── {title} ───── ✦',
            description=description, color=0x74459A
        )
        if (GIF_DIR / 'still.gif').is_file():
            embed.set_thumbnail(url='attachment://still.gif')
        if (GIF_DIR / 'divider1.gif').is_file():
            embed.set_image(url='attachment://divider1.gif')
        embed.set_footer(text='THE REAL OLROX • Fortune is fickle.')
        return embed

    async def send(self, ctx, embed, **kwargs):
        files = [discord.File(GIF_DIR / name, filename=name)
                 for name in ('still.gif', 'divider1.gif')
                 if (GIF_DIR / name).is_file()]
        return await ctx.send(embed=embed, files=files, **kwargs)

    async def reject(self, ctx, reason):
        description = f'{reason}\n\n*Know your limits.*'
        if 'COMMAND USAGE' in reason:
            description = reason
        await self.send(ctx, self.embed('NOT SO FAST', description))

    async def quick_game(self, ctx, title, wager, fee, won, multiplier,
                         outcome):
        rid, error = reserve(ctx.guild.id, ctx.author.id, wager, fee)
        if error:
            await self.reject(ctx, error)
            return
        payout = wager * multiplier if won else 0
        settle(rid, livres=payout)
        net = payout - wager - fee
        status = 'VICTORY' if won else 'DEFEAT'
        description = (
            f'{ctx.author.mention}\n\n'
            f'**{status}**\n\n{outcome}\n\n'
            '☾ **ROUND COST**\n\n'
            f'**Wager:** {wager:,} Livres\n'
            f'**Entry fee:** {fee} Livres\n'
            f'**Total paid:** {wager + fee:,} Livres\n\n'
            '☾ **ROUND RESULT**\n\n'
            f'**Gross payout:** {payout:,} Livres\n'
            f'**Net change:** {net:+,} Livres\n\n'
            + ('*Well played.*' if won else '*Fortune was not yours.*')
        )
        await self.send(ctx, self.embed(title, description))

    @commands.command()
    @commands.guild_only()
    async def coinflip(self, ctx, wager: int = 0, side: str = ''):
        """Flip a coin for virtual Livres."""
        side = side.lower()
        if not 50 <= wager <= 2000 or side not in ('heads', 'tails'):
            if not 50 <= wager <= 2000:
                reason = 'Your wager must be between 50 and 2,000 Livres.'
            else:
                reason = 'Choose either heads or tails.'
            await self.reject(
                ctx,
                f'{reason}\n\n'
                '☾ **WAGER REQUIREMENTS**\n\n'
                '**Minimum:** 50 Livres\n'
                '**Maximum:** 2,000 Livres\n'
                '**Entry fee:** 10 Livres\n\n'
                '☾ **GAME INFORMATION**\n\n'
                '**Winning chance:** 50%\n'
                '**Gross payout:** 2× your wager\n\n'
                '☾ **COMMAND USAGE**\n\n'
                '`$coinflip <amount> <heads/tails>`\n'
                '**Example:** `$coinflip 100 heads`\n\n'
                '*Know your limits.*'
            )
            return
        result = RNG.choice(('heads', 'tails'))
        await self.quick_game(
            ctx, 'COINFLIP', wager, 10, result == side, 2,
            f'**Your choice:** {side.title()}\n'
            f'**Coin result:** {result.title()}\n'
            '**Winning chance:** 50%'
        )

    @commands.command()
    @commands.guild_only()
    async def dice(self, ctx, wager: int = 0, guess: int = 0):
        """Guess a fair six-sided die."""
        if not 50 <= wager <= 5000 or not 1 <= guess <= 6:
            if not 50 <= wager <= 5000:
                reason = 'Your wager must be between 50 and 5,000 Livres.'
            else:
                reason = 'Choose a number between 1 and 6.'
            await self.reject(
                ctx,
                f'{reason}\n\n'
                '☾ **WAGER REQUIREMENTS**\n\n'
                '**Minimum:** 50 Livres\n'
                '**Maximum:** 5,000 Livres (subject to daily limit)\n'
                '**Entry fee:** 15 Livres\n\n'
                '☾ **GAME INFORMATION**\n\n'
                '**Winning chance:** 1 in 6 (16.67%)\n'
                '**Gross payout:** 5× your wager\n\n'
                '☾ **COMMAND USAGE**\n\n'
                '`$dice <amount> <number>`\n'
                '**Example:** `$dice 100 6`\n\n'
                '*Choose wisely.*'
            )
            return
        result = RNG.randint(1, 6)
        await self.quick_game(
            ctx, 'DICE', wager, 15, result == guess, 5,
            f'**Your guess:** {guess}\n'
            f'**Dice result:** {result}\n'
            '**Winning chance:** 16.67%'
        )

    @commands.command()
    @commands.guild_only()
    async def blackjack(self, ctx, wager: int = 0):
        """Play blackjack against Olrox with virtual currency."""
        if not 1000 <= wager <= 5000 or wager % 1000:
            await self.reject(
                ctx,
                'Your wager must be a multiple of 1,000 Livres '
                'between 1,000 and 5,000.\n\n'
                '☾ **WAGER REQUIREMENTS**\n\n'
                '**Minimum:** 1,000 Livres\n'
                '**Maximum:** 5,000 Livres (subject to daily limit)\n'
                '**Entry fee:** 50 Livres\n\n'
                '☾ **PAYOUTS PER 1,000 LIVRES**\n\n'
                "**Victory:** 2 Louis d'or\n"
                "**Natural blackjack:** 2.5 Louis d'or\n"
                'Gold payouts are rounded down to whole coins.\n'
                '**Tie:** Wager returned; entry fee retained.\n\n'
                '☾ **COMMAND USAGE**\n\n'
                '`$blackjack <amount>`\n'
                '**Example:** `$blackjack 1000`\n\n'
                '*The cards await.*'
            )
            return
        rid, error = reserve(ctx.guild.id, ctx.author.id, wager, 50)
        if error:
            await self.reject(ctx, error)
            return
        units = wager // 1000

        def pay(result):
            settle(rid, livres=wager if result == 'push' else 0,
                   gold=2 * units if result == 'win' else
                   5 * units // 2 if result == 'natural' else 0)

        view = BlackjackView(ctx.author, BlackjackGame(), wager, pay,
                             self.embed)
        try:
            view.message = await self.send(ctx, view.embed(), view=view)
        except discord.HTTPException:
            settle(rid, refund=True)
            view.stop()
            raise
        if view.game.result is not None:
            view.finish()
            await view.message.edit(embed=view.embed(), view=view)


async def setup(bot):
    """Register the casino Cog."""
    await bot.add_cog(Casino(bot))
