# ✈️ SmartTravel — AI Travel Itinerary & Budget Planner

Welcome! This is an interactive, visually stunning **AI Travel Itinerary & Budget Planner** built entirely in **Python** using **Streamlit**. It provides budget-efficient tour generation, cost breakdowns, photo previews, calendar slots booking (capped at 16 people per day), multiple payment options, and a simulated customer care system.

---

## 🌟 Features

1. **🗺️ AI-Generated Itinerary**:
   - Generates detailed morning/afternoon/evening schedules based on start/end locations, destinations, days, and budget tier.
   - Powered by **Google Gemini API** (with a highly descriptive **rules-based fallback database** for popular destinations if no API key is provided).
2. **💰 Dynamic Cost Calculator**:
   - Calculates custom costing breakdowns for lodging, food, sightseeing, and transport.
   - Adjusts live when you switch transport (Train, Cab, Flight) or accommodation tiers (Hostels, Hotels, Resorts).
   - Generates interactive Plotly pie charts for budget allocations.
3. **📅 Slots-Aware Booking Calendar**:
   - Pick dates on a calendar.
   - Capped at **16 people per day**. Shows a green badge with available seats or a red fully booked badge if slots are full.
4. **💳 Trip Summary & Payment Portal**:
   - Displays a verification summary card of the chosen trip details.
   - Select multiple payment methods (UPI, Card, Net Banking, PayPal) and get a detailed booking ticket receipt.
5. **🗺️ Tour Menu Gallery**:
   - Explore beautiful visual cards with high-quality generated photos of Shimla, Uttarakhand, Goa, and Rajasthan.
   - Load pre-made itineraries into your planner with a single click.
6. **📞 Customer Care Hub**:
   - **Ticket Desk**: Submit inquiries to the SQLite database.
   - **Support Chatbot**: Ask cancellation, discount, and upgrade questions for instant answers.

---

## ⚙️ Setup & Installation

### Step 1: Open the Project
Open the `ai-travel-planner` folder in your code editor.

### Step 2: Install Python Packages
Open your terminal and install dependencies:
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
Start the local server:
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 🗄️ Database Seeds & Slot Testing
To test the calendar slot limits (max 16 people):
- Select **2026-07-20** (13 seats are pre-booked, leaving only 3 slots available).
- Select **2026-07-25** (16 seats are pre-booked, showing the 🔴 Fully Booked status and blocking checkouts).
- You can reset or clear the database logs at any time using the buttons in the sidebar console.
