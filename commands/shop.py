
"""Olrox's item catalogue because yes, I know you want to buy things."""

import sqlite3

import discord
from discord.ext import commands

from commands.jobs import DB_PATH
from commands.item_effects import ITEM_EFFECTS

SHOP_ITEMS = {
    # Common market — Livres
    "daggers": {
        "name": "Throwing Daggers",
        "emoji": "<:daggerss:1573792836506230874>",
        "price": 15,
        "currency": "livres",
        "description": "A set of lightweight throwing daggers.",
        "giftable": True,
    },
    "holy_water": {
        "name": "Holy Water",
        "emoji": "<:holy_wata:1573792728951820308>",
        "price": 40,
        "currency": "livres",
        "description": "A sacred weapon against creatures of the night.",
        "giftable": True,
    },
    "wall_chicken": {
        "name": "Wall Chicken",
        "emoji": "<:pollito:1573791628433563818>",
        "price": 75,
        "currency": "livres",
        "description": "A surprisingly restorative meal.",
        "giftable": True,
    },
    "cockade": {
        "name": "Revolutionary Cockade",
        "emoji": "<:coca:1573791550138220604>",
        "price": 120,
        "currency": "livres",
        "description": "A symbol of revolutionary allegiance.",
        "giftable": True,
    },
    "leather_whip": {
        "name": "Leather Whip",
        "emoji": "<:whip:1573793453903716513>",
        "price": 250,
        "currency": "livres",
        "description": "A traditional hunter's weapon.",
        "giftable": True,
    },
    "blood_chalice": {
        "name": "Blood Chalice",
        "emoji": "🩸",
        "price": 300,
        "currency": "livres",
        "description": "A mysterious chalice favored by vampires.",
        "giftable": True,
    },
    "roses": {
        "name": "Red Roses",
        "emoji": "🌹",
        "price": 50,
        "currency": "livres",
        "description": "A romantic gift for someone special.",
        "giftable": True,
    },
    "love_letter": {
        "name": "Love Letter",
        "emoji": "💌",
        "price": 25,
        "currency": "livres",
        "description": "Words meant for a cherished soul.",
        "giftable": True,
    },
    "engagement_ring": {
        "name": "Engagement Ring",
        "emoji": "💍",
        "price": 1500,
        "currency": "livres",
        "description": "A promise that even death cannot break.",
        "giftable": True,
    },

    # Relic chamber — Louis d'or
    "pocket_watch": {
        "name": "Pocket Watch",
        "emoji": "⌚",
        "price": 2,
        "currency": "louis_dor",
        "description": "An antique watch with mysterious properties.",
        "giftable": True,
    },
    "grimoire": {
        "name": "Speaker's Grimoire",
        "emoji": "📖",
        "price": 5,
        "currency": "louis_dor",
        "description": "An ancient book of elemental knowledge.",
        "giftable": True,
    },
    "morning_star": {
        "name": "Morning Star",
        "emoji": "<:morning_star:1573795602268168274>",
        "price": 8,
        "currency": "louis_dor",
        "description": "A legendary chain whip.",
        "giftable": True,
    },
    "familiar": {
        "name": "Maria's Familiar",
        "emoji": "<:summoner:1573767607792701490>",
        "price": 12,
        "currency": "louis_dor",
        "description": "A magical companion inspired by Maria.",
        "giftable": True,
    },
    "alucard_sword": {
        "name": "Alucard's Sword",
        "emoji": "<:alucard_sword:1573795466485698770>",
        "price": 20,
        "currency": "louis_dor",
        "description": "A blade worthy of a legendary vampire.",
        "giftable": True,
    },
    "vampire_killer": {
        "name": "Vampire Killer",
        "emoji": "<:vampire_killer:1573795752310870149>",
        "price": 35,
        "currency": "louis_dor",
        "description": "The legendary weapon of the Belmont clan.",
        "giftable": True,
    },
    "crimson_stone": {
        "name": "Crimson Stone",
        "emoji": "<:crimsooom:1573796097426460713>",
        "price": 50,
        "currency": "louis_dor",
        "description": "A relic of extraordinary dark power.",
        "giftable": False,
    },
}


def create_inventory_database():
    """Create the inventory table if it does not exist."""
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS inventory (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                item_id TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0
                    CHECK (quantity >= 0),
                PRIMARY KEY (guild_id, user_id, item_id)
            )
            """
        )


def purchase_item(guild_id, user_id, item_id):
    """Purchase an item using SQL"""
    item = SHOP_ITEMS.get(item_id)

    if item is None:
        return "invalid_item", None

    currency = item["currency"]
    price = item["price"]

    currency_columns = {
        "livres": "balance",
        "louis_dor": "louis_dor",
    }

    if currency not in currency_columns:
        return "invalid_currency", None

    currency = currency_columns[currency]

    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute("BEGIN IMMEDIATE")

        balance = connection.execute(
            f"""
            SELECT {currency}
            FROM economy
            WHERE guild_id = ? AND user_id = ?
            """,
            (guild_id, user_id)
        ).fetchone()

        if balance is None or balance[0] < price:
            return "insufficient_funds", item

        connection.execute(
            f"""
            UPDATE economy
            SET {currency} = {currency} - ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (price, guild_id, user_id)
        )

        connection.execute(
            """
            INSERT INTO inventory (
                guild_id, user_id, item_id, quantity
            )
            VALUES (?, ?, ?, 1)
            ON CONFLICT(guild_id, user_id, item_id)
            DO UPDATE SET quantity = quantity + 1
            """,
            (guild_id, user_id, item_id)
        )

    return "success", item


def get_user_inventory(guild_id, user_id):
    """Retrieve a user's purchased items."""
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        rows = connection.execute(
            """
            SELECT item_id, quantity
            FROM inventory
            WHERE guild_id = ?
                AND user_id = ?
                AND quantity > 0
            ORDER BY item_id
            """,
            (guild_id, user_id)
        ).fetchall()

    return [
        (item_id, SHOP_ITEMS[item_id], quantity)
        for item_id, quantity in rows
        if item_id in SHOP_ITEMS
    ]


class ShopView(discord.ui.View):
    """Navigate through the Emporium catalog."""

    def __init__(self, author_id, pages):
        super().__init__(timeout=120)
        self.author_id = author_id
        self.pages = pages
        self.page = 0
        self.message = None
        self.update_buttons()

    def update_buttons(self):
        self.previous.disabled = self.page == 0
        self.next.disabled = self.page == len(self.pages) - 1

    async def interaction_check(self, interaction):
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "This catalog belongs to another customer.",
                ephemeral=True
            )
            return False

        return True

    @discord.ui.button(
        label="Previous",
        emoji="◀️",
        style=discord.ButtonStyle.secondary
    )
    async def previous(self, interaction, button):
        self.page -= 1
        self.update_buttons()

        await interaction.response.edit_message(
            embed=self.pages[self.page],
            view=self
        )

    @discord.ui.button(
        label="Next",
        emoji="▶️",
        style=discord.ButtonStyle.secondary
    )
    async def next(self, interaction, button):
        self.page += 1
        self.update_buttons()

        await interaction.response.edit_message(
            embed=self.pages[self.page],
            view=self
        )

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class Shop(commands.Cog):
    """Manage Olrox's Emporium."""

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="shop")
    @commands.guild_only()
    async def shop(self, ctx):
        """Display the Emporium catalog with animated embeds."""
        items = list(SHOP_ITEMS.items())
        pages = []

        for start in range(0, len(items), 3):
            item_list = []

            for item_id, item in items[start:start + 3]:
                effect = ITEM_EFFECTS.get(item_id, {})
                effect_text = effect.get("description", "")
                effect_line = f"{effect_text}\n" if effect_text else ""
                currency_emoji = (
                    "<:livre:1573206463147544586>"
                    if item["currency"] == "livres"
                    else "<:louis_dor:1573206641422377041>"
                )

                item_list.append(
                    f"{item.get('emoji', '✦')} **{item['name']}**\n"
                    f"{currency_emoji} "
                    f"{item['price']:,}\n"
                    f"*{item['description']}*\n"
                    f"{effect_line}`$buy {item_id}`"
                )

            page_number = len(pages) + 1
            total_pages = (len(items) + 2) // 3

            is_common = items[start][1]["currency"] == "livres"

            section = (
                "☾ **Common Market**"
                if is_common
                else "☾ **Relic Chamber**"
            )

            embed = discord.Embed(
                title="# ✦ ───── OLROX'S EMPORIUM ───── ✦",
                description=(
                    f"{section}\n\n"
                    + "\n\n".join(item_list)
                    + "\n\n"
                    "*Every treasure has its price.*"
                ),
                color=0x74459A
            )

            embed.set_thumbnail(
                url="attachment://richter2.gif"
            )

            embed.set_image(
                url="attachment://divider1.gif"
            )

            embed.set_footer(
                text=(
                    "THE REAL OLROX • "
                    "Richter's childhood nightmare. "
                    f"• Page {page_number}/{total_pages}"
                ),
                icon_url=self.bot.user.display_avatar.url
            )

            pages.append(embed)

        view = ShopView(ctx.author.id, pages)

        image = discord.File(
            "assets/gifs/richter2.gif",
            filename="richter2.gif"
        )

        divider = discord.File(
            "assets/gifs/divider1.gif",
            filename="divider1.gif"
        )

        message = await ctx.send(
            embed=pages[0],
            files=[image, divider],
            view=view
        )

        view.message = message

    @commands.command(name="buy")
    @commands.guild_only()
    async def buy(self, ctx, item_id: str = None):
        """Buy an item from Olrox's Emporium."""
        if item_id is None:
            await ctx.send(
                "Specify an item.\n"
                "Example: `$buy holy_water`."
            )
            return

        item_id = item_id.lower().strip()

        status, item = purchase_item(
            ctx.guild.id,
            ctx.author.id,
            item_id
        )

        if status == "invalid_item":
            await ctx.send(
                "That item doesn't exist.\n"
                "Consult `$shop`."
            )
            return

        if status == "insufficient_funds":
            await ctx.send(
                "Your purse seems rather light.\n"
                f"You cannot afford **{item['name']}**."
            )
            return

        if status != "success":
            await ctx.send(
                "This purchase couldn't be completed."
            )
            return

        currency_emoji = (
            "<:livre:1573206463147544586>"
            if item["currency"] == "livres"
            else "<:louis_dor:1573206641422377041>"
        )

        embed = discord.Embed(
            title="✦ ───── PURCHASE COMPLETE ───── ✦",
            description=(
                f"{item.get('emoji', '✦')} **{item['name']}**\n\n"
                f"{item['description']}\n\n"
                f"**Price:** {item['price']:,} "
                f"{currency_emoji}\n\n"
                "*A fine acquisition.*"
            ),
            color=0x74459A
        )

        embed.set_thumbnail(
            url="attachment://nice.gif"
        )

        embed.set_image(
            url="attachment://divider1.gif"
        )

        embed.set_footer(
            text=(
                "THE REAL OLROX • "
                "Richter's childhood nightmare."
            ),
            icon_url=self.bot.user.display_avatar.url
        )

        image = discord.File(
            "assets/gifs/nice.gif",
            filename="nice.gif"
        )

        divider = discord.File(
            "assets/gifs/divider1.gif",
            filename="divider1.gif"
        )

        await ctx.send(
            embed=embed,
            files=[image, divider]
        )

    @commands.command(name="inventory")
    @commands.guild_only()
    async def inventory(self, ctx):
        """Display the user's personal collection."""
        items = get_user_inventory(
            ctx.guild.id,
            ctx.author.id
        )

        pages = []

        if not items:
            embed = discord.Embed(
                title="✦ ───── YOUR COLLECTION ───── ✦",
                description=(
                    "Your collection is rather empty, dear.\n\n"
                    "Perhaps a visit to `$shop` is in order.\n\n"
                    "*Try not to gatekeep*"
                ),
                color=0x74459A
            )
            pages.append(embed)

        else:
            for start in range(0, len(items), 3):
                item_list = []

                for item_id, item, quantity in items[start:start + 3]:
                    item_list.append(
                        f"{item.get('emoji', '✦')} **{item['name']}** ×{quantity}\n"
                        f"*{item['description']}*\n"
                        f"`{item_id}`"
                    )

                page_number = len(pages) + 1
                total_pages = (len(items) + 2) // 3

                embed = discord.Embed(
                    title="✦ ───── YOUR COLLECTION ───── ✦",
                    description=(
                        f"**{ctx.author.display_name}'s Treasures**\n\n"
                        + "\n\n".join(item_list)
                        + "\n\n"
                        "*Every treasure tells a story, dear.*"
                    ),
                    color=0x74459A
                )

                embed.set_footer(
                    text=(
                        "THE REAL OLROX • "
                        "Now selling things to pay my wedding with Mizrak. "
                        f"• Page {page_number}/{total_pages}"
                    ),
                    icon_url=self.bot.user.display_avatar.url
                )

                pages.append(embed)

        for embed in pages:
            embed.set_thumbnail(
                url="attachment://snake.gif"
            )
            embed.set_image(
                url="attachment://divider1.gif"
            )

        if not items:
            pages[0].set_footer(
                text=(
                    "THE REAL OLROX • "
                    "Now selling things to pay my wedding with Mizrak. • Page 1/1"
                ),
                icon_url=self.bot.user.display_avatar.url
            )

        view = ShopView(ctx.author.id, pages)

        image = discord.File(
            "assets/gifs/snake.gif",
            filename="snake.gif"
        )

        divider = discord.File(
            "assets/gifs/divider1.gif",
            filename="divider1.gif"
        )

        message = await ctx.send(
            embed=pages[0],
            files=[image, divider],
            view=view
        )

        view.message = message


async def setup(bot):
    create_inventory_database()
    await bot.add_cog(Shop(bot))
