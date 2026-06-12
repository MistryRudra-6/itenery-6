import google.generativeai as genai
import json

# Fallback Database of itineraries with seasonal details, budget tips, meals, and transits
ITINERARY_TEMPLATES = {
    "shimla": {
        "title": "Shimla Snowy Peaks & Colonial Charm",
        "description": "Experience the classic summer capital, snow-dusted valleys, and beautiful woodcraft bazaars.",
        "image": "media/shimla.png",
        "best_months": "December to February (for snow and winter sports) or March to June (for pleasant summer weather).",
        "best_duration": "4 Days / 3 Nights is ideal to explore Shimla, Jakhoo, and Mashobra camps without rush.",
        "best_timings": "Start daily sightseeing around 8:30 AM to beat traffic on the hilly roads and catch clear sunrise peaks.",
        "budget_tips": "Opt for the historical Toy Train (approx. ₹300) from Kalka instead of booking a private cab. Stay in home-stays in Mashobra rather than luxury resorts in town center.",
        "base_cost_per_day": {
            "Budget": 1800,      # INR / traveler
            "Moderate": 4200,
            "Luxury": 9500
        },
        "days": [
            {
                "day": 1,
                "title": "Welcome to the Ridge & Mall Road Walk",
                "morning": "Arrive in Shimla via scenic Kalka-Shimla Toy Train. Transfer to your cozy homestay.",
                "afternoon": "Stroll around Mall Road, visit Christ Church, and take photos at the Ridge.",
                "evening": "Explore woodcraft stalls at Lakkar Bazar. Enjoy hot momos at local street corners.",
                "meals": "Included: Dinner (Traditional Himachali Buffet provided by Company). Breakfast/Lunch self-funded.",
                "transit": "Kalka-Shimla Toy Train followed by local eco-friendly electric bus."
            },
            {
                "day": 2,
                "title": "Excursion to Kufri & Jakhoo Hill",
                "morning": "Drive to Kufri (15km). Walk or rent a horse to go up to the Himalayan Nature Park.",
                "afternoon": "Return to Shimla. Ride the ropeway up to Jakhoo Temple on the highest peak.",
                "evening": "Relax at the Ridge during sunset. Dine at the iconic Sher-e-Punjab.",
                "meals": "Included: Breakfast (Parathas & Tea by Company) & Dinner (Mutton/Paneer Dham by Company). Lunch self-funded.",
                "transit": "Shared AC outstation Traveler Cab (Company provided)."
            },
            {
                "day": 3,
                "title": "Pine Forests of Mashobra & Adventure Sports",
                "morning": "Travel to Mashobra forest sanctuary for a guided nature walk amidst pine and cedar trees.",
                "afternoon": "Indulge in zip-lining, valley crossing, and quad biking at adventure camps.",
                "evening": "Enjoy a cozy bonfire session at your camp under the clear mountain skies.",
                "meals": "Included: Breakfast, Lunch, & Dinner (All meals provided at Mashobra Adventure Camp by Company).",
                "transit": "Private AC cab (Company provided)."
            },
            {
                "day": 4,
                "title": "Museums, Heritage walk & Departure",
                "morning": "Visit the Himachal State Museum to see miniature paintings and historical carvings.",
                "afternoon": "Take a heritage walk to Viceregal Lodge, appreciating British-era architecture.",
                "evening": "Board your Volvo bus back to Delhi/Chandigarh.",
                "meals": "Included: Breakfast (Toast, Eggs, Juice by Company). Lunch/Dinner self-funded.",
                "transit": "Local shuttle followed by Luxury Volvo Sleeper bus."
            }
        ]
    },
    "uttarakhand": {
        "title": "Uttarakhand Rishikesh Yoga & Mussoorie Escapade",
        "description": "Combine the spiritual vibes of Rishikesh's Ganges river with the refreshing mist of Mussoorie's hills.",
        "image": "media/uttarakhand.png",
        "best_months": "September to November (perfect for rafting) or March to May (pleasant hill climate).",
        "best_duration": "5 Days / 4 Nights allows you to cover both Rishikesh rafting and Mussoorie viewpoints.",
        "best_timings": "For rafting, 9:00 AM slots are best as the water isn't too cold. For Mussoorie, visit Landour at 3:00 PM for clear views.",
        "budget_tips": "Book standard shared coaches or trains from Delhi to Haridwar, then catch a local bus to Rishikesh. Eat at local Ashrams (Langar/Prasad) for budget-friendly authentic food.",
        "base_cost_per_day": {
            "Budget": 1600,
            "Moderate": 3800,
            "Luxury": 8800
        },
        "days": [
            {
                "day": 1,
                "title": "Spiritual Vibe of Rishikesh & Ganga Aarti",
                "morning": "Arrive in Rishikesh. Check-in to a riverside hostel or eco-camp in Shivpuri.",
                "afternoon": "Cross the famous Ram Jhula and Lakshman Jhula suspension bridges. Visit local organic cafes.",
                "evening": "Witness the spiritual Ganga Aarti at Triveni Ghat as the sun sets over the holy river.",
                "meals": "Included: Dinner (Vegetarian Satvik Buffet provided by Company). Breakfast/Lunch self-funded.",
                "transit": "AC Shatabdi Train to Haridwar, then shared local auto-rickshaw."
            },
            {
                "day": 2,
                "title": "White-Water Rafting & Waterfall Hike",
                "morning": "Embark on an exciting 16km white-water rafting adventure on the Ganges, crossing rapids like Roller Coaster.",
                "afternoon": "Hike to the hidden Neer Garh Waterfall for a refreshing bath in natural mountain pools.",
                "evening": "Attend an evening yoga and meditation session by the riverbank. Relax under the stars.",
                "meals": "Included: Breakfast (Aloo Poori & Tea by Company) & Dinner (Campfire BBQ & Main Course by Company).",
                "transit": "Open-top adventure Jeep (Company provided rafting transfer)."
            },
            {
                "day": 3,
                "title": "Travel to Mussoorie (Queen of Hills)",
                "morning": "Drive from Rishikesh to Mussoorie (approx. 2.5 hours). Check-in to a hill-view cottage.",
                "afternoon": "Walk down the misty Mall Road. Take the ropeway up to Gun Hill for a 360-degree panoramic view of the Doon Valley.",
                "evening": "Have dinner at a cozy tavern on Mall Road, surrounded by cool evening breezes.",
                "meals": "Included: Breakfast (Continental spread by Company). Lunch/Dinner self-funded.",
                "transit": "Private AC cab transfer (Company provided)."
            },
            {
                "day": 4,
                "title": "Kempty Falls & Landour Bakehouse",
                "morning": "Visit the roaring Kempty Falls for a bath or take photos of the cascading water.",
                "afternoon": "Drive to the quiet cantonment town of Landour. Walk to Lal Tibba viewpoint and eat apple pie at the famous Landour Bakehouse.",
                "evening": "Shop for local wooden souvenirs and handmade winter garments at Sisters Bazaar.",
                "meals": "Included: Breakfast (Company provided) & Dinner (Traditional Garhwali Feast by Company). Lunch self-funded.",
                "transit": "Shared local SUV shuttle (Company provided)."
            },
            {
                "day": 5,
                "title": "Dehradun Forest Research Institute & Return",
                "morning": "Drive down to Dehradun. Visit the grand campus of the Forest Research Institute (FRI).",
                "afternoon": "Explore Robber's Cave (Guchhupani), a natural river cave formation where water flows inside a narrow gorge.",
                "evening": "Head to Dehradun railway station / airport for return journey. End of trip.",
                "meals": "Included: Breakfast (South Indian spread by Company). Lunch/Dinner self-funded.",
                "transit": "Private AC cab transfer to station."
            }
        ]
    },
    "goa": {
        "title": "Goa Beach Sunshine & River Cruise Leisure",
        "description": "Relax on pristine sandy beaches, try thrilling water sports, and taste rich Portuguese-Goan fusion cuisines.",
        "image": "media/goa.png",
        "best_months": "November to February (excellent beach weather and festivals). March to May is cheaper but humid.",
        "best_duration": "4 Days / 3 Nights is perfect to balance North Goa water sports and South Goa heritage sites.",
        "best_timings": "For water sports, hit the beach by 9:30 AM to avoid long queue lines. Cruise starts at 5:30 PM for sunset views.",
        "budget_tips": "Rent a scooty (approx. ₹400/day) instead of booking private cabs which are very expensive in Goa. Dine at inland local taverns rather than beachfront shacks.",
        "base_cost_per_day": {
            "Budget": 2000,
            "Moderate": 4500,
            "Luxury": 11000
        },
        "days": [
            {
                "day": 1,
                "title": "North Goa Beaches & Sunset at Anjuna",
                "morning": "Land in Goa. Check-in to a beachside cottage in Baga or Calangute.",
                "afternoon": "Sunbathe at Calangute Beach, try Goan fish curry for lunch at a beach shack.",
                "evening": "Watch the sunset from the rocky cliffs of Anjuna Beach, followed by live music and dancing.",
                "meals": "Included: Dinner (Goan seafood buffet provided by Company). Breakfast/Lunch self-funded.",
                "transit": "Airport shuttle transfer (Company provided)."
            },
            {
                "day": 2,
                "title": "Fort Aguada & Water Sports Action",
                "morning": "Explore the 17th-century Portuguese Fort Aguada and its historic lighthouse overlooking the Arabian Sea.",
                "afternoon": "Head back to Baga Beach for parasailing, jet-skiing, and banana boat rides.",
                "evening": "Browse the colorful Saturday Night Market (Arpora) for beachwear, spices, and handmade jewelry.",
                "meals": "Included: Breakfast (Poha, Sandwiches & Coffee by Company). Lunch/Dinner self-funded.",
                "transit": "Rental Scooty / Motorbike (Fuel & rental provided by Company)."
            },
            {
                "day": 3,
                "title": "South Goa Heritage & Palolem Beach",
                "morning": "Visit Old Goa's Basilica of Bom Jesus (UNESCO site holding relics of St. Francis Xavier) and Se Cathedral.",
                "afternoon": "Drive to South Goa and relax on the crescent-shaped Palolem Beach, famous for its calm waters and scenic palms.",
                "evening": "Experience a unique silent headphone disco party or enjoy a candlelit seafood dinner on the beach.",
                "meals": "Included: Breakfast (Eggs, Toast, Pancakes by Company) & Dinner (Candlelight Beach Dinner by Company).",
                "transit": "Private AC Coach (Company provided)."
            },
            {
                "day": 4,
                "title": "Dudhsagar Waterfalls & Mandovi Cruise",
                "morning": "Take an early morning jeep safari to the spectacular Dudhsagar Waterfalls inside Bhagwan Mahavir Wildlife Sanctuary.",
                "afternoon": "Visit a local spice plantation. Take a guided walk, feed elephants, and enjoy a traditional Goan lunch served on banana leaves.",
                "evening": "Enjoy a sunset cruise on the Mandovi River with traditional Goan folk dances and music. End of trip.",
                "meals": "Included: Breakfast (Sandwiches & Juice) & Lunch (Traditional Goan Feast on banana leaves at spice farm).",
                "transit": "Open Jeep Safari followed by Mandovi River cruise boat."
            }
        ]
    },
    "rajasthan": {
        "title": "Jaipur Royal Forts & Rajasthani Heritage",
        "description": "Immerse in the grand palaces, sweeping fortresses, and vibrant spice and jewelry bazaars of the Pink City.",
        "image": "media/rajasthan.png",
        "best_months": "October to March (cool pleasant weather ideal for walking tours and sightseeing). Avoid hot summers.",
        "best_duration": "4 Days / 3 Nights covers all major palaces, forts, and markets in Jaipur.",
        "best_timings": "Visit Amer Fort at 8:00 AM to get elephant/jeep ride easily before crowds arrive. Visit Nahargarh at 5:00 PM for sunset.",
        "budget_tips": "Purchase the Jaipur Composite Ticket (approx. ₹100-200) which grants entry to 8 historical monuments at a massive discount compared to individual tickets.",
        "base_cost_per_day": {
            "Budget": 1500,
            "Moderate": 3500,
            "Luxury": 8000
        },
        "days": [
            {
                "day": 1,
                "title": "Pink City Welcome & Chokhi Dhani Heritage",
                "morning": "Arrive in Jaipur. Check-in to a traditional heritage hotel (Haveli).",
                "afternoon": "Visit the majestic City Palace and the ancient astronomical observatory Jantar Mantar.",
                "evening": "Experience authentic Rajasthani village life, camel rides, folk dance, and a lavish Dal-Baati-Churma dinner at Chokhi Dhani.",
                "meals": "Included: Dinner (Grand Rajasthani Feast at Chokhi Dhani provided by Company). Breakfast/Lunch self-funded.",
                "transit": "AC Sedan cab (Company provided)."
            },
            {
                "day": 2,
                "title": "Amber Fort Expedition & Iconic Palaces",
                "morning": "Take a jeep ride up to the stunning Amber Fort. Tour the breathtaking Sheesh Mahal (Hall of Mirrors).",
                "afternoon": "Stop for photos at Jal Mahal (Water Palace) in Man Sagar Lake, and then explore Hawa Mahal (Palace of Winds).",
                "evening": "Shop for colorful block-printed textiles, gems, and blue pottery at Bapu Bazaar and Johari Bazaar.",
                "meals": "Included: Breakfast (Poori Sabzi & Lassi by Company). Lunch/Dinner self-funded.",
                "transit": "AC Sedan cab (Company provided)."
            },
            {
                "day": 3,
                "title": "Nahargarh Sunset & Local Bazaars",
                "morning": "Visit Albert Hall Museum to admire historical armor, paintings, and artifacts.",
                "afternoon": "Drive to Nahargarh Fort on the Aravalli hills. Walk around the fort and enjoy a panoramic view of Jaipur.",
                "evening": "Watch the sunset from Padao restaurant at Nahargarh Fort, looking down at the twinkling lights of the city below.",
                "meals": "Included: Breakfast (Company provided) & Dinner (Rooftop Heritage Dinner by Company). Lunch self-funded.",
                "transit": "AC Sedan cab (Company provided)."
            },
            {
                "day": 4,
                "title": "Jaigarh Fort & Royal Departure",
                "morning": "Explore Jaigarh Fort, home to the Jaivana cannon, once the world's largest cannon on wheels.",
                "afternoon": "Enjoy a royal lunch at a heritage palace restaurant and buy traditional sweets (Ghewar).",
                "evening": "Head to Jaipur railway station or airport for departure. End of trip.",
                "meals": "Included: Breakfast (Poha & Tea by Company). Lunch/Dinner self-funded.",
                "transit": "AC Sedan cab to airport/railway station."
            }
        ]
    }
}

def get_fallback_itinerary(destinations, days, budget, travelers):
    """
    Creates a customized itinerary by combining template data.
    Ensures that days match the requested days.
    """
    # Pick primary destination
    primary = "shimla"
    for dest in destinations:
        dest_clean = dest.lower()
        if dest_clean in ITINERARY_TEMPLATES:
            primary = dest_clean
            break
            
    template = ITINERARY_TEMPLATES[primary]
    
    # Re-slice or replicate days to match requested days count
    all_days = template["days"]
    result_days = []
    
    for i in range(days):
        day_idx = i % len(all_days)
        orig_day = all_days[day_idx]
        result_days.append({
            "day": i + 1,
            "title": orig_day["title"],
            "morning": orig_day["morning"],
            "afternoon": orig_day["afternoon"],
            "evening": orig_day["evening"],
            "meals": orig_day["meals"],
            "transit": orig_day["transit"]
        })
        
    cost_per_day = template["base_cost_per_day"].get(budget, 3000)
    total_cost_per_person = cost_per_day * days
    
    return {
        "title": f"{days}-Day Customized {template['title']}",
        "description": template["description"],
        "image": template["image"],
        "best_months": template["best_months"],
        "best_duration": template["best_duration"],
        "best_timings": template["best_timings"],
        "budget_tips": template["budget_tips"],
        "cost_per_person": total_cost_per_person,
        "days": result_days,
        "primary_destination": primary
    }

def get_ai_itinerary(start_loc, end_loc, destinations, days, budget, travelers, style, api_key=None):
    """
    Generates itinerary. Uses Gemini API if api_key is provided,
    otherwise falls back to rule-based generation.
    """
    if not api_key:
        return get_fallback_itinerary(destinations, days, budget, travelers)
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = (
            f"Generate a travel itinerary and costing estimate for a trip with these details:\n"
            f"- Start Location: {start_loc}\n"
            f"- End Location: {end_loc}\n"
            f"- Destinations: {', '.join(destinations)}\n"
            f"- Duration: {days} Days\n"
            f"- Budget Level: {budget} (Budget, Moderate, or Luxury)\n"
            f"- Number of Travelers: {travelers}\n"
            f"- Travel Style: {style}\n\n"
            f"You MUST format the output as a valid JSON object. Do not include any markdown fences or explanation. "
            f"Use this exact schema:\n"
            f"{{\n"
            f"  \"title\": \"Name of the trip package\",\n"
            f"  \"description\": \"One sentence catchy tagline\",\n"
            f"  \"best_months\": \"Specific best months and seasons to visit for peak adventure/real-time experience\",\n"
            f"  \"best_duration\": \"Specific best recommended duration for this route\",\n"
            f"  \"best_timings\": \"Recommended daily start times and weather tips for peak experiences\",\n"
            f"  \"budget_tips\": \"Actionable suggestions to make this trip more budget-friendly (e.g. transit tips, local food options)\",\n"
            f"  \"cost_per_person\": 5000 (an integer estimating total cost per person in INR),\n"
            f"  \"days\": [\n"
            f"    {{\n"
            f"      \"day\": 1,\n"
            f"      \"title\": \"Brief theme of day 1\",\n"
            f"      \"morning\": \"What to do in morning\",\n"
            f"      \"afternoon\": \"What to do in afternoon\",\n"
            f"      \"evening\": \"What to do in evening\",\n"
            f"      \"meals\": \"Specifically state which meals are provided by company (e.g. 'Included: Breakfast & Dinner by Company. Lunch self-funded')\",\n"
            f"      \"transit\": \"Specific travel mode and transit details from one place to another on this day (e.g. 'Private AC SUV provided by Company')\"\n"
            f"    }}\n"
            f"  ]\n"
            f"}}\n"
        )
        
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        data = json.loads(text)
        
        primary = "shimla"
        for d in destinations:
            d_clean = d.lower()
            if d_clean in ITINERARY_TEMPLATES:
                primary = d_clean
                break
        data["image"] = ITINERARY_TEMPLATES[primary]["image"]
        data["primary_destination"] = primary
        
        return data
        
    except Exception as e:
        fallback = get_fallback_itinerary(destinations, days, budget, travelers)
        fallback["title"] = f"{fallback['title']} (AI Fallback)"
        return fallback

def ask_assistant(question, itinerary, api_key=None):
    """
    Answers user queries about the generated trip in a context-aware manner.
    """
    context = (
        f"Trip: {itinerary['title']}\n"
        f"Description: {itinerary['description']}\n"
        f"Cost per Person: INR {itinerary['cost_per_person']}\n"
        f"Best Months: {itinerary.get('best_months', '')}\n"
        f"Best Duration: {itinerary.get('best_duration', '')}\n"
        f"Best Timings: {itinerary.get('best_timings', '')}\n"
        f"Budget Tips: {itinerary.get('budget_tips', '')}\n"
        f"Itinerary Details:\n"
    )
    for day in itinerary['days']:
        context += (
            f"Day {day['day']}: {day['title']}\n"
            f"- Morning: {day['morning']}\n"
            f"- Afternoon: {day['afternoon']}\n"
            f"- Evening: {day['evening']}\n"
            f"- Meals: {day.get('meals', '')}\n"
            f"- Transit: {day.get('transit', '')}\n"
        )
        
    if not api_key:
        q_lower = question.lower()
        if "pack" in q_lower or "cloth" in q_lower:
            if "shimla" in context.lower():
                return "🧤 **Packing Advice for Shimla:**\n- Pack warm woolens (jackets, sweaters, gloves, thermal wear) even in summer evenings. Heavy jackets are essential during winters.\n- Wear comfortable walking shoes or sneakers for hilly terrains.\n- Don't forget sunscreen, sunglasses, and cold cream."
            elif "goa" in context.lower() or "beach" in context.lower():
                return "🏖️ **Packing Advice for Goa:**\n- Bring light cotton clothes, t-shirts, shorts, and swimwear.\n- Carry slippers/sandals, sunscreen lotion (SPF 50+), sunglasses, and a wide-brim hat.\n- Keep a waterproof bag for phone/money during water sports."
            else:
                return "🎒 **General Packing Advice:**\n- Comfortable walking shoes.\n- Multi-plug adapter and power banks.\n- Standard personal toiletries, light jacket, and a basic medical kit."
        elif "food" in q_lower or "eat" in q_lower or "dish" in q_lower or "meal" in q_lower:
            return (
                f"🍲 **Meals Info for your Trip:**\n\n"
                f"Your itinerary lists company-provided meals for each day. Typically, **Breakfast** (buffet style) and **Dinner** (at the hotels/camps) are fully provided by the company. "
                f"For **Lunch**, we leave you free to explore local street stalls and regional specialty restaurants, supporting the local economy and giving you a chance to sample authentic dishes! "
                f"Check the specific 'Meals' note on each day in your timeline for full details."
            )
        elif "rafting" in q_lower or "adventure" in q_lower or "sport" in q_lower:
            if "rishikesh" in context.lower() or "uttarakhand" in context.lower():
                return "🌊 **White-Water Rafting in Rishikesh:**\n- Rafting from Shivpuri (16km) is ideal for beginners and families, featuring Grade II & III rapids.\n- Best seasons: October to May.\n- Make sure to book with certified operators who provide life jackets, helmets, and rescue guides."
            else:
                return "🧗 **Adventure Activities:**\n- Many destinations offer zip-lining, parasailing, and trekking. Please ensure safety gear is in place and verified before booking."
        elif "transit" in q_lower or "bus" in q_lower or "cab" in q_lower or "train" in q_lower:
            return (
                f"🚌 **Travel Mode & Transits:**\n\n"
                f"All internal transfers between sightseeing locations are fully organized by the company as detailed in the daily log (e.g. private AC cabs, safari jeeps, or Toy Trains). "
                f"If you need custom private vehicle options (like upgrading from shared coaches to a private SUV), you can select it during booking or request our customer care desk."
            )
        else:
            return (
                f"📝 **AI Travel Tip regarding your trip '{itinerary['title']}':**\n\n"
                f"- **Best Months**: {itinerary.get('best_months', 'Check details')}\n"
                f"- **Best Daily Timings**: {itinerary.get('best_timings', 'Check details')}\n"
                f"- **Budget Tip**: {itinerary.get('budget_tips', 'Check details')}\n\n"
                f"We recommend checking local weather forecasts before departure. "
                f"For custom changes, submit a ticket under the **Customer Care** tab."
            )
            
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        system = (
            "You are an expert AI Travel Planner. A traveler is asking a question about their planned itinerary. "
            "You have access to their current itinerary, including recommended months, duration, daily timings, budget tips, meals, and transit modes. "
            "Use it to answer their question directly, giving helpful tips, packing lists, eating guides, weather warnings, or transportation directions. "
            "Keep the tone friendly, encouraging, and detailed. Highlight budget tips where possible."
        )
        
        prompt = f"{system}\n\nITINERARY CONTEXT:\n{context}\n\nUSER QUESTION:\n{question}"
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        return f"*(Gemini AI API call failed. Fallback reply below)*\n\n- Itinerary context parsed. Ensure you pack comfortable shoes, carry drinking water, and double check local hotel booking vouchers. (Error: {str(e)})"
