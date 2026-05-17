import os
import discord
from discord import app_commands
from discord.ext import commands
import asyncio
import yt_dlp
import random

# Şifreyi bilgisayardan değil, Railway'den okuyacak
TOKEN = os.getenv("DISCORD_TOKEN")

class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.all())

    async def setup_hook(self):
        await self.tree.sync()
        print("Bot komutları yüklendi!")

bot = MyBot()

YTDL_OPTIONS = {'format': 'bestaudio/best', 'noplaylist': True, 'quiet': True}
FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}
ytdl = yt_dlp.YoutubeDL(YTDL_OPTIONS)

@bot.event
async def on_ready():
    print(f"🎉 {bot.user.name} aktif!")
    await bot.change_presence(activity=discord.Game(name="/yardım"))

@bot.tree.command(name="yardım", description="Komutları listeler.")
async def yardim(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Komutlar", color=discord.Color.fuchsia())
    embed.add_field(name="🛠️ Yönetim", value="`/sil [sayı]`", inline=False)
    embed.add_field(name="🎵 Müzik", value="`/oynat [şarkı]`\n`/kapat`", inline=False)
    embed.add_field(name="🎮 Eğlence", value="`/yazıtura`\n`/sayıtahmin`", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="sil", description="Mesajları siler.")
@app_commands.checks.has_permissions(manage_messages=True)
async def sil(interaction: discord.Interaction, miktar: int):
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=miktar)
    await interaction.followup.send(f"✅ **{len(deleted)}** mesaj silindi.", ephemeral=True)

@bot.tree.command(name="oynat", description="Müzik çalar.")
async def oynat(interaction: discord.Interaction, şarkı: str):
    if not interaction.user.voice:
        return await interaction.response.send_message("❌ Önce ses kanalına gir!", ephemeral=True)
    await interaction.response.defer()
    channel = interaction.user.voice.channel
    voice_client = interaction.guild.voice_client
    if not voice_client: voice_client = await channel.connect()
    loop = asyncio.get_event_loop()
    data = await loop.run_in_executor(None, lambda: ytdl.extract_info(f"ytsearch:{şarkı}", download=False))
    if 'entries' not in data or not data['entries']: return await interaction.followup.send("❌ Şarkı bulunamadı.")
    song_info = data['entries'][0]
    if voice_client.is_playing(): voice_client.stop()
    voice_client.play(discord.FFmpegPCMAudio(song_info['url'], **FFMPEG_OPTIONS))
    await interaction.followup.send(f"🎵 Oynatılıyor: **{song_info['title']}**")

@bot.tree.command(name="kapat", description="Kanaldan çıkar.")
async def kapat(interaction: discord.Interaction):
    voice_client = interaction.guild.voice_client
    if voice_client and voice_client.is_connected():
        await voice_client.disconnect()
        await interaction.response.send_message("👋 Görüşürüz!")
    else:
        await interaction.response.send_message("❌ Ses kanalında değilim.", ephemeral=True)

@bot.tree.command(name="yazıtura", description="Yazı tura.")
async def yazitura(interaction: discord.Interaction):
    await interaction.response.send_message(f"🪙 **{random.choice(['Yazı', 'Tura'])}** geldi!")

@bot.tree.command(name="sayıtahmin", description="Sayı tahmin oyunu.")
async def sayitahmin(interaction: discord.Interaction, tahmin: int):
    dogru = random.randint(1, 20)
    if tahmin == dogru: await interaction.response.send_message(f"🎉 Doğru! Sayı **{dogru}** idi!")
    else: await interaction.response.send_message(f"😢 Bilemedin, sayı **{dogru}** idi.")

bot.run(TOKEN)