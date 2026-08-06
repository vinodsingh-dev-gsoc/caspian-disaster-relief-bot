from brain import process_emergency_message
import json

def test_brain():
    test_messages = [
        {"event": "evt_1", "text": "Water levels rising fast in my house near Chamoli bridge. Need rescue immediately!"},
        {"event": "evt_2", "text": "Crop flooding completely destroyed my field and cow is stuck"},
        {"event": "evt_3", "text": "Stranded on trek near Valley of Flowers, completely lost"},
        {"event": "evt_4", "text": "I am safe, reached camp securely"},
        {"event": "evt_5", "text": "Road is blocked by rocks, low food supplies"}
    ]

    print("=== Testing the ML Brain Engine ===\n")
    for msg in test_messages:
        print(f"INCOMING MESSAGE: '{msg['text']}'")
        try:
            payload = process_emergency_message(msg['event'], msg['text'])
            print("ROUTING PAYLOAD:")
            print(json.dumps(payload, indent=2))
        except Exception as e:
            print(f"Error processing: {e}")
        print("-" * 50)

if __name__ == "__main__":
    test_brain()
