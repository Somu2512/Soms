#!/usr/bin/env python3
# Multi-bot GC / Slide / Swipe tool (updated TOKENS & OWNER)
# - Spawns one Application per token and registers command handlers on each.
# - Commands available (same as original): /gcnc, /ncemo, /stopgcnc, /stopall, /delay, /status,
#   /targetslide, /stopslide, /slidespam, /stopslidespam, /swipe, /stopswipe,
#   /addsudo, /delsudo, /listsudo, /myid, /ping, /help
#
# NOTE: These tokens are sensitive. If they are real, revoke/rotate them after testing.

import asyncio
import json
import os
import random
import time
import logging
from typing import Dict
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

# ---------------------------
# CONFIG (UPDATED)
# ---------------------------
TOKENS = [ "8653794652:AAE_tSzW-sHPqjyYK0TAWVN-xsc5WzO0ONk",
"8514286935:AAG1bARofbEK42faaBBxeh1w53OB1MAZ16c",
"8788641644:AAGU7kFHXwLmEprhsEFzFTXGsQq9XTSxOZY",
"8476086056:AAGQfyjIfWXfqVRmedw4G7wM6ORDo_8tUcc",  
]

# Load 17 bot tokens from environment variables
for i in range(1, 18):
    env_token = os.getenv(f"BOT_TOKEN_{i}")
    if env_token:
        TOKENS.append(env_token)

# Owner / initial sudo
OWNER_ID = 8735997519
SUDO_FILE = "sudo.json"

# Load additional owner from environment variables
env_owner_2 = os.getenv("OWNER_ID_2_NEW")
if env_owner_2:
    try:
        OWNER_ID_2 = int(env_owner_2)
    except ValueError:
        OWNER_ID_2 = None
else:
    OWNER_ID_2 = None

# ---------------------------
# RAID TEXTS & EMOJIS
# ---------------------------
RAID_TEXTS = [
    "~×🌑teri ma ka balatkaar🌑×~",
    "~×🌒𝐁ʜɪ𝐊ᴀʀ𝐈 bhikh maang🌒×~",
    "~×🌓2019 ke 𝐂ʜᴀ𝐏ʀɪ🌓×~",
    "~×🌔𝐓ᴍ𝐊ᴄ mai chppal maru🌔×~",
    "~×🌕𝐇ᴀ𝐊ʟᴇ🌕×~",
    "~×🌝𝐓ᴍ𝐊ʙ mai chappal maru🌝×~",
    "~×🌖𝐆ᴀ𝐖ᴀʀ🌖×~",
    "~×🌗𝐂ʜᴜ𝐃ᴅᴋ𝐀ʀ🌗×~",
    "~×🌘𝐑ᴀɴ𝐃ɪ🌘×~",
    "~×🌘𝐂ʜᴀ𝐌ᴀʀ🌘×~",
    "~×🌚𝐆ᴀ𝐍ᴅᴜ🌚×~",
    "~×🌑𝐁ɪ𝐓ᴄʜ🌑×~",
    "~×🌒𝐓ᴍ𝐑🌒×~",
    "~×🌓𝐏ᴏᴏ𝐑🌓×~",
    "~×🌔𝐋ᴀ𝐌ᴏ🌔×~",
    "~×🌕𝐌ᴏ𝐓ᴇ🌕×~",
    "~×🌝𝐍ɪɢ𝐆ꫝ🌕×~",
    "~×🌖𝐒ᴘᴀ𝐌ᴍᴇ𝐑🌖×~",
    "~×🌗𝐋ᴀɴᴅ 𝐋ᴇ🌗×~",
    "~×🌘𝐊ᴀ𝐋ᴡe Muh mai le🌘×~",
    "~×🌑𝐆ᴀɴᴅ 𝐌ᴀʀᴀ baune🌑×~",
    "~×🌚𝐂ʜᴜ𝐃 rndi🌚×~",
    "~×🌒𝐂ᴠʀ 𝐊ʀ chote tatte🌒×~",
    "~×🌓𝐒ᴘᴇʀᴍ 𝐂ʜᴀᴛ🌓×~",
    "~×🌔𝐂ʜɪ𝐍ɴaʀ chote tatte🌔×~",
    "~×🌕bhag 𝐊ɪ𝐃🌕×~",
    "~×🌖𝐁ʜ𝐀Gᴀ kyu🌖×~",
    "~×🌗𝐁ᴀ𝐔ɴᴇ hkle🌗×~",
    "~×🌘𝐌ᴏᴄ𝐇ɪ 𝐊ᴇ 𝐋ᴀ𝐃ᴋᴇ🌘×~",
     "𝑲𝒚𝒂 𝒓𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒇𝒚𝒕𝒆𝒓 𝒃𝒂𝒏𝒆𝒈𝒂😝😝",
"𝐇𝐞𝐥𝐥𝐨 𝐡𝐞𝐥𝐥𝐨 𝐭𝐠 𝐧𝐜 𝐝𝐮 𝐤𝐲𝐚?🤮",
"𝑨𝒂 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒕𝒆𝒓𝒆𝒌𝒐 𝒕𝒈 𝒇𝒚𝒕𝒊𝒏𝒈 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🦧",
"𝑲𝒚𝒂 𝒉𝒖𝒂 𝒄𝒐𝒗𝒆𝒓 𝒏𝒉𝒊 𝒉𝒐𝒓𝒂 𝒌𝒚𝒂🥴",
"𝑩𝒂𝒂𝒑 𝒔𝒆 𝒃𝒉𝒊𝒅𝒆𝒈𝒂 𝒕𝒐 𝒄𝒉𝒖𝒅𝒆𝒈𝒂 𝒉𝒊 𝒏𝒂 𝒓𝒏𝒅𝒊𝒌𝒆🤒",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒊 𝒎𝒂𝒙𝒊 𝒎𝒆 15 𝒓𝒐𝒄𝒌𝒆𝒕 𝒍𝒂𝒖𝒏𝒄𝒉𝒆𝒓 𝒍𝒂𝒖𝒏𝒄𝒉🧨",
"𝑷𝒚 𝒄𝒉𝒂𝒍𝒂𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖 𝒌𝒚𝒂 𝒃𝒆𝒕𝒂🥱🥱",
"𝑻𝒆𝒓𝒊 𝒎𝒎𝒚 𝒎𝒂𝒏𝒈𝒂𝒍 𝒃𝒂𝒛𝒂𝒓 𝒎𝒆 𝒏𝒂𝒏𝒈𝒊 𝒉𝒐𝒕𝒊 𝒉🤣",
"𝑱𝒂𝒃 𝒈𝒂𝒂𝒏𝒅 𝒎𝒆 𝒏𝒉𝒊 𝒕𝒉𝒂 𝒈𝒖𝒅𝒂 𝒇𝒊𝒓 𝒌𝒚𝒖 𝒃𝒊𝒄𝒉 𝒎𝒆 𝒌𝒖𝒅𝒂🤔",
"𝑻𝒆𝒓𝒊 𝒏𝒂𝒏𝒊 𝒄𝒉𝒖𝒅 𝒈𝒚𝒊 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎🕷️",
"𝑻𝒆𝒓𝒊 𝒄𝒉𝒖𝒅𝒂𝒊 𝒂𝒃 𝒏𝒉𝒊 𝒓𝒖𝒌𝒆𝒈𝒊 𝒃𝒆𝒕𝒂🛑",
"𝑰𝒕𝒏𝒆 𝒎𝒆 𝒉𝒊 𝒈𝒂𝒂𝒏𝒅 𝒇𝒂𝒕 𝒈𝒚𝒊🤣",
"𝑮𝒄 𝒔𝒆𝒆𝒏 𝒍𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒃𝒂𝒈𝒉 𝒎𝒂𝒕🤢",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝑨𝒏𝒂𝒓𝒌𝒂𝒍𝒊👙",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒕𝒂𝒌𝒍𝒊🕶️",
"𝑻𝒎𝒌𝒄",
"𝑻𝒃𝒌𝒄",
"𝑲𝒂𝒓 𝒏𝒂 𝒇𝒚𝒕🎮",
"𝑲𝒚𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒃𝒐𝒕?🍑",
"𝑻𝒆𝒍𝒆 𝒑𝒓 𝒏𝒄 𝒌𝒂𝒓𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖?🗣️",
"𝑩𝒂𝒈𝒉 𝒌𝒚𝒖 𝒓𝒂𝒉𝒂 𝒉𝒂𝒊🤑",
"𝑨𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒑𝒚 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🙇‍♂️",
"𝑲𝒉𝒂𝒚𝒆 𝒃𝒖𝒓𝒈𝒆𝒓 𝒖𝒔𝒌𝒊 𝒃𝒉𝒆𝒏 𝒄𝒉𝒖𝒅𝒆 𝒈𝒉𝒓 𝒈𝒉𝒓🏃‍♀️",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒃𝒂𝒅 𝒕𝒐𝒖𝒄𝒉 𝒌𝒓𝒖?", "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💜) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🤍) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🖤) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩷) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️‍🔥) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩵) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💛) ༂","𝑇𝑀𝐾𝐵",
    "𝑇𝑀𝐾𝐶",
    "𝑇𝑀𝐾𝐿",
    "𝑇𝐵𝐾𝐶",
    "𝑇𝐵𝐾𝐵",
    "𝑇𝐵𝐾𝐿",
    "𝑇𝑁𝐾𝐶",
    "𝑇𝑁𝐾𝐵",
    "𝑇𝑁𝐾𝐿",
    "𝑇𝑀𝑅",
    "𝑇𝐵𝑅",
    "𝑇𝑁𝑅", "×🌹TMR🌹×",
    "×🌺TMKC🌺×",
    "×🌷GAREEB🌷×",
    "×🪷HAKLE🪷×",
    "×🌸BAUNE🌸×",
    "×💮CHAPRI💮×",
    "×🏵️TMKB🏵️×",
    "×🪻SUAR🪻×",
    "×🌻CHOTE TATTE🌻×",
    "×🌼KALWA🌼×", "×🌹माधरचोद🌹×",
    "×🌺गुलाम 🌺×",
    "×🌷गरीब🌷×",
    "×🪷 कामजोर🪷×",
    "×🌸चूतिया 🌸×",
    "×💮 लुंडचूस 💮×",
    "×🏵️ चुडक्कड़ 🏵️×",
    "×🪻सुआर🪻×",
    "×🌻रण्डी🌻×",
    "×🌼चक्का🌼×","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫 𝐤𝐫𝐮","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐫","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐚 𝐛𝐚𝐥𝐭𝐤𝐚𝐚𝐫","𝐛𝐡𝐠 𝐦𝐭 𝐜𝐯𝐫 𝐥𝐞","𝐭𝐞𝐫𝐢 𝐦𝐚𝐚 𝐦𝐫 𝐣𝐚𝐲𝐞𝐠𝐢","𝐜𝐡𝐮𝐭𝐦𝐚𝐫𝐢𝐤𝐞","𝐩𝐚𝐩𝐚 𝐤𝐨 𝐡𝐚𝐭𝐞 𝐝𝐞𝐠𝐚?","𝐭𝐞𝐫𝐚 𝐩𝐚𝐩𝐚 𝐤𝐢𝐰𝐢 𝐡𝐞𝐫𝐞", "~×🌑teri ma ka balatkaar🌑×~",
    "~×🌒𝐁ʜɪ𝐊ᴀʀ𝐈 bhikh maang🌒×~",
    "~×🌓2019 ke 𝐂ʜᴀ𝐏ʀɪ🌓×~",
    "~×🌔𝐓ᴍ𝐊ᴄ mai chppal maru🌔×~",
    "~×🌕𝐇ᴀ𝐊ʟᴇ🌕×~",
    "~×🌝𝐓ᴍ𝐊ʙ mai chappal maru🌝×~",
    "~×🌖𝐆ᴀ𝐖ᴀʀ🌖×~",
    "~×🌗𝐂ʜᴜ𝐃ᴅᴋ𝐀ʀ🌗×~",
    "~×🌘𝐑ᴀɴ𝐃ɪ🌘×~",
    "~×🌘𝐂ʜᴀ𝐌ᴀʀ🌘×~",
    "~×🌚𝐆ᴀ𝐍ᴅᴜ🌚×~",
    "~×🌑𝐁ɪ𝐓ᴄʜ🌑×~",
    "~×🌒𝐓ᴍ𝐑🌒×~",
    "~×🌓𝐏ᴏᴏ𝐑🌓×~",
    "~×🌔𝐋ᴀ𝐌ᴏ🌔×~",
    "~×🌕𝐌ᴏ𝐓ᴇ🌕×~",
    "~×🌝𝐍ɪɢ𝐆ꫝ🌕×~",
    "~×🌖𝐒ᴘᴀ𝐌ᴍᴇ𝐑🌖×~",
    "~×🌗𝐋ᴀɴᴅ 𝐋ᴇ🌗×~",
    "~×🌘𝐊ᴀ𝐋ᴡe Muh mai le🌘×~",
    "~×🌑𝐆ᴀɴᴅ 𝐌ᴀʀᴀ baune🌑×~",
    "~×🌚𝐂ʜᴜ𝐃 rndi🌚×~",
    "~×🌒𝐂ᴠʀ 𝐊ʀ chote tatte🌒×~",
    "~×🌓𝐒ᴘᴇʀᴍ 𝐂ʜᴀᴛ🌓×~",
    "~×🌔𝐂ʜɪ𝐍ɴaʀ chote tatte🌔×~",
    "~×🌕bhag 𝐊ɪ𝐃🌕×~",
    "~×🌖𝐁ʜ𝐀Gᴀ kyu🌖×~",
    "~×🌗𝐁ᴀ𝐔ɴᴇ hkle🌗×~",
    "~×🌘𝐌ᴏᴄ𝐇ɪ 𝐊ᴇ 𝐋ᴀ𝐃ᴋᴇ🌘×~",
     "𝑲𝒚𝒂 𝒓𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒇𝒚𝒕𝒆𝒓 𝒃𝒂𝒏𝒆𝒈𝒂😝😝",
"𝐇𝐞𝐥𝐥𝐨 𝐡𝐞𝐥𝐥𝐨 𝐭𝐠 𝐧𝐜 𝐝𝐮 𝐤𝐲𝐚?🤮",
"𝑨𝒂 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒕𝒆𝒓𝒆𝒌𝒐 𝒕𝒈 𝒇𝒚𝒕𝒊𝒏𝒈 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🦧",
"𝑲𝒚𝒂 𝒉𝒖𝒂 𝒄𝒐𝒗𝒆𝒓 𝒏𝒉𝒊 𝒉𝒐𝒓𝒂 𝒌𝒚𝒂🥴",
"𝑩𝒂𝒂𝒑 𝒔𝒆 𝒃𝒉𝒊𝒅𝒆𝒈𝒂 𝒕𝒐 𝒄𝒉𝒖𝒅𝒆𝒈𝒂 𝒉𝒊 𝒏𝒂 𝒓𝒏𝒅𝒊𝒌𝒆🤒",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒊 𝒎𝒂𝒙𝒊 𝒎𝒆 15 𝒓𝒐𝒄𝒌𝒆𝒕 𝒍𝒂𝒖𝒏𝒄𝒉𝒆𝒓 𝒍𝒂𝒖𝒏𝒄𝒉🧨",
"𝑷𝒚 𝒄𝒉𝒂𝒍𝒂𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖 𝒌𝒚𝒂 𝒃𝒆𝒕𝒂🥱🥱",
"𝑻𝒆𝒓𝒊 𝒎𝒎𝒚 𝒎𝒂𝒏𝒈𝒂𝒍 𝒃𝒂𝒛𝒂𝒓 𝒎𝒆 𝒏𝒂𝒏𝒈𝒊 𝒉𝒐𝒕𝒊 𝒉🤣",
"𝑱𝒂𝒃 𝒈𝒂𝒂𝒏𝒅 𝒎𝒆 𝒏𝒉𝒊 𝒕𝒉𝒂 𝒈𝒖𝒅𝒂 𝒇𝒊𝒓 𝒌𝒚𝒖 𝒃𝒊𝒄𝒉 𝒎𝒆 𝒌𝒖𝒅𝒂🤔",
"𝑻𝒆𝒓𝒊 𝒏𝒂𝒏𝒊 𝒄𝒉𝒖𝒅 𝒈𝒚𝒊 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎🕷️",
"𝑻𝒆𝒓𝒊 𝒄𝒉𝒖𝒅𝒂𝒊 𝒂𝒃 𝒏𝒉𝒊 𝒓𝒖𝒌𝒆𝒈𝒊 𝒃𝒆𝒕𝒂🛑",
"𝑰𝒕𝒏𝒆 𝒎𝒆 𝒉𝒊 𝒈𝒂𝒂𝒏𝒅 𝒇𝒂𝒕 𝒈𝒚𝒊🤣",
"𝑮𝒄 𝒔𝒆𝒆𝒏 𝒍𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒃𝒂𝒈𝒉 𝒎𝒂𝒕🤢",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝑨𝒏𝒂𝒓𝒌𝒂𝒍𝒊👙",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒕𝒂𝒌𝒍𝒊🕶️",
"𝑻𝒎𝒌𝒄",
"𝑻𝒃𝒌𝒄",
"𝑲𝒂𝒓 𝒏𝒂 𝒇𝒚𝒕🎮",
"𝑲𝒚𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒃𝒐𝒕?🍑",
"𝑻𝒆𝒍𝒆 𝒑𝒓 𝒏𝒄 𝒌𝒂𝒓𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖?🗣️",
"𝑩𝒂𝒈𝒉 𝒌𝒚𝒖 𝒓𝒂𝒉𝒂 𝒉𝒂𝒊🤑",
"𝑨𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒑𝒚 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🙇‍♂️",
"𝑲𝒉𝒂𝒚𝒆 𝒃𝒖𝒓𝒈𝒆𝒓 𝒖𝒔𝒌𝒊 𝒃𝒉𝒆𝒏 𝒄𝒉𝒖𝒅𝒆 𝒈𝒉𝒓 𝒈𝒉𝒓🏃‍♀️",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒃𝒂𝒅 𝒕𝒐𝒖𝒄𝒉 𝒌𝒓𝒖?", "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💜) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🤍) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🖤) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩷) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️‍🔥) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩵) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💛) ༂","𝑇𝑀𝐾𝐵",
    "𝑇𝑀𝐾𝐶",
    "𝑇𝑀𝐾𝐿",
    "𝑇𝐵𝐾𝐶",
    "𝑇𝐵𝐾𝐵",
    "𝑇𝐵𝐾𝐿",
    "𝑇𝑁𝐾𝐶",
    "𝑇𝑁𝐾𝐵",
    "𝑇𝑁𝐾𝐿",
    "𝑇𝑀𝑅",
    "𝑇𝐵𝑅",
    "𝑇𝑁𝑅", "×🌹TMR🌹×",
    "×🌺TMKC🌺×",
    "×🌷GAREEB🌷×",
    "×🪷HAKLE🪷×",
    "×🌸BAUNE🌸×",
    "×💮CHAPRI💮×",
    "×🏵️TMKB🏵️×",
    "×🪻SUAR🪻×",
    "×🌻CHOTE TATTE🌻×",
    "×🌼KALWA🌼×", "×🌹माधरचोद🌹×",
    "×🌺गुलाम 🌺×",
    "×🌷गरीब🌷×",
    "×🪷 कामजोर🪷×",
    "×🌸चूतिया 🌸×",
    "×💮 लुंडचूस 💮×",
    "×🏵️ चुडक्कड़ 🏵️×",
    "×🪻सुआर🪻×",
    "×🌻रण्डी🌻×",
    "×🌼चक्का🌼×","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫 𝐤𝐫𝐮","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐫","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐚 𝐛𝐚𝐥𝐭𝐤𝐚𝐚𝐫","𝐛𝐡𝐠 𝐦𝐭 𝐜𝐯𝐫 𝐥𝐞","𝐭𝐞𝐫𝐢 𝐦𝐚𝐚 𝐦𝐫 𝐣𝐚𝐲𝐞𝐠𝐢","𝐜𝐡𝐮𝐭𝐦𝐚𝐫𝐢𝐤𝐞","𝐩𝐚𝐩𝐚 𝐤𝐨 𝐡𝐚𝐭𝐞 𝐝𝐞𝐠𝐚?","𝐭𝐞𝐫𝐚 𝐩𝐚𝐩𝐚 𝐤𝐢𝐰𝐢 𝐡𝐞𝐫𝐞", "~×🌑teri ma ka balatkaar🌑×~",
    "~×🌒𝐁ʜɪ𝐊ᴀʀ𝐈 bhikh maang🌒×~",
    "~×🌓2019 ke 𝐂ʜᴀ𝐏ʀɪ🌓×~",
    "~×🌔𝐓ᴍ𝐊ᴄ mai chppal maru🌔×~",
    "~×🌕𝐇ᴀ𝐊ʟᴇ🌕×~",
    "~×🌝𝐓ᴍ𝐊ʙ mai chappal maru🌝×~",
    "~×🌖𝐆ᴀ𝐖ᴀʀ🌖×~",
    "~×🌗𝐂ʜᴜ𝐃ᴅᴋ𝐀ʀ🌗×~",
    "~×🌘𝐑ᴀɴ𝐃ɪ🌘×~",
    "~×🌘𝐂ʜᴀ𝐌ᴀʀ🌘×~",
    "~×🌚𝐆ᴀ𝐍ᴅᴜ🌚×~",
    "~×🌑𝐁ɪ𝐓ᴄʜ🌑×~",
    "~×🌒𝐓ᴍ𝐑🌒×~",
    "~×🌓𝐏ᴏᴏ𝐑🌓×~",
    "~×🌔𝐋ᴀ𝐌ᴏ🌔×~",
    "~×🌕𝐌ᴏ𝐓ᴇ🌕×~",
    "~×🌝𝐍ɪɢ𝐆ꫝ🌕×~",
    "~×🌖𝐒ᴘᴀ𝐌ᴍᴇ𝐑🌖×~",
    "~×🌗𝐋ᴀɴᴅ 𝐋ᴇ🌗×~",
    "~×🌘𝐊ᴀ𝐋ᴡe Muh mai le🌘×~",
    "~×🌑𝐆ᴀɴᴅ 𝐌ᴀʀᴀ baune🌑×~",
    "~×🌚𝐂ʜᴜ𝐃 rndi🌚×~",
    "~×🌒𝐂ᴠʀ 𝐊ʀ chote tatte🌒×~",
    "~×🌓𝐒ᴘᴇʀᴍ 𝐂ʜᴀᴛ🌓×~",
    "~×🌔𝐂ʜɪ𝐍ɴaʀ chote tatte🌔×~",
    "~×🌕bhag 𝐊ɪ𝐃🌕×~",
    "~×🌖𝐁ʜ𝐀Gᴀ kyu🌖×~",
    "~×🌗𝐁ᴀ𝐔ɴᴇ hkle🌗×~",
    "~×🌘𝐌ᴏᴄ𝐇ɪ 𝐊ᴇ 𝐋ᴀ𝐃ᴋᴇ🌘×~",
     "𝑲𝒚𝒂 𝒓𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒇𝒚𝒕𝒆𝒓 𝒃𝒂𝒏𝒆𝒈𝒂😝😝",
"𝐇𝐞𝐥𝐥𝐨 𝐡𝐞𝐥𝐥𝐨 𝐭𝐠 𝐧𝐜 𝐝𝐮 𝐤𝐲𝐚?🤮",
"𝑨𝒂 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒕𝒆𝒓𝒆𝒌𝒐 𝒕𝒈 𝒇𝒚𝒕𝒊𝒏𝒈 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🦧",
"𝑲𝒚𝒂 𝒉𝒖𝒂 𝒄𝒐𝒗𝒆𝒓 𝒏𝒉𝒊 𝒉𝒐𝒓𝒂 𝒌𝒚𝒂🥴",
"𝑩𝒂𝒂𝒑 𝒔𝒆 𝒃𝒉𝒊𝒅𝒆𝒈𝒂 𝒕𝒐 𝒄𝒉𝒖𝒅𝒆𝒈𝒂 𝒉𝒊 𝒏𝒂 𝒓𝒏𝒅𝒊𝒌𝒆🤒",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒊 𝒎𝒂𝒙𝒊 𝒎𝒆 15 𝒓𝒐𝒄𝒌𝒆𝒕 𝒍𝒂𝒖𝒏𝒄𝒉𝒆𝒓 𝒍𝒂𝒖𝒏𝒄𝒉🧨",
"𝑷𝒚 𝒄𝒉𝒂𝒍𝒂𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖 𝒌𝒚𝒂 𝒃𝒆𝒕𝒂🥱🥱",
"𝑻𝒆𝒓𝒊 𝒎𝒎𝒚 𝒎𝒂𝒏𝒈𝒂𝒍 𝒃𝒂𝒛𝒂𝒓 𝒎𝒆 𝒏𝒂𝒏𝒈𝒊 𝒉𝒐𝒕𝒊 𝒉🤣",
"𝑱𝒂𝒃 𝒈𝒂𝒂𝒏𝒅 𝒎𝒆 𝒏𝒉𝒊 𝒕𝒉𝒂 𝒈𝒖𝒅𝒂 𝒇𝒊𝒓 𝒌𝒚𝒖 𝒃𝒊𝒄𝒉 𝒎𝒆 𝒌𝒖𝒅𝒂🤔",
"𝑻𝒆𝒓𝒊 𝒏𝒂𝒏𝒊 𝒄𝒉𝒖𝒅 𝒈𝒚𝒊 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎🕷️",
"𝑻𝒆𝒓𝒊 𝒄𝒉𝒖𝒅𝒂𝒊 𝒂𝒃 𝒏𝒉𝒊 𝒓𝒖𝒌𝒆𝒈𝒊 𝒃𝒆𝒕𝒂🛑",
"𝑰𝒕𝒏𝒆 𝒎𝒆 𝒉𝒊 𝒈𝒂𝒂𝒏𝒅 𝒇𝒂𝒕 𝒈𝒚𝒊🤣",
"𝑮𝒄 𝒔𝒆𝒆𝒏 𝒍𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒃𝒂𝒈𝒉 𝒎𝒂𝒕🤢",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝑨𝒏𝒂𝒓𝒌𝒂𝒍𝒊👙",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒕𝒂𝒌𝒍𝒊🕶️",
"𝑻𝒎𝒌𝒄",
"𝑻𝒃𝒌𝒄",
"𝑲𝒂𝒓 𝒏𝒂 𝒇𝒚𝒕🎮",
"𝑲𝒚𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒃𝒐𝒕?🍑",
"𝑻𝒆𝒍𝒆 𝒑𝒓 𝒏𝒄 𝒌𝒂𝒓𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖?🗣️",
"𝑩𝒂𝒈𝒉 𝒌𝒚𝒖 𝒓𝒂𝒉𝒂 𝒉𝒂𝒊🤑",
"𝑨𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒑𝒚 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🙇‍♂️",
"𝑲𝒉𝒂𝒚𝒆 𝒃𝒖𝒓𝒈𝒆𝒓 𝒖𝒔𝒌𝒊 𝒃𝒉𝒆𝒏 𝒄𝒉𝒖𝒅𝒆 𝒈𝒉𝒓 𝒈𝒉𝒓🏃‍♀️",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒃𝒂𝒅 𝒕𝒐𝒖𝒄𝒉 𝒌𝒓𝒖?", "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💜) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🤍) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🖤) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩷) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️‍🔥) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩵) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💛) ༂","𝑇𝑀𝐾𝐵",
    "𝑇𝑀𝐾𝐶",
    "𝑇𝑀𝐾𝐿",
    "𝑇𝐵𝐾𝐶",
    "𝑇𝐵𝐾𝐵",
    "𝑇𝐵𝐾𝐿",
    "𝑇𝑁𝐾𝐶",
    "𝑇𝑁𝐾𝐵",
    "𝑇𝑁𝐾𝐿",
    "𝑇𝑀𝑅",
    "𝑇𝐵𝑅",
    "𝑇𝑁𝑅", "×🌹TMR🌹×",
    "×🌺TMKC🌺×",
    "×🌷GAREEB🌷×",
    "×🪷HAKLE🪷×",
    "×🌸BAUNE🌸×",
    "×💮CHAPRI💮×",
    "×🏵️TMKB🏵️×",
    "×🪻SUAR🪻×",
    "×🌻CHOTE TATTE🌻×",
    "×🌼KALWA🌼×", "×🌹माधरचोद🌹×",
    "×🌺गुलाम 🌺×",
    "×🌷गरीब🌷×",
    "×🪷 कामजोर🪷×",
    "×🌸चूतिया 🌸×",
    "×💮 लुंडचूस 💮×",
    "×🏵️ चुडक्कड़ 🏵️×",
    "×🪻सुआर🪻×",
    "×🌻रण्डी🌻×",
    "×🌼चक्का🌼×","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫 𝐤𝐫𝐮","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐫","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐚 𝐛𝐚𝐥𝐭𝐤𝐚𝐚𝐫","𝐛𝐡𝐠 𝐦𝐭 𝐜𝐯𝐫 𝐥𝐞","𝐭𝐞𝐫𝐢 𝐦𝐚𝐚 𝐦𝐫 𝐣𝐚𝐲𝐞𝐠𝐢","𝐜𝐡𝐮𝐭𝐦𝐚𝐫𝐢𝐤𝐞","𝐩𝐚𝐩𝐚 𝐤𝐨 𝐡𝐚𝐭𝐞 𝐝𝐞𝐠𝐚?","𝐭𝐞𝐫𝐚 𝐩𝐚𝐩𝐚 𝐤𝐢𝐰𝐢 𝐡𝐞𝐫𝐞", "~×🌑teri ma ka balatkaar🌑×~",
    "~×🌒𝐁ʜɪ𝐊ᴀʀ𝐈 bhikh maang🌒×~",
    "~×🌓2019 ke 𝐂ʜᴀ𝐏ʀɪ🌓×~",
    "~×🌔𝐓ᴍ𝐊ᴄ mai chppal maru🌔×~",
    "~×🌕𝐇ᴀ𝐊ʟᴇ🌕×~",
    "~×🌝𝐓ᴍ𝐊ʙ mai chappal maru🌝×~",
    "~×🌖𝐆ᴀ𝐖ᴀʀ🌖×~",
    "~×🌗𝐂ʜᴜ𝐃ᴅᴋ𝐀ʀ🌗×~",
    "~×🌘𝐑ᴀɴ𝐃ɪ🌘×~",
    "~×🌘𝐂ʜᴀ𝐌ᴀʀ🌘×~",
    "~×🌚𝐆ᴀ𝐍ᴅᴜ🌚×~",
    "~×🌑𝐁ɪ𝐓ᴄʜ🌑×~",
    "~×🌒𝐓ᴍ𝐑🌒×~",
    "~×🌓𝐏ᴏᴏ𝐑🌓×~",
    "~×🌔𝐋ᴀ𝐌ᴏ🌔×~",
    "~×🌕𝐌ᴏ𝐓ᴇ🌕×~",
    "~×🌝𝐍ɪɢ𝐆ꫝ🌕×~",
    "~×🌖𝐒ᴘᴀ𝐌ᴍᴇ𝐑🌖×~",
    "~×🌗𝐋ᴀɴᴅ 𝐋ᴇ🌗×~",
    "~×🌘𝐊ᴀ𝐋ᴡe Muh mai le🌘×~",
    "~×🌑𝐆ᴀɴᴅ 𝐌ᴀʀᴀ baune🌑×~",
    "~×🌚𝐂ʜᴜ𝐃 rndi🌚×~",
    "~×🌒𝐂ᴠʀ 𝐊ʀ chote tatte🌒×~",
    "~×🌓𝐒ᴘᴇʀᴍ 𝐂ʜᴀᴛ🌓×~",
    "~×🌔𝐂ʜɪ𝐍ɴaʀ chote tatte🌔×~",
    "~×🌕bhag 𝐊ɪ𝐃🌕×~",
    "~×🌖𝐁ʜ𝐀Gᴀ kyu🌖×~",
    "~×🌗𝐁ᴀ𝐔ɴᴇ hkle🌗×~",
    "~×🌘𝐌ᴏᴄ𝐇ɪ 𝐊ᴇ 𝐋ᴀ𝐃ᴋᴇ🌘×~",
     "𝑲𝒚𝒂 𝒓𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒇𝒚𝒕𝒆𝒓 𝒃𝒂𝒏𝒆𝒈𝒂😝😝",
"𝐇𝐞𝐥𝐥𝐨 𝐡𝐞𝐥𝐥𝐨 𝐭𝐠 𝐧𝐜 𝐝𝐮 𝐤𝐲𝐚?🤮",
"𝑨𝒂 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒕𝒆𝒓𝒆𝒌𝒐 𝒕𝒈 𝒇𝒚𝒕𝒊𝒏𝒈 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🦧",
"𝑲𝒚𝒂 𝒉𝒖𝒂 𝒄𝒐𝒗𝒆𝒓 𝒏𝒉𝒊 𝒉𝒐𝒓𝒂 𝒌𝒚𝒂🥴",
"𝑩𝒂𝒂𝒑 𝒔𝒆 𝒃𝒉𝒊𝒅𝒆𝒈𝒂 𝒕𝒐 𝒄𝒉𝒖𝒅𝒆𝒈𝒂 𝒉𝒊 𝒏𝒂 𝒓𝒏𝒅𝒊𝒌𝒆🤒",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒊 𝒎𝒂𝒙𝒊 𝒎𝒆 15 𝒓𝒐𝒄𝒌𝒆𝒕 𝒍𝒂𝒖𝒏𝒄𝒉𝒆𝒓 𝒍𝒂𝒖𝒏𝒄𝒉🧨",
"𝑷𝒚 𝒄𝒉𝒂𝒍𝒂𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖 𝒌𝒚𝒂 𝒃𝒆𝒕𝒂🥱🥱",
"𝑻𝒆𝒓𝒊 𝒎𝒎𝒚 𝒎𝒂𝒏𝒈𝒂𝒍 𝒃𝒂𝒛𝒂𝒓 𝒎𝒆 𝒏𝒂𝒏𝒈𝒊 𝒉𝒐𝒕𝒊 𝒉🤣",
"𝑱𝒂𝒃 𝒈𝒂𝒂𝒏𝒅 𝒎𝒆 𝒏𝒉𝒊 𝒕𝒉𝒂 𝒈𝒖𝒅𝒂 𝒇𝒊𝒓 𝒌𝒚𝒖 𝒃𝒊𝒄𝒉 𝒎𝒆 𝒌𝒖𝒅𝒂🤔",
"𝑻𝒆𝒓𝒊 𝒏𝒂𝒏𝒊 𝒄𝒉𝒖𝒅 𝒈𝒚𝒊 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎 𝒅𝒉𝒂𝒎🕷️",
"𝑻𝒆𝒓𝒊 𝒄𝒉𝒖𝒅𝒂𝒊 𝒂𝒃 𝒏𝒉𝒊 𝒓𝒖𝒌𝒆𝒈𝒊 𝒃𝒆𝒕𝒂🛑",
"𝑰𝒕𝒏𝒆 𝒎𝒆 𝒉𝒊 𝒈𝒂𝒂𝒏𝒅 𝒇𝒂𝒕 𝒈𝒚𝒊🤣",
"𝑮𝒄 𝒔𝒆𝒆𝒏 𝒍𝒆 𝒎𝒂𝒅𝒉𝒆𝒓𝒄𝒉𝒐𝒅 𝒃𝒂𝒈𝒉 𝒎𝒂𝒕🤢",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝑨𝒏𝒂𝒓𝒌𝒂𝒍𝒊👙",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒕𝒂𝒌𝒍𝒊🕶️",
"𝑻𝒎𝒌𝒄",
"𝑻𝒃𝒌𝒄",
"𝑲𝒂𝒓 𝒏𝒂 𝒇𝒚𝒕🎮",
"𝑲𝒚𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒃𝒐𝒕?🍑",
"𝑻𝒆𝒍𝒆 𝒑𝒓 𝒏𝒄 𝒌𝒂𝒓𝒏𝒂 𝒔𝒊𝒌𝒉𝒂𝒖?🗣️",
"𝑩𝒂𝒈𝒉 𝒌𝒚𝒖 𝒓𝒂𝒉𝒂 𝒉𝒂𝒊🤑",
"𝑨𝒂 𝒕𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒑𝒚 𝒔𝒊𝒌𝒉𝒂𝒕𝒂🙇‍♂️",
"𝑲𝒉𝒂𝒚𝒆 𝒃𝒖𝒓𝒈𝒆𝒓 𝒖𝒔𝒌𝒊 𝒃𝒉𝒆𝒏 𝒄𝒉𝒖𝒅𝒆 𝒈𝒉𝒓 𝒈𝒉𝒓🏃‍♀️",
"𝑻𝒆𝒓𝒊 𝒎𝒂𝒂 𝒌𝒐 𝒃𝒂𝒅 𝒕𝒐𝒖𝒄𝒉 𝒌𝒓𝒖?", "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💜) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🤍) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🖤) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩷) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (❤️‍🔥) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (🩵) ༂",
    "ᵀᴱᴿᴵ ᴹᴬᴬ Cʜɪꪀꫝʟ (💛) ༂","𝑇𝑀𝐾𝐵",
    "𝑇𝑀𝐾𝐶",
    "𝑇𝑀𝐾𝐿",
    "𝑇𝐵𝐾𝐶",
    "𝑇𝐵𝐾𝐵",
    "𝑇𝐵𝐾𝐿",
    "𝑇𝑁𝐾𝐶",
    "𝑇𝑁𝐾𝐵",
    "𝑇𝑁𝐾𝐿",
    "𝑇𝑀𝑅",
    "𝑇𝐵𝑅",
    "𝑇𝑁𝑅", "×🌹TMR🌹×",
    "×🌺TMKC🌺×",
    "×🌷GAREEB🌷×",
    "×🪷HAKLE🪷×",
    "×🌸BAUNE🌸×",
    "×💮CHAPRI💮×",
    "×🏵️TMKB🏵️×",
    "×🪻SUAR🪻×",
    "×🌻CHOTE TATTE🌻×",
    "×🌼KALWA🌼×", "×🌹माधरचोद🌹×",
    "×🌺गुलाम 🌺×",
    "×🌷गरीब🌷×",
    "×🪷 कामजोर🪷×",
    "×🌸चूतिया 🌸×",
    "×💮 लुंडचूस 💮×",
    "×🏵️ चुडक्कड़ 🏵️×",
    "×🪻सुआर🪻×",
    "×🌻रण्डी🌻×",
    "×🌼चक्का🌼×","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐢 𝐜𝐡𝐮𝐭 𝐩𝐞 𝐜𝐡𝐚𝐩𝐩𝐚𝐥","𝐭𝐞𝐫𝐢 𝐦𝐦𝐲 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫 𝐤𝐫𝐮","𝐭𝐞𝐫𝐢 𝐝𝐢𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐛𝐮𝐚 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐧𝐚𝐧𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐜𝐡𝐚𝐜𝐡𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐚𝐫","𝐭𝐞𝐫𝐢 𝐝𝐚𝐝𝐢 𝐤𝐚 𝐛𝐚𝐥𝐚𝐭𝐤𝐚𝐫","𝐭𝐞𝐫𝐢 𝐦𝐚𝐦𝐢 𝐤𝐚 𝐛𝐚𝐥𝐭𝐤𝐚𝐚𝐫","𝐛𝐡𝐠 𝐦𝐭 𝐜𝐯𝐫 𝐥𝐞","𝐭𝐞𝐫𝐢 𝐦𝐚𝐚 𝐦𝐫 𝐣𝐚𝐲𝐞𝐠𝐢","𝐜𝐡𝐮𝐭𝐦𝐚𝐫𝐢𝐤𝐞","𝐩𝐚𝐩𝐚 𝐤𝐨 𝐡𝐚𝐭𝐞 𝐝𝐞𝐠𝐚?","𝐭𝐞𝐫𝐚 𝐩𝐚𝐩𝐚 𝐤𝐢𝐰𝐢 𝐡𝐞𝐫𝐞",
]

NCEMO_EMOJIS = [
    "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️",
    "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡",
    "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛",
    "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛", "💚","🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐻‍❄️", "🐨", "🐯", "🦁", "🐮", "🐷", "🐸", "🐵", "🐔", "🐧", "🐦", "🐤", "🦆", "🦅", "🦉", "🦇", "🐺", "🐗", "🐴", "🦄", "🐝", "🪱", "🐛", "🦋", "🐌", "🐞", "🐜", "🪰", "🪲", "🪳", "🦗", "🕷", "🕸", "🦂", "🐢", "🐍", "🦎", "🦖", "🦕", "🐙", "🦑", "🦐", "🦞", "🦀", "🐡", "🐠", "🐟", "🐬", "🐳", "🐋", "🦈", "🐊", "🐅", "🐆", "🦓", "🦍", "🦧", "🦣", "🐘", "🦛", "🦏", "🐪", "🐫", "🦒", "🦘", "🦬", "🐃", "🐂", "🐄", "🐎", "🐖", "🐏", "🐑", "🦙", "🐐", "🦌", "🐕", "🐩", "🦮", "🐕‍🦺", "🐈", "🐈‍⬛", "🐓", "🦃", "🦚", "🦜", "🦢", "🦩", "🕊", "🐇", "🦝", "🦨", "🦡", "🦦", "🦦", "🦫", "🦫", "🦔", "🐾", "🐉", "🐲", "🌵", "🎄", "🌲", "🌳", "🌴", "🌱", "🌿", "☘️", "🍀", "🎍", "🎋", "🍃", "🍂", "🍁", "🍄", "🐚", "🪨", "🌾", "💐", "🌷", "🌹", "🥀", "🌺", "🌸", "🌼", "🌻", "🌞", "🌝", "🌛", "🌜", "🌚", "🌕", "🌖", "🌗", "🌘", "🌑", "🌒", "🌓", "🌔", "🌙", "🌎", "🌍", "🌏", "🪐", "💫", "⭐️", "🌟", "✨", "⚡️", "☄️", "💥", "🔥", "🌪", "🌈", "☀️", "🌤", "⛅️", "🌥", "☁️", "🌦", "🌧", "⛈", "🌩", "🌨", "❄️", "☃️", "⛄️", "🌬", "💨", "💧", "💦", "☔️", "☂️", "🌊", "🌫","🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪", "🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪","🥰", "💖", "✨", "🎀", "🍭", "🧸", "🐣", "🌸", "🦋", "🌈", "🍼", "🧁", "🧚‍♀️", "🎈", "🍓", "🍉", "🍪", "🍩", "🥞", "🍯", "🍦", "🍫", "🍧", "🍨", "🍮", "🥧", "🧁", "🎂", "🧁", "🍼",    "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️",
    "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡",
    "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛",
    "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛", "💚","🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐻‍❄️", "🐨", "🐯", "🦁", "🐮", "🐷", "🐸", "🐵", "🐔", "🐧", "🐦", "🐤", "🦆", "🦅", "🦉", "🦇", "🐺", "🐗", "🐴", "🦄", "🐝", "🪱", "🐛", "🦋", "🐌", "🐞", "🐜", "🪰", "🪲", "🪳", "🦗", "🕷", "🕸", "🦂", "🐢", "🐍", "🦎", "🦖", "🦕", "🐙", "🦑", "🦐", "🦞", "🦀", "🐡", "🐠", "🐟", "🐬", "🐳", "🐋", "🦈", "🐊", "🐅", "🐆", "🦓", "🦍", "🦧", "🦣", "🐘", "🦛", "🦏", "🐪", "🐫", "🦒", "🦘", "🦬", "🐃", "🐂", "🐄", "🐎", "🐖", "🐏", "🐑", "🦙", "🐐", "🦌", "🐕", "🐩", "🦮", "🐕‍🦺", "🐈", "🐈‍⬛", "🐓", "🦃", "🦚", "🦜", "🦢", "🦩", "🕊", "🐇", "🦝", "🦨", "🦡", "🦦", "🦦", "🦫", "🦫", "🦔", "🐾", "🐉", "🐲", "🌵", "🎄", "🌲", "🌳", "🌴", "🌱", "🌿", "☘️", "🍀", "🎍", "🎋", "🍃", "🍂", "🍁", "🍄", "🐚", "🪨", "🌾", "💐", "🌷", "🌹", "🥀", "🌺", "🌸", "🌼", "🌻", "🌞", "🌝", "🌛", "🌜", "🌚", "🌕", "🌖", "🌗", "🌘", "🌑", "🌒", "🌓", "🌔", "🌙", "🌎", "🌍", "🌏", "🪐", "💫", "⭐️", "🌟", "✨", "⚡️", "☄️", "💥", "🔥", "🌪", "🌈", "☀️", "🌤", "⛅️", "🌥", "☁️", "🌦", "🌧", "⛈", "🌩", "🌨", "❄️", "☃️", "⛄️", "🌬", "💨", "💧", "💦", "☔️", "☂️", "🌊", "🌫","🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪", "🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪","🥰", "💖", "✨", "🎀", "🍭", "🧸", "🐣", "🌸", "🦋", "🌈", "🍼", "🧁", "🧚‍♀️", "🎈", "🍓", "🍉", "🍪", "🍩", "🥞", "🍯", "🍦", "🍫", "🍧", "🍨", "🍮", "🥧", "🧁", "🎂", "🧁", "🍼",    "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️",
    "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡",
    "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛",
    "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛", "💚","🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐻‍❄️", "🐨", "🐯", "🦁", "🐮", "🐷", "🐸", "🐵", "🐔", "🐧", "🐦", "🐤", "🦆", "🦅", "🦉", "🦇", "🐺", "🐗", "🐴", "🦄", "🐝", "🪱", "🐛", "🦋", "🐌", "🐞", "🐜", "🪰", "🪲", "🪳", "🦗", "🕷", "🕸", "🦂", "🐢", "🐍", "🦎", "🦖", "🦕", "🐙", "🦑", "🦐", "🦞", "🦀", "🐡", "🐠", "🐟", "🐬", "🐳", "🐋", "🦈", "🐊", "🐅", "🐆", "🦓", "🦍", "🦧", "🦣", "🐘", "🦛", "🦏", "🐪", "🐫", "🦒", "🦘", "🦬", "🐃", "🐂", "🐄", "🐎", "🐖", "🐏", "🐑", "🦙", "🐐", "🦌", "🐕", "🐩", "🦮", "🐕‍🦺", "🐈", "🐈‍⬛", "🐓", "🦃", "🦚", "🦜", "🦢", "🦩", "🕊", "🐇", "🦝", "🦨", "🦡", "🦦", "🦦", "🦫", "🦫", "🦔", "🐾", "🐉", "🐲", "🌵", "🎄", "🌲", "🌳", "🌴", "🌱", "🌿", "☘️", "🍀", "🎍", "🎋", "🍃", "🍂", "🍁", "🍄", "🐚", "🪨", "🌾", "💐", "🌷", "🌹", "🥀", "🌺", "🌸", "🌼", "🌻", "🌞", "🌝", "🌛", "🌜", "🌚", "🌕", "🌖", "🌗", "🌘", "🌑", "🌒", "🌓", "🌔", "🌙", "🌎", "🌍", "🌏", "🪐", "💫", "⭐️", "🌟", "✨", "⚡️", "☄️", "💥", "🔥", "🌪", "🌈", "☀️", "🌤", "⛅️", "🌥", "☁️", "🌦", "🌧", "⛈", "🌩", "🌨", "❄️", "☃️", "⛄️", "🌬", "💨", "💧", "💦", "☔️", "☂️", "🌊", "🌫","🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪", "🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪","🥰", "💖", "✨", "🎀", "🍭", "🧸", "🐣", "🌸", "🦋", "🌈", "🍼", "🧁", "🧚‍♀️", "🎈", "🍓", "🍉", "🍪", "🍩", "🥞", "🍯", "🍦", "🍫", "🍧", "🍨", "🍮", "🥧", "🧁", "🎂", "🧁", "🍼",    "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️",
    "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡",
    "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛",
    "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛", "💚","🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐻‍❄️", "🐨", "🐯", "🦁", "🐮", "🐷", "🐸", "🐵", "🐔", "🐧", "🐦", "🐤", "🦆", "🦅", "🦉", "🦇", "🐺", "🐗", "🐴", "🦄", "🐝", "🪱", "🐛", "🦋", "🐌", "🐞", "🐜", "🪰", "🪲", "🪳", "🦗", "🕷", "🕸", "🦂", "🐢", "🐍", "🦎", "🦖", "🦕", "🐙", "🦑", "🦐", "🦞", "🦀", "🐡", "🐠", "🐟", "🐬", "🐳", "🐋", "🦈", "🐊", "🐅", "🐆", "🦓", "🦍", "🦧", "🦣", "🐘", "🦛", "🦏", "🐪", "🐫", "🦒", "🦘", "🦬", "🐃", "🐂", "🐄", "🐎", "🐖", "🐏", "🐑", "🦙", "🐐", "🦌", "🐕", "🐩", "🦮", "🐕‍🦺", "🐈", "🐈‍⬛", "🐓", "🦃", "🦚", "🦜", "🦢", "🦩", "🕊", "🐇", "🦝", "🦨", "🦡", "🦦", "🦦", "🦫", "🦫", "🦔", "🐾", "🐉", "🐲", "🌵", "🎄", "🌲", "🌳", "🌴", "🌱", "🌿", "☘️", "🍀", "🎍", "🎋", "🍃", "🍂", "🍁", "🍄", "🐚", "🪨", "🌾", "💐", "🌷", "🌹", "🥀", "🌺", "🌸", "🌼", "🌻", "🌞", "🌝", "🌛", "🌜", "🌚", "🌕", "🌖", "🌗", "🌘", "🌑", "🌒", "🌓", "🌔", "🌙", "🌎", "🌍", "🌏", "🪐", "💫", "⭐️", "🌟", "✨", "⚡️", "☄️", "💥", "🔥", "🌪", "🌈", "☀️", "🌤", "⛅️", "🌥", "☁️", "🌦", "🌧", "⛈", "🌩", "🌨", "❄️", "☃️", "⛄️", "🌬", "💨", "💧", "💦", "☔️", "☂️", "🌊", "🌫","🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪", "🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪","🥰", "💖", "✨", "🎀", "🍭", "🧸", "🐣", "🌸", "🦋", "🌈", "🍼", "🧁", "🧚‍♀️", "🎈", "🍓", "🍉", "🍪", "🍩", "🥞", "🍯", "🍦", "🍫", "🍧", "🍨", "🍮", "🥧", "🧁", "🎂", "🧁", "🍼",    "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️",
    "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡",
    "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛",
    "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️", "🧡", "💛", "💚","🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐻‍❄️", "🐨", "🐯", "🦁", "🐮", "🐷", "🐸", "🐵", "🐔", "🐧", "🐦", "🐤", "🦆", "🦅", "🦉", "🦇", "🐺", "🐗", "🐴", "🦄", "🐝", "🪱", "🐛", "🦋", "🐌", "🐞", "🐜", "🪰", "🪲", "🪳", "🦗", "🕷", "🕸", "🦂", "🐢", "🐍", "🦎", "🦖", "🦕", "🐙", "🦑", "🦐", "🦞", "🦀", "🐡", "🐠", "🐟", "🐬", "🐳", "🐋", "🦈", "🐊", "🐅", "🐆", "🦓", "🦍", "🦧", "🦣", "🐘", "🦛", "🦏", "🐪", "🐫", "🦒", "🦘", "🦬", "🐃", "🐂", "🐄", "🐎", "🐖", "🐏", "🐑", "🦙", "🐐", "🦌", "🐕", "🐩", "🦮", "🐕‍🦺", "🐈", "🐈‍⬛", "🐓", "🦃", "🦚", "🦜", "🦢", "🦩", "🕊", "🐇", "🦝", "🦨", "🦡", "🦦", "🦦", "🦫", "🦫", "🦔", "🐾", "🐉", "🐲", "🌵", "🎄", "🌲", "🌳", "🌴", "🌱", "🌿", "☘️", "🍀", "🎍", "🎋", "🍃", "🍂", "🍁", "🍄", "🐚", "🪨", "🌾", "💐", "🌷", "🌹", "🥀", "🌺", "🌸", "🌼", "🌻", "🌞", "🌝", "🌛", "🌜", "🌚", "🌕", "🌖", "🌗", "🌘", "🌑", "🌒", "🌓", "🌔", "🌙", "🌎", "🌍", "🌏", "🪐", "💫", "⭐️", "🌟", "✨", "⚡️", "☄️", "💥", "🔥", "🌪", "🌈", "☀️", "🌤", "⛅️", "🌥", "☁️", "🌦", "🌧", "⛈", "🌩", "🌨", "❄️", "☃️", "⛄️", "🌬", "💨", "💧", "💦", "☔️", "☂️", "🌊", "🌫","🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪", "🍫", "🍩", "🍪", "🧁", "🍰", "🍮", "🍨", "🍦", "🥧", "🍬", "🍭", "🍫", "🍩", "🍪","🥰", "💖", "✨", "🎀", "🍭", "🧸", "🐣", "🌸", "🦋", "🌈", "🍼", "🧁", "🧚‍♀️", "🎈", "🍓", "🍉", "🍪", "🍩", "🥞", "🍯", "🍦", "🍫", "🍧", "🍨", "🍮", "🥧", "🧁", "🎂", "🧁", "🍼",
]

# ---------------------------
# GLOBAL STATE
# ---------------------------
# load or initialize SUDO users
if os.path.exists(SUDO_FILE):
    try:
        with open(SUDO_FILE, "r", encoding="utf-8") as f:
            _loaded = json.load(f)
            SUDO_USERS = set(int(x) for x in _loaded)
    except Exception:
        SUDO_USERS = {OWNER_ID}
else:
    SUDO_USERS = {OWNER_ID}

if OWNER_ID_2:
    SUDO_USERS.add(OWNER_ID_2)

with open(SUDO_FILE, "w", encoding="utf-8") as f:
    json.dump(list(SUDO_USERS), f)

def save_sudo():
    with open(SUDO_FILE, "w", encoding="utf-8") as f:
        json.dump(list(SUDO_USERS), f)

# Per-chat group tasks: chat_id -> dict[token_key -> task]
group_tasks: Dict[int, Dict[str, asyncio.Task]] = {}
pfp_tasks: Dict[int, asyncio.Task] = {}
slide_targets = set()
slidespam_targets = set()
swipe_mode = {}
apps, bots = [], []
delay = 0.2 # High speed default delay

logging.basicConfig(level=logging.INFO)

# ---------------------------
# DECORATORS
# ---------------------------
def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_user:
            return
        uid = update.effective_user.id
        if uid not in SUDO_USERS:
            return await update.message.reply_text("BHOKTE REH KIDDE YE TERE Soms PAPA KI HI COMMAND SUNEGI")
        return await func(update, context)
    return wrapper

def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_user:
            return
        uid = update.effective_user.id
        if uid != OWNER_ID:
            return await update.message.reply_text("APNE BAAP KO BHEJ TATTE")
        return await func(update, context)
    return wrapper

# ---------------------------
# BOT LOOP used by gcnc/ncemo
# ---------------------------
async def bot_loop(bot, chat_id, base, mode):
    i = 0
    while True:
        try:
            if mode == "raid":
                text = f"{base} {RAID_TEXTS[i % len(RAID_TEXTS)]}"
            else:
                text = f"{base} {NCEMO_EMOJIS[i % len(NCEMO_EMOJIS)]}"
            
            # Use a slightly longer delay if it's too fast, to avoid instant flood
            actual_delay = max(delay, 0.1)
            
            await bot.set_chat_title(chat_id, text)
            i += 1
            await asyncio.sleep(actual_delay)
        except Exception as e:
            err_str = str(e).lower()
            if "not found" in err_str or "forbidden" in err_str:
                print(f"[INFO] Bot loop stopped in {chat_id} due to access error: {e}")
                break
            if "not_modified" in err_str:
                # If title is same, just skip this iteration and wait a bit
                i += 1
                await asyncio.sleep(delay)
                continue
            if "flood" in err_str:
                wait_time = 30
                try:
                    import re
                    match = re.search(r"retry in (\d+)", err_str)
                    if match:
                        wait_time = int(match.group(1)) + 2 # Add extra safety margin
                except:
                    pass
                print(f"[WARN] Flood in {chat_id}, waiting {wait_time}s")
                await asyncio.sleep(wait_time)
                continue
            print(f"[WARN] Bot error in chat {chat_id}: {e}")
            await asyncio.sleep(2)

# --- COMMANDS ---
async def ready_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Find which bot this is by checking the token
    bot_idx = "Unknown"
    current_token = context.bot.token
    for idx, token in enumerate(TOKENS):
        if token == current_token:
            bot_idx = idx + 1
            break
            
    text = (
        f"𓆩 𝐁𝐎𝐓 ({bot_idx})𝐈𝐒 𝐑𝐄𝐀𝐃𝐘 𓆪\n\n"
        "Soms BOTS "
    )
    await update.message.reply_text(text)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 Soms's all  Bot Help Menu\n\n"
        " GC Loops:\n"
        "/gcnc <text>\n/ncemo <text>\n/gcpfpchanger (reply)\n/stoppfp\n/stopgcnc\n/stopall\n/delay <sec>\n/status\n\n"
        "🎯 Slide & Spam:\n"
        "/targetslide (reply)\n/stopslide (reply)\n/slidespam (reply)\n/stopslidespam (reply)\n\n"
        "⚡ Swipe Mode:\n"
        "/swipe <name>\n/stopswipe\n\n"
        "👑 SUDO Management:\n"
        "/addsudo (reply)\n/delsudo (reply)\n/listsudo\n\n"
        "🛠 Misc:\n/myid\n/ping"                              "HATERs REMEMBER THE NAME OF YOUR FATHER Soms"                                 "HATERs ABB BOT MENU PADH KE BHAGOOOOOOO"
    )

async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start_time = time.time()
    msg = await update.message.reply_text("🏓 Pinging...")
    end_time = time.time()
    latency = int((end_time - start_time) * 1000)
    await msg.edit_text(f"🏓 Pong! ✅ {latency} ms")

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🆔 Your ID: {update.effective_user.id}")

# --- GC Loops ---
async def pfp_loop(chat_id, photo_bytes):
    while True:
        try:
            # Optimized: Parallelize setting PFP across bots
            tasks = []
            for bot in bots:
                tasks.append(bot.set_chat_photo(chat_id=chat_id, photo=bytes(photo_bytes)))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            active_bots = 0
            has_flood = False
            max_flood_wait = 0

            for i, res in enumerate(results):
                if isinstance(res, Exception):
                    err_str = str(res).lower()
                    if "not found" in err_str or "forbidden" in err_str:
                        continue
                    if "flood" in err_str:
                        has_flood = True
                        try:
                            import re
                            match = re.search(r"retry in (\d+)", err_str)
                            if match:
                                max_flood_wait = max(max_flood_wait, int(match.group(1)))
                        except:
                            max_flood_wait = max(max_flood_wait, 30)
                        active_bots += 1 # Keep alive during flood
                    else:
                        print(f"Error changing GC PFP for bot {i}: {res}")
                else:
                    active_bots += 1
            
            if active_bots == 0:
                print(f"[INFO] PFP loop stopped in {chat_id} (no active bots)")
                break
            
            if has_flood:
                wait = (max_flood_wait or 30) + 1
                print(f"[WARN] PFP Flood in {chat_id}, waiting {wait}s")
                await asyncio.sleep(wait)
            else:
                await asyncio.sleep(delay)
        except Exception as e:
            print(f"[CRIT] PFP loop global error in {chat_id}: {e}")
            await asyncio.sleep(5)

@only_sudo
async def gcpfpchanger(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not update.message.reply_to_message or not (update.message.reply_to_message.photo or update.message.reply_to_message.document):
        return await update.message.reply_text("⚠️ Reply to a photo or a file to start continuous GC profile picture loop.")
    
    # Get the largest photo or the file
    if update.message.reply_to_message.photo:
        file_id = update.message.reply_to_message.photo[-1].file_id
    else:
        file_id = update.message.reply_to_message.document.file_id
        
    try:
        new_photo = await context.bot.get_file(file_id)
        photo_bytes = await new_photo.download_as_bytearray()
        
        if chat_id in pfp_tasks:
            pfp_tasks[chat_id].cancel()
            
        pfp_tasks[chat_id] = asyncio.create_task(pfp_loop(chat_id, photo_bytes))
        await update.message.reply_text("🔄  GC PFP loop started.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

@only_sudo
async def stoppfp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in pfp_tasks:
        pfp_tasks[chat_id].cancel()
        del pfp_tasks[chat_id]
        await update.message.reply_text("🛑 Continuous GC PFP loop stopped.")
    else:
        await update.message.reply_text("⚠️ No active PFP loop in this chat.")

@only_sudo
async def gcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /gcnc <text>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    group_tasks.setdefault(chat_id, {})
    # Optimized: Concurrent task starting
    async def start_bot(bot, base, mode):
        key = getattr(bot, "token", str(id(bot)))
        if key not in group_tasks[chat_id]:
            task = asyncio.create_task(bot_loop(bot, chat_id, base, mode))
            group_tasks[chat_id][key] = task

    tasks = [start_bot(bot, base, "raid") for bot in bots]
    await asyncio.gather(*tasks)
    await update.message.reply_text("🔄 GC name loop started with raid texts.")

@only_sudo
async def ncemo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("⚠️ Usage: /ncemo <text>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    group_tasks.setdefault(chat_id, {})
    async def start_bot(bot, base, mode):
        key = getattr(bot, "token", str(id(bot)))
        if key not in group_tasks[chat_id]:
            task = asyncio.create_task(bot_loop(bot, chat_id, base, mode))
            group_tasks[chat_id][key] = task

    tasks = [start_bot(bot, base, "emoji") for bot in bots]
    await asyncio.gather(*tasks)
    await update.message.reply_text("🔄 Emoji loop started with all bots.")

@only_sudo
async def stopgcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in group_tasks:
        for task in group_tasks[chat_id].values():
            task.cancel()
        group_tasks[chat_id] = {}
        await update.message.reply_text("⏹ Loop stopped in this GC.")

@only_sudo
async def stopall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for chat_id in list(group_tasks.keys()):
        for task in group_tasks[chat_id].values():
            task.cancel()
        group_tasks[chat_id] = {}
    await update.message.reply_text("⏹ All loops stopped.")

@only_sudo
async def delay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global delay
    if not context.args: return await update.message.reply_text(f"⏱ Current delay: {delay}s")
    try:
        delay = max(0.1, float(context.args[0]))
        await update.message.reply_text(f"✅ Delay set to {delay}s")
    except: await update.message.reply_text("⚠️ Invalid number.")

@only_sudo
async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "📊 Active Loops:\n"
    for chat_id, tasks in group_tasks.items():
        msg += f"Chat {chat_id}: {len(tasks)} bots running\n"
    await update.message.reply_text(msg)

# --- SUDO ---
@only_owner
async def addsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        SUDO_USERS.add(uid); save_sudo()
        await update.message.reply_text(f"✅ {uid} added as sudo.")

@only_owner
async def delsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        if uid in SUDO_USERS:
            SUDO_USERS.remove(uid); save_sudo()
            await update.message.reply_text(f"🗑 {uid} removed from sudo.")

@only_sudo
async def listsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👑 SUDO USERS:\n" + "\n".join(map(str, SUDO_USERS)))

# --- Slide / Spam / Swipe ---
@only_sudo
async def targetslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slide_targets.add(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🎯 Target slide added.")

@only_sudo
async def stopslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        slide_targets.discard(uid)
        await update.message.reply_text("🛑 Target slide stopped.")

@only_sudo
async def slidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slidespam_targets.add(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("💥 Slide spam started.")

@only_sudo
async def stopslidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slidespam_targets.discard(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🛑 Slide spam stopped.")

@only_sudo
async def swipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("⚠️ Usage: /swipe <name>")
    swipe_mode[update.message.chat_id] = " ".join(context.args)
    await update.message.reply_text(f"⚡ Swipe mode ON with name: {swipe_mode[update.message.chat_id]}")

@only_sudo
async def stopswipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    swipe_mode.pop(update.message.chat_id, None)
    await update.message.reply_text("🛑 Swipe mode stopped.")

# --- Auto Replies ---
async def auto_replies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, chat_id = update.message.from_user.id, update.message.chat_id
    if uid in slide_targets:
        for text in RAID_TEXTS: await update.message.reply_text(text)
    if uid in slidespam_targets:
        for text in RAID_TEXTS: await update.message.reply_text(text)
    if chat_id in swipe_mode:
        for text in RAID_TEXTS: await update.message.reply_text(f"{swipe_mode[chat_id]} {text}")

# ---------------------------
# BUILD APP & RUN
# ---------------------------
def build_app(token):
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("ready", ready_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("ping", ping_cmd))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("gcnc", gcnc))
    app.add_handler(CommandHandler("gcpfpchanger", gcpfpchanger))
    app.add_handler(CommandHandler("stoppfp", stoppfp))
    app.add_handler(CommandHandler("ncemo", ncemo))
    app.add_handler(CommandHandler("stopgcnc", stopgcnc))
    app.add_handler(CommandHandler("stopall", stopall))
    app.add_handler(CommandHandler("delay", delay_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("addsudo", addsudo))
    app.add_handler(CommandHandler("delsudo", delsudo))
    app.add_handler(CommandHandler("listsudo", listsudo))
    app.add_handler(CommandHandler("targetslide", targetslide))
    app.add_handler(CommandHandler("stopslide", stopslide))
    app.add_handler(CommandHandler("slidespam", slidespam))
    app.add_handler(CommandHandler("stopslidespam", stopslidespam))
    app.add_handler(CommandHandler("swipe", swipe))
    app.add_handler(CommandHandler("stopswipe", stopswipe))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_replies))
    return app

async def run_all_bots():
    global apps, bots
    # deduplicate tokens while preserving order
    seen = set(); unique_tokens = []
    for t in TOKENS:
        if t and t not in seen:
            seen.add(t); unique_tokens.append(t)
    
    # CRITICAL: If tokens are shared across bots, it causes Conflict (409).
    # We must ensure each token is used by exactly one Application.

    for token in unique_tokens:
        try:
            # Check if this token is already being managed by another process/instance
            # Although we deduplicate here, we ensure a clean start.
            app = build_app(token)
            apps.append(app)
            bots.append(app.bot)
        except Exception as e:
            print("Failed building app:", e)

    # initialize & start apps
    for app in apps:
        try:
            await app.initialize()
            await app.start()
            # Disable set_webhook and drop pending updates to resolve conflicts
            try:
                await app.bot.delete_webhook(drop_pending_updates=True)
            except:
                pass
            await app.updater.start_polling(drop_pending_updates=True, allowed_updates=Update.ALL_TYPES)
        except Exception as e:
            if "rejected" in str(e).lower() or "unauthorized" in str(e).lower():
                print(f"[ERROR] Skipping bot due to invalid token: {e}")
                continue
            print("Failed starting app:", e)

    print("🚀 Soms Bot is running (all bots started).")
    
    # Auto-restart mechanism: keep the main loop alive and check bot health
    while True:
        await asyncio.sleep(60)
        # Periodic health check for all bots
        for i, app in enumerate(apps):
            if not app.updater.running:
                print(f"[RECOVERY] Bot {i} stopped polling, attempting to restart...")
                try:
                    await app.updater.start_polling(drop_pending_updates=True)
                except Exception as e:
                    print(f"[RECOVERY] Failed to restart bot {i}: {e}")

if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_all_bots())