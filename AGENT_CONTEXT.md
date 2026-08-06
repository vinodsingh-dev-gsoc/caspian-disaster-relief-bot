# 1. System Overview
The Local Emergency & Disaster Relief Coordinator is an automated multi-channel emergency response platform designed to manage natural disaster communications (such as heavy rain, floods, and landslides in mountainous regions like Uttarakhand).The system acts as a central communication bridge between stranded victims (tourists, local farmers, residents) and emergency response teams. It ingests messy, unstructured text messages across multiple messaging platforms, processes them through an Machine Learning (ML) urgency classifier, and routes structured alerts to emergency operation centers.

# Key Capabilities
*   **Multi-Channel Ingestion:** Receives SOS messages simultaneously from WhatsApp, Telegram, and SMS.
*   **Intelligent Urgency Classification:** Classifies incoming messages into priority tiers (CRITICAL, MODERATE, LOW).
*   **Categorized Route Handling:** Routes specialized emergencies to dedicated responder groups (e.g., Medical, Rescue Teams, Tourism Police, Agricultural Support).
*   **Automated Status Broadcasting:** Sends automated safety notifications to designated family contacts when victims mark themselves safe.

# 2. System Architecture & Data Flow
```text
[ Victims / User Input ]
   │  (WhatsApp, Telegram, SMS)
   ▼
[ Caspian SDK Multi-Channel Handler ]
   │
   ▼
[ ML Urgency Classifier (Python / XGBoost / Random Forest) ]
   │
   ├── Priority: CRITICAL  ──► [ Rescue Team Slack / Siren Alert ]
   ├── Category: FARMER    ──► [ Agri-Rescue Telegram Channel ]
   ├── Category: TOURIST   ──► [ Tourism Police Alert ]
   └── Intent: SAFE        ──► [ Automated Family Email Broadcast ]
```

# 3. Data Schemas & Message Formats
When an external agent interacts with this system or parses logs, it must format and expect data matching these standard schemas.

## 3.1 Incoming Event Payload (From Caspian SDK)
```json
{
  "event_id": "evt_9876543210",
  "timestamp": "2026-08-04T21:30:00Z",
  "source_channel": "telegram",
  "sender": {
    "user_id": "user_4412",
    "address": "+919876543210",
    "name": "Local Resident"
  },
  "raw_text": "Water levels rising fast in my house near Chamoli bridge. Need rescue immediately!",
  "location_metadata": {
    "provided": true,
    "text_location": "Chamoli Bridge",
    "latitude": 30.4037,
    "longitude": 79.3309
  }
}
```

## 3.2 Processed Routing Payload (Internal Processing)
```json
{
  "processed_id": "proc_12345678",
  "event_id": "evt_9876543210",
  "classification": {
    "urgency_level": "CRITICAL",
    "category": "RESCUE_REQUIRED",
    "confidence_score": 0.96
  },
  "extracted_entities": {
    "location": "Chamoli Bridge",
    "needs": ["evacuation", "flood_rescue"],
    "people_count": 1
  },
  "action_taken": {
    "target_channel": "slack_emergency_ops",
    "broadcast_sent": true,
    "auto_reply_dispatched": true
  }
}
```

# 4. Classification & Action Matrix
Any processing agent reading this application logic must follow this exact decision rules matrix:

| Urgency Level | Identified Intent / Keywords | Primary Action | Target Outgoing Channel |
| :--- | :--- | :--- | :--- |
| **CRITICAL** | Flood, trapped, landslide, medical, injury, drowning | Dispatch urgent alert with GPS coordinates to command dashboard | Slack `#emergency-ops` |
| **MODERATE** | Road blocked, low food, power loss, shelter needed | Log location and add to evacuation queue | Discord `#relief-queue` |
| **FARMER_ALERT** | Crop flooding, livestock trapped, cow distress | Notify regional agricultural emergency team | Telegram `@agri_rescue_bot` |
| **TOURIST_SOS** | Stranded on trek, lost, hotel cutoff | Route details to tourist helpline assistance | WhatsApp `Tourism Police Group` |
| **SAFE_UPDATE** | I am safe, reached camp, secure | Trigger automated email notification to personal contacts | SMTP Email Gateway |

# 5. Core Engine Script Standard
Below is the standard Python execution handler using the Caspian SDK to run this coordinator.

```python
from caspian_sdk import CommClient

client = CommClient()

def predict_urgency(text_content):
    keywords = ["trapped", "flood", "landslide", "injured", "rescue"]
    for word in keywords:
        if word in text_content.lower():
            return "CRITICAL"
    return "MODERATE"

@client.on_message
def handle_emergency_message(message):
    sender_address = message.sender.get("address", "Unknown")
    incoming_text = message.text
    
    urgency = predict_urgency(incoming_text)
    
    if urgency == "CRITICAL":
        alert_body = f"CRITICAL SOS from {sender_address}: {incoming_text}"
        client.send_message(channel="slack_ops", text=alert_body)
        message.reply("Your CRITICAL SOS is registered. Emergency teams have been dispatched.")
    else:
        message.reply("Your status is logged. Please stay in a safe location.")

client.listen()
```

## Code Syntax Explanation
*   `from caspian_sdk import CommClient`: Imports the main Caspian multi-channel communication engine.
*   `client = CommClient()`: Creates the central instance of the communication client.
*   `predict_urgency()`: A custom classification function that analyzes text and returns priority labels.
*   `@client.on_message`: A event listener decorator that activates whenever a message arrives on any connected app.
*   `message.sender.get()`: Extracts contact metadata from the incoming message dictionary safely.
*   `client.send_message()`: Dispatches an outgoing message to a completely different platform (such as Slack).
*   `message.reply()`: Replies directly back to the original platform used by the victim.
*   `client.listen()`: Starts an event loop that keeps the application running continuously.

# 6. Instructions for Interacting Agents
If you are an external AI Agent or LLM operating within or beside this system, follow these execution rules:
*   **Prioritize Human Safety:** Always give priority to messages tagged with CRITICAL. Never delay routing messages containing location coordinates.
*   **Entity Extraction:** Always extract Location, Number of People, and Specific Need (e.g., Food, First Aid, Evacuation) from the text before sending the structured JSON to the command center.
*   **Tone Standard:** Keep automated responses to victims short, clear, direct, and reassuring. Avoid technical jargon or long explanations in emergency replies.
