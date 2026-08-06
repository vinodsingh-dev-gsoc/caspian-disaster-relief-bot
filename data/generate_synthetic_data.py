import csv
import random
import os

# Set seed for reproducibility
random.seed(42)

CLASSES = [
    ("CRITICAL", "RESCUE_REQUIRED"),
    ("MODERATE", "RELIEF_NEEDED"),
    ("SAFE_UPDATE", "FAMILY_UPDATE"),
    ("FIRE_ALERT", "FIRE_EMERGENCY"),
    ("MEDICAL_EMERGENCY", "MEDICAL_ASSISTANCE")
]

LOCATIONS = [
    "in Roorkee", "near the Ganga canal", "at V mart", "in Chamoli", 
    "at the bridge", "in the basement", "on the roof", "in Civil Lines",
    "near the highway", "in the village", "at the hospital", "in the valley",
    "at the hotel", "in the mountains", "at the campsite", "near the river"
]

TEMPLATES = {
    "CRITICAL": [
        "We are trapped {location} and the water is rising, 5 people with us!",
        "Building collapsed {location}, send rescue immediately.",
        "Stuck {location} with no way out, we are sinking.",
        "Drowning in flood water {location}, please save us.",
        "Landslide destroyed our home {location}, trapped under rubble.",
        "Need airlift immediately {location}, completely surrounded by flood.",
        "We are stranded on the roof {location}, please send a boat.",
        "Help! The water is up to our necks {location}, 3 people need help.",
        "Trapped in the home {location} due to flood, water filling up fast.",
        "Please rescue us {location}, we have many people trapped here."
    ],
    "MODERATE": [
        "We are safe {location} but we need drinking water.",
        "Stranded {location} and running out of food, send relief.",
        "I am stuck {location} while traveling, please help me.",
        "Can someone drop food packets {location}? We are hungry.",
        "I was traveling {location} and the road is blocked, we are stranded.",
        "Need relief supplies dropped {location} as roads are blocked.",
        "We need baby formula and clean water {location}.",
        "Trapped {location} but safe, just need provisions for 3 days.",
        "We are stuck {location} due to blocked roads, need help asap.",
        "We are okay {location} but urgently need basic medical supplies and food."
    ],
    "SAFE_UPDATE": [
        "Just checking in, my family is secure and okay.",
        "We have reached high ground {location}, everyone is safe.",
        "Marking myself as safe {location}.",
        "We are fine, the rescue team found us {location}.",
        "Please let my parents know I am safe {location}.",
        "Survived the flood {location}, we are all uninjured.",
        "We made it out of the rubble {location}, safe now.",
        "No longer need rescue {location}, we walked to safety.",
        "I am safe at the relief camp {location}.",
        "Update: My brother and I are alive and well {location}."
    ],

    "FIRE_ALERT": [
        "Massive fire broke out {location}, need fire trucks immediately!",
        "Building is on fire {location}, people are trapped inside.",
        "Trapped in the home {location} due to massive fire, please save us.",
        "Forest fire spreading rapidly near our homes {location}.",
        "House is on fire {location}, we are trapped inside.",
        "Electrical short circuit caused a massive blaze {location}.",
        "The roof is burning {location}, send firefighters now!",
        "Flames are out of control {location}, we cannot breathe and are trapped.",
        "Chemical fire {location}, toxic smoke, need emergency fire response.",
        "Due to fire we are trapped {location} please save us."
    ],
    "MEDICAL_EMERGENCY": [
        "Someone is having a heart attack {location}, need an ambulance now!",
        "Severe bleeding {location}, we need emergency medical assistance.",
        "Pregnant woman in labor {location}, please send an ambulance.",
        "Man fell and broke his spine {location}, critical medical emergency.",
        "Need medics {location}, someone is unconscious and not breathing.",
        "Multiple severe injuries {location} after the collapse, send ambulances.",
        "Child is choking {location}, need urgent medical help.",
        "Elderly patient having a stroke {location}, please hurry.",
        "Severe burns from the explosion {location}, require immediate medical evac.",
        "Asthma attack {location}, no inhaler, suffocating, send medics!"
    ]
}

def generate_dataset(num_rows=10000, output_file="data/emergency_dataset.csv"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["text", "urgency_level", "category"])
        
        # Distribute 10k rows evenly across the 7 categories
        rows_per_class = num_rows // len(CLASSES)
        
        for urgency, category in CLASSES:
            for _ in range(rows_per_class):
                template = random.choice(TEMPLATES[urgency])
                location = random.choice(LOCATIONS)
                
                # Sometime omit the location for variance
                if random.random() < 0.2:
                    location = ""
                
                text = template.format(location=location).replace(" ,", ",").replace(" .", ".").replace("  ", " ").strip()
                
                # Add minor random noise/mutations for robustness (lowercase, missing punctuation)
                if random.random() < 0.3:
                    text = text.lower()
                if random.random() < 0.2 and text[-1] in [".", "!"]:
                    text = text[:-1]
                
                writer.writerow([text, urgency, category])
                
    print(f"✅ Successfully generated {num_rows} accurate rows in {output_file}")

if __name__ == "__main__":
    generate_dataset()
