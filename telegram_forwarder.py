import logging
import asyncio
import os
import sys
from telethon import TelegramClient, events
from telethon.sessions import StringSession

# ==========================================
# CONFIGURATION
# ==========================================
# Credentials will be pulled securely from Koyeb's Environment Variables
try:
    # Koyeb passes these as strings; API_ID must be converted to int
    API_ID_ENV = os.environ.get('API_ID', '0')
    API_ID = int(API_ID_ENV)
    API_HASH = os.environ.get('API_HASH', '')
    SESSION_STRING = os.environ.get('SESSION_STRING', '')
except ValueError:
    print(f"[❌ ERROR] API_ID must be a number. Received: {os.environ.get('API_ID')}")
    sys.exit(1)

# Hardcoded Target Chats (Main and Second)
SOURCE_CHATS = [7733742797, 7137727056]

# --- SAFETY CHECK ---
if not API_ID or not API_HASH or not SESSION_STRING:
    print("\n[❌ ERROR] Missing Credentials!")
    print("Please ensure API_ID, API_HASH, and SESSION_STRING are set in Koyeb Environment Variables.\n")
    sys.exit(1)

# ==========================================
# SETUP LOGGING
# ==========================================
# WARNING level keeps logs clean. Only errors will appear.
logging.basicConfig(
    format='[%(levelname) 5s/%(asctime)s] %(name)s: %(message)s',
    level=logging.WARNING
)
logger = logging.getLogger(__name__)

# Initialize Client
client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)

# ==========================================
# MESSAGE HANDLER
# ==========================================
@client.on(events.NewMessage(chats=SOURCE_CHATS))
async def forward_to_saved_messages(event):
    """
    STRICTLY forwards the exact message (text, media, files) 
    to your Saved Messages ('me'). 
    """
    try:
        # Use forward_to('me') to ensure it only goes to Saved Messages
        await event.message.forward_to('me')
    except Exception as e:
        logger.error(f"Failed to forward message {event.message.id}: {e}")

# ==========================================
# MONITORING TASK
# ==========================================
async def keep_alive_logger():
    """Prints a heartbeat every hour so you know the worker is alive."""
    while True:
        await asyncio.sleep(3600)
        print("💓 Heartbeat: Forwarder is still monitoring chats...")

# ==========================================
# MAIN EXECUTION (OPTIMIZED FOR WORKERS)
# ==========================================
async def start_forwarder():
    print("🚀 Koyeb Worker Starting: Telegram Forwarder...")
    print(f"📡 Monitoring chats: {SOURCE_CHATS}")
    
    # Start the heartbeat task in the background
    asyncio.create_task(keep_alive_logger())

    while True:
        try:
            # Start client (handles login via session string)
            await client.start()
            print("✅ Connected! Listener is active.")
            
            # This waits until the client is disconnected (e.g. by Telegram)
            await client.run_until_disconnected()
            
        except Exception as e:
            logger.error(f"Critical error: {e}")
            print("🔄 Attempting to restart in 15 seconds...")
            await asyncio.sleep(15)

if __name__ == '__main__':
    try:
        # Run the event loop
        loop = asyncio.get_event_loop()
        loop.run_until_complete(start_forwarder())
    except (KeyboardInterrupt, SystemExit):
        print("\n🛑 Worker stopped by user/system.")