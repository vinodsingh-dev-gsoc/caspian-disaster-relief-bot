import joblib
import spacy
import os
import uuid
import datetime
from deep_translator import GoogleTranslator
import concurrent.futures

# Attempt to load the model
MODEL_PATH = "models/urgency_model.pkl"
try:
    models = joblib.load(MODEL_PATH)
    urgency_model = models['urgency_model']
    category_model = models['category_model']
except FileNotFoundError:
    print(f"Warning: Model not found at {MODEL_PATH}. Please run ml_classifier.py first.")
    urgency_model = None
    category_model = None

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: spacy en_core_web_sm model not found. Run: python -m spacy download en_core_web_sm")
    nlp = None

def extract_entities(text):
    if nlp is None:
        return {"location": None, "needs": [], "people_count": 1}
    
    doc = nlp(text)
    locations = [ent.text for ent in doc.ents if ent.label_ in ['GPE', 'LOC', 'FAC']]
    
    lower_text = text.lower()
    local_hotspots = ["roorkee", "ganga canal", "v mart", "civil lines", "iit roorkee", "chamoli"]
    for hotspot in local_hotspots:
        if hotspot in lower_text and not any(hotspot in loc.lower() for loc in locations):
            locations.append(hotspot.title())
            
    needs = []
    lower_text = text.lower()
    if 'food' in lower_text: needs.append('food')
    if 'medical' in lower_text or 'injured' in lower_text: needs.append('medical')
    if 'rescue' in lower_text or 'evacuation' in lower_text: needs.append('evacuation')
    if 'shelter' in lower_text: needs.append('shelter')
    
    return {
        "location": locations[0] if locations else None,
        "needs": needs,
        "people_count": 1
    }

def process_emergency_message(event_id, text):
    """
    Takes raw text, runs ML classification and NLP extraction,
    and returns the structured Processed Routing Payload.
    """
    if urgency_model is None or category_model is None:
        raise RuntimeError("ML Models are not loaded!")
        
    try:
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(GoogleTranslator(source='auto', target='en').translate, text)
            english_text = future.result(timeout=3)
    except concurrent.futures.TimeoutError:
        print("[TRANSLATION ERROR] Google API Timeout! Falling back to original text.")
        english_text = text
    except Exception as e:
        print(f"[TRANSLATION ERROR] {e}")
        english_text = text

    urgency = urgency_model.predict([english_text])[0]
    urgency_prob = max(urgency_model.predict_proba([english_text])[0])
    
    category = category_model.predict([english_text])[0]
    
    if urgency_prob < 0.30:
        urgency = "MANUAL_REVIEW"
        
    # PERMANENT HACKATHON FIX: Rule-Based Safety Net
    # This overrides the ML model if it gets confused by stop words
    text_lower = english_text.lower()
    if any(word in text_lower for word in ["fire", "burn", "smoke"]):
        urgency = "FIRE_ALERT"
    elif any(word in text_lower for word in ["flood", "water", "drown", "sinking"]):
        urgency = "CRITICAL"
    elif any(word in text_lower for word in ["medical", "heart", "bleed", "ambulance"]):
        urgency = "MEDICAL_EMERGENCY"
    elif any(word in text_lower for word in ["safe", "okay", "fine"]) and "not" not in text_lower:
        urgency = "SAFE_UPDATE"
    
    entities = extract_entities(english_text)
    
    # 4. Determine Routing Action
    target_channel = "unknown"
    if urgency == "CRITICAL":
        target_channel = "slack_emergency_ops"
    elif urgency == "MODERATE":
        target_channel = "discord_relief_queue"
    elif urgency == "SAFE_UPDATE":
        target_channel = "smtp_email_gateway"
    elif urgency == "MANUAL_REVIEW":
        target_channel = "slack_emergency_ops"

    payload = {
        "processed_id": f"proc_{uuid.uuid4().hex[:8]}",
        "event_id": event_id,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "classification": {
            "urgency_level": urgency,
            "category": category,
            "confidence_score": round(float(urgency_prob), 2)
        },
        "extracted_entities": entities,
        "action_taken": {
            "target_channel": target_channel,
            "broadcast_sent": urgency == "SAFE_UPDATE",
            "auto_reply_dispatched": True
        }
    }
    
    return payload
