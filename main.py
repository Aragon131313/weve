import discord
from discord.ext import commands
from discord.ui import Button, View
import os  # ← Добавь эту строку

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# ================= НАСТРОЙКИ =================
CATEGORY_ID = 1505184716016586973
SUPPORT_ROLE_ID = 1505184924049604728
PANEL_CHANNEL_ID = 1505867163691384873
WALLET_ADDRESS = "123456789"
CRYPTO_TYPE = "USDT"
# ============================================

TOKEN = os.getenv("TOKEN")  # ← Берём токен из переменных окружения

if not TOKEN:
    print("❌ Ошибка: TOKEN не найден в переменных окружения!")
    exit()
# ============================================

@bot.event
async def on_ready():
    print(f'✅ Bot successfully launched as {bot.user}')
    bot.add_view(PayView())      # Нужно для работы персистентных кнопок


# ======================= КЛАССЫ КНОПОК =======================
class PayView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🎟️ Create Ticket", style=discord.ButtonStyle.green, custom_id="create_ticket")
    async def create_ticket(self, interaction: discord.Interaction, button: Button):
        guild = interaction.guild
        member = interaction.user

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            member: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True),
        }

        support_role = guild.get_role(SUPPORT_ROLE_ID)
        if support_role:
            overwrites[support_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

        category = guild.get_channel(CATEGORY_ID)

        ticket_channel = await guild.create_text_channel(
            name=f"ticket-{member.name}",
            category=category,
            overwrites=overwrites
        )

        await interaction.response.send_message(f"✅ Your ticket has been created: {ticket_channel.mention}", ephemeral=True)

        # Приветственное сообщение внутри тикета
        embed = discord.Embed(
            title="🎟️ Personal Ticket",
            description="Click the button below when you are ready to pay.",
            color=0x00ff00
        )
        await ticket_channel.send(f"{member.mention}", embed=embed, view=PayViewInside())


class PayViewInside(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="💰 Pay Now", style=discord.ButtonStyle.green, custom_id="pay")
    async def pay_button(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(
            title="💰 Payment Details",
            description=f"**{CRYPTO_TYPE}**\n\n"
                        f"`{WALLET_ADDRESS}`\n\n"
                        f"After payment, click the button below.",
            color=0xffaa00
        )
        await interaction.response.send_message(embed=embed, view=PaidView())


class PaidView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅ I Have Paid", style=discord.ButtonStyle.blurple)
    async def paid_button(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(
            title="✅ Payment Under Review",
            description="Please send the txid (transaction hash) in this chat.\nThe administrator will check it soon.",
            color=0x00ff00
        )
        await interaction.response.send_message(embed=embed, view=CloseTicketView())


class CloseTicketView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🔒 Close Ticket", style=discord.ButtonStyle.red)
    async def close_button(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message("🔒 Closing the ticket...", ephemeral=False)
        await interaction.channel.delete(reason=f"Ticket closed by {interaction.user}")


# ======================= СОЗДАНИЕ ПАНЕЛИ =======================
@bot.command()
async def panel(ctx):
    """Создать постоянную панель с кнопкой"""
    if ctx.channel.id != PANEL_CHANNEL_ID:
        await ctx.send("This command can only be used in the designated panel channel!")
        return

    embed = discord.Embed(
        title="🛒 Create a Ticket",
        description="Click the button below to open a personal ticket for purchase.",
        color=0x00ff00
    )

    view = PayView()
    await ctx.send(embed=embed, view=view)
    await ctx.message.delete()  # Удаляем сообщение с командой


bot.run(TOKEN)
