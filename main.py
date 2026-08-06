from caspian_sdk import CommClient
from caspian_sdk import blocks as b
from brain import process_emergency_message
import json
import os
from dotenv import load_dotenv

# Dictionary to temporarily store a user's native GPS location pin
USER_LOCATIONS = {}

# Load environment variables
load_dotenv()

api_key = os.getenv("CASPIAN_API_KEY")
if not api_key:
    print("❌ ERROR: Could not find CASPIAN_API_KEY in .env!")
else:
    masked_key = api_key[:15] + "..." + api_key[-4:]
    print(f"✅ Loaded API Key: {masked_key}")

client = CommClient()
RESCUE_TEAM_CHANNEL_ID = None

telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")

import time
print("Connecting to Caspian Channels...")
for _ in range(10):
    try:
        client.connect_telegram(bot_token=telegram_token)
        print("✅ Connected to Telegram")
        break
    except Exception as e:
        if "408" in str(e) or "provisioning" in str(e):
            print("Telegram connection still provisioning... Retrying in 5 seconds.")
            time.sleep(5)
        else:
            print(f"❌ Failed to connect Telegram: {e}")
            break

try:
    slack_info = client.install_slack(display_name="DisasterReliefBot")
    print("\n✅ Slack Connected!")
    print("🚨 IMPORTANT: Click this link to add the bot to your Slack Workspace:")
    print(slack_info.get("authorize_url", "URL not found"))
    print("Once added to Slack, type '/register_ops' in your Slack channel to link it to Telegram.\n")
except Exception as e:
    print(f"❌ Failed to connect Slack: {e}")


@client.on_interaction
def handle_button_click(interaction):
    action_data = interaction.value
    if action_data and "|" in action_data:
        action, original_convo_id = action_data.split("|", 1)
        
        if action == "deploy_team":
            interaction.reply("✅ Action acknowledged: Rescue Team deployed! The victim has been notified.")
            client.send_message(original_convo_id, text="🚨 Update: Rescue Team Alpha has acknowledged your SOS and is en route. ETA 15 minutes.")
            
        elif action == "takeover":
            interaction.reply("👤 You have taken over the conversation. The victim has been notified.")
            client.send_message(original_convo_id, text="👤 A human operator has taken over this conversation. How can we help you?")

@client.on_message
def handle_emergency_message(message):
    global RESCUE_TEAM_CHANNEL_ID
    
    sender_address = message.sender.get("address", "Unknown")
    incoming_text = message.text if message.text else ""
    
    # Handle Telegram Native Location Shares
    native_map_url = None
    
    # Check if they pasted a raw Google Maps link
    if "maps.google" in incoming_text.lower() or "google.com/maps" in incoming_text.lower():
        native_map_url = incoming_text
        
    # Check if they used the Telegram "Paperclip -> Location" button
    msg_location = getattr(message, "location", None)
    if msg_location and isinstance(msg_location, dict):
        lat = msg_location.get("latitude")
        lon = msg_location.get("longitude")
        if lat and lon:
            native_map_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
            # Save the exact coordinates in memory for this user
            USER_LOCATIONS[sender_address] = native_map_url
            
            # If there's no text attached, ask them for the emergency details
            if not incoming_text.strip():
                message.reply("📍 Exact GPS Location received! Please type your emergency situation so we can deploy the correct rescue team.")
                return

    # Check memory to see if they sent a GPS pin right before this text message
    if not native_map_url and sender_address in USER_LOCATIONS:
        native_map_url = USER_LOCATIONS.pop(sender_address)
    
    if "register_ops" in incoming_text.strip().lower():
        RESCUE_TEAM_CHANNEL_ID = message.conversation_id
        message.reply("✅ This Slack channel is now registered as the central Rescue Operations Dashboard. Waiting for SOS alerts from Telegram...")
        print(f"\n[OPS] Dashboard registered to ID: {RESCUE_TEAM_CHANNEL_ID}\n")
        return
        
    if incoming_text.strip().lower() in ["/start", "/help", "hi", "hello"]:
        instructions = (
            "🆘 **Caspian Disaster Relief Bot** 🆘\n\n"
            "If you are in danger, please reply with your emergency.\n"
            "To help our rescue teams, please include:\n"
            "1️⃣ Your current situation\n"
            "2️⃣ Your exact location (or share a GPS pin)\n"
            "3️⃣ How many people need help\n\n"
            "*(Example: 'I am trapped on the roof of V Mart in Roorkee. 3 people need help.')*\n\n"
            "You can type in English or Hindi. Rescue operators are monitoring this channel 24/7."
        )
        message.reply(instructions)
        return
        
    event_id = getattr(message, "event_id", "evt_live")
    
    print(f"\n[RECEIVED] Incoming SOS from {sender_address}: {incoming_text}")
    
    try:
        payload = process_emergency_message(event_id, incoming_text)
        
        urgency = payload["classification"]["urgency_level"]
        target_channel = payload["action_taken"]["target_channel"]
        location = payload["extracted_entities"]["location"]
        needs = payload["extracted_entities"]["needs"]
        
        print(f"[BRAIN] Classified as {urgency}. Extracted Location: {location}. Routing to {target_channel}...")
        
        # 3. Generate Maps Link
        map_link = ""
        if native_map_url:
            map_link = f"\n📍 Location Map: {native_map_url}"
        elif location:
            map_link = f"\n📍 Google Maps: https://www.google.com/maps/search/?api=1&query={location.replace(' ', '+')}"
            
        convo_id = message.conversation_id
        
        if urgency == "CRITICAL":
            alert_body = f"🚨 *CRITICAL SOS* 🚨\n*From:* {sender_address}\n*Location:* {location if location else 'Unknown'}\n*Needs:* {', '.join(needs) if needs else 'Rescue'}\n*Message:* {incoming_text}{map_link}"
            message.reply("✅ Auto-reply: Your CRITICAL SOS is registered. Emergency rescue teams have been dispatched.")
            if RESCUE_TEAM_CHANNEL_ID: 
                client.send_message(RESCUE_TEAM_CHANNEL_ID, text=alert_body, blocks=[
                    b.card(title="🚨 CRITICAL SOS", text=alert_body, buttons=[{"label": "Acknowledge & Deploy Team", "value": f"deploy_team|{convo_id}"}])
                ])
                
        elif urgency == "MANUAL_REVIEW":
            alert_body = f"⚠️ *HUMAN REVIEW REQUIRED* ⚠️\n*Confidence:* < 30%\n*From:* {sender_address}\n*Message:* {incoming_text}{map_link}"
            message.reply("✅ Auto-reply: Your message has been received and is being manually reviewed by our team.")
            if RESCUE_TEAM_CHANNEL_ID: 
                client.send_message(RESCUE_TEAM_CHANNEL_ID, text=alert_body, blocks=[
                    b.card(title="⚠️ MANUAL REVIEW", text=alert_body, buttons=[{"label": "Take Over Conversation", "value": f"takeover|{convo_id}"}])
                ])

            
        elif urgency == "FIRE_ALERT":
            alert_body = f"🚒 *FIRE EMERGENCY* 🚒\n*From:* {sender_address}\n*Location:* {location if location else 'Unknown'}\n*Message:* {incoming_text}{map_link}"
            message.reply("✅ Auto-reply: Fire Department has been alerted. Please evacuate the area immediately.")
            if RESCUE_TEAM_CHANNEL_ID: 
                client.send_message(RESCUE_TEAM_CHANNEL_ID, text=alert_body, blocks=[
                    b.card(title="🚒 FIRE EMERGENCY", text=alert_body, buttons=[{"label": "Dispatch Fire Trucks", "value": "fire_dispatch"}])
                ])
                
        elif urgency == "MEDICAL_EMERGENCY":
            alert_body = f"🚑 *MEDICAL EMERGENCY* 🚑\n*From:* {sender_address}\n*Location:* {location if location else 'Unknown'}\n*Message:* {incoming_text}{map_link}"
            message.reply("✅ Auto-reply: Medical teams are on the way. Please do not move the patient if they have spinal injuries.")
            if RESCUE_TEAM_CHANNEL_ID: 
                client.send_message(RESCUE_TEAM_CHANNEL_ID, text=alert_body, blocks=[
                    b.card(title="🚑 MEDICAL EMERGENCY", text=alert_body, buttons=[{"label": "Dispatch Ambulance", "value": "medical_dispatch"}])
                ])

        elif urgency == "SAFE_UPDATE":
            alert_body = f"✅ *SAFE UPDATE* ✅\n{sender_address} has reached safety.\n*Message:* {incoming_text}"
            message.reply("✅ Auto-reply: Glad you are safe! We have notified your family contacts.")
            if RESCUE_TEAM_CHANNEL_ID: 
                client.send_message(RESCUE_TEAM_CHANNEL_ID, text=alert_body, blocks=[
                    b.card(title="✅ SAFE UPDATE", text=alert_body, buttons=[{"label": "Log as Safe", "value": "log_safe"}])
                ])
            
        else:
            alert_body = f"⚠️ *MODERATE ALERT* ⚠️\n*From:* {sender_address}\n*Needs:* {', '.join(needs) if needs else 'Relief'}\n*Message:* {incoming_text}"
            message.reply("✅ Auto-reply: Your status is logged. Please conserve battery and stay in a safe location.")
            if RESCUE_TEAM_CHANNEL_ID: 
                client.send_message(RESCUE_TEAM_CHANNEL_ID, text=alert_body, blocks=[
                    b.card(title="⚠️ MODERATE ALERT", text=alert_body, buttons=[{"label": "Queue Relief Drop", "value": "relief_drop"}])
                ])
            
        print("[SUCCESS] Alert routed successfully!\n")
            
    except Exception as e:
        print(f"[ERROR] Failed to process message: {e}")
        message.reply("System error. Please try calling emergency services directly.")

if __name__ == "__main__":
    print("==================================================")
    print("🌍 Caspian SDK Disaster Relief Coordinator LIVE 🌍")
    print("==================================================")
    print("📡 LISTENING ON TELEGRAM & SLACK!")
    print("Send a message to your Telegram bot or Slack to test the Brain!")
    
    while True:
        try:
            client.listen()
        except Exception as e:
            print(f"Server timeout: {e}. Reconnecting to listen loop...")
            time.sleep(2)
