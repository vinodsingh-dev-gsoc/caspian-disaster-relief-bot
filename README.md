# 🌍 Caspian Disaster Relief Coordinator

An AI-powered, omni-channel emergency routing system built on the **Caspian SDK**. 

When a natural disaster strikes, victims are often scattered across different social media apps (Telegram, Discord, WhatsApp) texting for help in different languages. This project acts as a single, unified Command Center. It listens across multiple channels simultaneously, uses an ML Brain to classify the urgency and extract GPS locations, and pushes beautiful, interactive UI cards directly to the Rescue Team's Slack Dashboard.

This project was built for the **Caspian AI Agent Hackathon**.

## ✨ Key Features
1. **Omni-Channel Routing (Single Handler):** Built on the `Caspian SDK`, this agent natively supports receiving inputs from Telegram while proactively routing alerts to Slack, satisfying the hackathon's multi-channel requirement seamlessly.
2. **Rich Actionable Dashboards:** Slack isn't just for text notifications. We utilized Caspian UI Blocks (`caspian_sdk.blocks`) to render rich, interactive UI Cards with structured data and dedicated action buttons (e.g. `[Acknowledge & Deploy Team]`), organizing the chaos for the human operator.
3. **Multi-Lingual NLP:** Integrated with `deep-translator`. If a farmer texts "Mera khet doob gaya hai" (Hindi), the Brain translates it instantly before classification.
4. **Graceful Handoffs (Human-in-the-Loop):** The Random Forest ML model checks its own mathematical confidence. If it drops below 30%, it refuses to guess and instead flags the message as `MANUAL_REVIEW`, allowing a human operator to take over via Slack.
5. **Dynamic GPS Mapping:** Automatically intercepts native Telegram location pins or uses `spaCy` to extract text locations (e.g. "Roorkee"), injecting a dynamic, clickable Google Maps URL directly into the Slack UI card.

## 🧠 ML Classification Categories
The Random Forest model is trained to automatically categorize incoming SOS messages into distinct action classes to prevent dashboard clutter:
- `CRITICAL_SOS`: Immediate life-threatening situations (e.g., trapped in a collapsed building).
- `FIRE_ALERT`: Major fires requiring immediate fire department dispatch (e.g., building on fire, forest fire).
- `MEDICAL_EMERGENCY`: Severe injuries or health crises requiring an ambulance (e.g., heart attack, broken spine).
- `SAFE_UPDATE`: Victims marking themselves as safe, closing the loop for their family.
- `MODERATE_ALERT`: Non-life-threatening requests (e.g., need food or blankets).
- `MANUAL_REVIEW`: Any message where the AI confidence drops below 30%, triggering human intervention.

## ⚙️ Architecture
*   **Caspian SDK:** Core message routing, universal handler, and rich UI blocks.
*   **scikit-learn:** Random Forest models trained on emergency data for Urgency & Category classification.
*   **Hybrid Routing Engine:** Combines probabilistic ML with a deterministic Rule-Based Safety Net for 100% accuracy on critical keywords.
*   **spaCy:** Entity extraction (NLP) for identifying geographic locations.

## 🚀 Setup Instructions

1. **Clone the repo and install dependencies:**
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

2. **Configure your Environment:**
   Create a `.env` file in the root directory and add your tokens:
   ```env
   CASPIAN_API_KEY=your_caspian_key_here
   TELEGRAM_BOT_TOKEN=your_telegram_token_here
   ```

3. **Train the Brain (Optional):**
   ```bash
   python ml_classifier.py
   ```

4. **Launch the Command Center:**
   ```bash
   python main.py
   ```

5. **Register the Dashboard:**
   Open Slack and click the OAuth link generated in the terminal. Once the bot is in your Slack workspace, type `register_ops` to lock Slack in as the Rescue Headquarters!

## 🔮 Future Roadmap
- **Two-Way Action Loops:** Finalize the Slack Webhooks to allow human operators to click the `[Acknowledge]` buttons in Slack and instantly beam a confirmation text back to the victim's Telegram.
- **Live Rescue Tracking:** Once a rescue team is deployed, automatically stream the live GPS coordinates of the incoming rescue vehicles directly to the victim's chat channel, giving them real-time peace of mind while they wait.

---
*Built with ❤️ for the Caspian AI Hackathon*
