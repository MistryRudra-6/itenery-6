import streamlit as st
import pandas as pd
import sqlite3
import os
from datetime import datetime, date

# Import helpers
import planner as pl
import cost_calculator as cc

# --- DB Helper Functions ---
DB_PATH = "travel_planner.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    # Bookings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trip_name TEXT,
            destinations TEXT,
            start_location TEXT,
            end_location TEXT,
            travel_date TEXT,
            num_people INTEGER,
            budget_tier TEXT,
            total_paid INTEGER,
            payment_method TEXT
        )
    """)
    # Queries / Tickets table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            subject TEXT,
            message TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    
    # Seed sample bookings to show slot limitation features
    cursor.execute("SELECT COUNT(*) FROM bookings")
    if cursor.fetchone()[0] == 0:
        # Seed 13 people on 2026-07-20 (leaving 3 slots available)
        cursor.execute("""
            INSERT INTO bookings (trip_name, destinations, start_location, end_location, travel_date, num_people, budget_tier, total_paid, payment_method)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ("Shimla Escape", "Shimla", "Delhi", "Delhi", "2026-07-20", 13, "Moderate", 54600, "UPI"))
        
        # Seed 16 people on 2026-07-25 (fully booked!)
        cursor.execute("""
            INSERT INTO bookings (trip_name, destinations, start_location, end_location, travel_date, num_people, budget_tier, total_paid, payment_method)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ("Uttarakhand Adventure", "Uttarakhand", "Delhi", "Delhi", "2026-07-25", 16, "Budget", 32000, "Credit Card"))
        
        conn.commit()
    conn.close()

def save_booking(trip_name, dests, start, end, t_date, num_people, budget, total_paid, pay_method):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO bookings (trip_name, destinations, start_location, end_location, travel_date, num_people, budget_tier, total_paid, payment_method)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (trip_name, dests, start, end, str(t_date), num_people, budget, total_paid, pay_method))
    conn.commit()
    conn.close()

def get_bookings_count(t_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(num_people) FROM bookings WHERE travel_date = ?", (str(t_date),))
    row = cursor.fetchone()
    count = row[0] if row[0] is not None else 0
    conn.close()
    return count

def save_query(name, email, phone, subject, message):
    conn = get_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO queries (name, email, phone, subject, message, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, email, phone, subject, message, timestamp))
    conn.commit()
    conn.close()

def get_all_queries():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM queries ORDER BY timestamp DESC", conn)
    conn.close()
    return df

# --- Initialize Application ---
init_db()

st.set_page_config(
    page_title="AI Travel Itinerary & Cost Planner",
    page_icon="✈️",
    layout="wide"
)

# Load Custom Stylesheet
styles_path = os.path.join(os.path.dirname(__file__), "styles.css")
if os.path.exists(styles_path):
    with open(styles_path, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize Session State Variables
if "active_itinerary" not in st.session_state:
    # Set default itinerary to Shimla on first launch
    st.session_state.active_itinerary = pl.get_fallback_itinerary(["Shimla"], 4, "Moderate", 2)
    st.session_state.active_inputs = {
        "start_location": "Delhi",
        "end_location": "Delhi",
        "destinations": ["Shimla"],
        "days": 4,
        "budget": "Moderate",
        "travelers": 2,
        "style": "Relaxation",
        "travel_mode": "Train (Sleeper/3AC)",
        "hotel_tier": "Standard Hotel (Moderate)"
    }

if "qa_history" not in st.session_state:
    st.session_state.qa_history = []

if "care_chat_history" not in st.session_state:
    st.session_state.care_chat_history = [
        {"role": "bot", "content": "Hello! I am your 24/7 Travel Care assistant. 🗺️\n\nAsk me about cancellations, group bookings, room upgrades, or customized travel plans!"}
    ]

# --- Sidebar API configs ---
with st.sidebar:
    st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
    st.markdown("<h2 style='color: #ff7a59; margin-bottom: 5px;'>✈️ SmartTravel</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #7f8c8d; font-size: 14px;'>Budget-Efficient AI Itineraries</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Read Gemini key from environment variables (secured backend)
    gemini_key = os.environ.get("GEMINI_API_KEY", "")
    
    st.markdown("### 📞 Quick Support")
    st.markdown("""
    - 📧 **support@smarttravel.com**
    - 📞 **+1800-245-TRAVEL**
    - ⏰ **Mon - Sat: 9 AM - 7 PM**
    """)
    st.markdown("---")
    if st.button("Reset Bookings DB", use_container_width=True):
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
        init_db()
        st.success("Database restored to sample settings!")
        st.rerun()

# --- Main App Header ---
st.markdown("""
<div class='disclaimer-banner' style='border-left: 5px solid #ff7a59; background-color: #fff2ef; color: #ff523b;'>
    <strong>🌟 Real-Time Experience Notice:</strong> Explore actual destination pictures, ideal seasons, cost-saving tips, and daily timings optimized for perfect budget trips.
</div>
""", unsafe_allow_html=True)

st.title("✈️ SmartTravel AI Itinerary & Budget Planner")
st.markdown("Plan, customize, cost, and book budget-efficient trips instantly powered by artificial intelligence.")

# Fetch data from DB
# Navigation tabs
tab_planner, tab_booking, tab_menu, tab_care = st.tabs([
    "🗺️ AI Planner & Q&A", 
    "📅 Checkout & Bookings", 
    "🗺️ Curated Destinations", 
    "📞 Customer Care & Contact"
])

# ================= TAB 1: AI PLANNER & Q&A =================
with tab_planner:
    col_input, col_itinerary = st.columns([1, 2])
    
    with col_input:
        st.markdown("### ⚙️ Trip Configurator")
        with st.form("planner_config_form"):
            start_loc = st.text_input("Starting Location", value=st.session_state.active_inputs["start_location"])
            end_loc = st.text_input("Ending Location", value=st.session_state.active_inputs["end_location"])
            
            dests = st.multiselect("Destinations", ["Shimla", "Uttarakhand", "Goa", "Rajasthan"], default=st.session_state.active_inputs["destinations"])
            
            days = st.slider("Trip Duration (Days)", min_value=1, max_value=10, value=st.session_state.active_inputs["days"])
            travelers = st.number_input("Number of Travelers", min_value=1, max_value=16, value=st.session_state.active_inputs["travelers"], step=1)
            
            budget = st.radio("Budget Level", ["Budget", "Moderate", "Luxury"], index=["Budget", "Moderate", "Luxury"].index(st.session_state.active_inputs["budget"]))
            style = st.selectbox("Travel Style", ["Relaxation", "Adventure", "Spiritual", "Nature", "Culture"], index=["Relaxation", "Adventure", "Spiritual", "Nature", "Culture"].index(st.session_state.active_inputs["style"]))
            
            submitted = st.form_submit_button("Generate AI Itinerary")
            
            if submitted:
                if not dests:
                    st.error("Please select at least one destination.")
                else:
                    with st.spinner("Generating custom budget itinerary..."):
                        iti = pl.get_ai_itinerary(start_loc, end_loc, dests, days, budget, travelers, style, gemini_key)
                        
                        st.session_state.active_itinerary = iti
                        st.session_state.active_inputs = {
                            "start_location": start_loc,
                            "end_location": end_loc,
                            "destinations": dests,
                            "days": days,
                            "budget": budget,
                            "travelers": travelers,
                            "style": style,
                            "travel_mode": "Train (Sleeper/3AC)" if budget == "Budget" else ("Shared Outstation Cab" if budget == "Moderate" else "Flight (Economy)"),
                            "hotel_tier": "Homestay / Hostel (Budget)" if budget == "Budget" else ("Standard Hotel (Moderate)" if budget == "Moderate" else "Premium Resort (Luxury)")
                        }
                        st.session_state.qa_history = []
                        st.success("Itinerary generated!")
                        st.rerun()
                        
    # Itinerary Detail Display
    with col_itinerary:
        iti = st.session_state.active_itinerary
        inputs = st.session_state.active_inputs
        
        st.markdown(f"<h2 class='animate-fade-in'>{iti['title']}</h2>", unsafe_allow_html=True)
        st.markdown(f"<p style='font-style: italic; color:#7f8c8d;'>{iti['description']}</p>", unsafe_allow_html=True)
        
        # Season, Duration, Timings, & Budgeting dashboard
        st.markdown(f"""
        <div style="background-color: #f7fafc; border-left: 4px solid #00a896; padding: 15px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 4px 10px rgba(0,0,0,0.02);">
            <p style="margin: 0 0 8px 0; font-size:14px;">☀️ <strong>Best Months to Visit (Peak Adventure)</strong>: {iti.get('best_months', 'N/A')}</p>
            <p style="margin: 0 0 8px 0; font-size:14px;">⏱️ <strong>Recommended Duration</strong>: {iti.get('best_duration', 'N/A')}</p>
            <p style="margin: 0 0 8px 0; font-size:14px;">⏰ <strong>Optimal Sightseeing Start Timings</strong>: {iti.get('best_timings', 'N/A')}</p>
            <p style="margin: 0; font-size:14px; color:#ff7a59;">💡 <strong>Money-Saving Tip (Highly Budgetful)</strong>: {iti.get('budget_tips', 'N/A')}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Display Photo
        photo_path = iti.get("image", "media/shimla.png")
        if os.path.exists(photo_path):
            st.image(photo_path, caption=f"Explore the beautiful landscapes of {', '.join(inputs['destinations'])}", use_container_width=True)
            
        # Cost Estimator configuration widgets
        st.markdown("### 💰 Budget & Cost Breakdown")
        
        c_col1, c_col2 = st.columns(2)
        with c_col1:
            sel_mode = st.selectbox(
                "Select Travel Mode", 
                ["Train (Sleeper/3AC)", "Shared Outstation Cab", "Flight (Economy)"],
                index=["Train (Sleeper/3AC)", "Shared Outstation Cab", "Flight (Economy)"].index(inputs.get("travel_mode", "Train (Sleeper/3AC)"))
            )
        with c_col2:
            sel_tier = st.selectbox(
                "Select Accommodation Tier",
                ["Homestay / Hostel (Budget)", "Standard Hotel (Moderate)", "Premium Resort (Luxury)"],
                index=["Homestay / Hostel (Budget)", "Standard Hotel (Moderate)", "Premium Resort (Luxury)"].index(inputs.get("hotel_tier", "Standard Hotel (Moderate)"))
            )
            
        if sel_mode != inputs.get("travel_mode") or sel_tier != inputs.get("hotel_tier"):
            st.session_state.active_inputs["travel_mode"] = sel_mode
            st.session_state.active_inputs["hotel_tier"] = sel_tier
            st.rerun()
            
        costs = cc.calculate_breakdown(iti["cost_per_person"], inputs["days"], inputs["travelers"], sel_mode, sel_tier)
        
        # Display Cost Summary cards
        card_col1, card_col2 = st.columns(2)
        with card_col1:
            st.metric("Estimated Total Cost (INR)", f"₹{costs['Total']:,}", f"For {inputs['travelers']} traveler(s)")
        with card_col2:
            st.metric("Cost Per Person (INR)", f"₹{costs['Per Person']:,}", f"{inputs['days']} Days Trip")
            
        # Cost pie chart breakdown
        with st.expander("📊 View Detailed Cost Allocation Chart"):
            fig = cc.render_pie_chart(costs)
            st.plotly_chart(fig, use_container_width=True)
            
        # Daily Itinerary timeline with Meals and internal Transits
        st.markdown("### 📅 Day-by-Day Schedule")
        
        st.markdown("<div class='timeline-container'>", unsafe_allow_html=True)
        for idx, day in enumerate(iti["days"]):
            st.markdown(f"""
            <div class="timeline-item animate-fade-in" style="animation-delay: {idx * 0.1}s;">
                <div class="timeline-badge">{day['day']}</div>
                <h4 style="margin-top:0; color:#ff7a59;">Day {day['day']}: {day['title']}</h4>
                <p>🌅 <strong>Morning</strong>: {day['morning']}</p>
                <p>☀️ <strong>Afternoon</strong>: {day['afternoon']}</p>
                <p>🌙 <strong>Evening</strong>: {day['evening']}</p>
                <div style="background-color: #f3faf9; padding: 10px 14px; border-radius: 8px; border: 1px solid #e1f3f1; margin-top: 12px; font-size: 13px; line-height: 1.5;">
                    🍱 <strong>Meals (Company Provided)</strong>: {day.get('meals', 'Provided: Breakfast & Dinner. Lunch self-funded')}<br>
                    🚌 <strong>Internal Transit Mode</strong>: {day.get('transit', 'Outstation Cab Transfer')}
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # --- Interactive Q&A Panel ---
        st.markdown("### 💬 Ask Questions about this Trip")
        st.markdown("Have questions about travel gear, weather, local foods, or packing tips? Ask our AI Travel Assistant!")
        
        # Render previous messages
        for chat in st.session_state.qa_history:
            if chat["role"] == "user":
                st.info(f"**You**: {chat['content']}")
            else:
                st.success(f"**AI Assistant**: {chat['content']}")
                
        with st.form("itinerary_qa_form", clear_on_submit=True):
            user_q = st.text_input("Ask a question about this trip:", placeholder="e.g. 'What clothes should I pack?' or 'Recommend local food items.'")
            submit_q = st.form_submit_button("Ask AI")
            
            if submit_q and user_q.strip():
                st.session_state.qa_history.append({"role": "user", "content": user_q})
                with st.spinner("AI is thinking..."):
                    reply = pl.ask_assistant(user_q, iti, gemini_key)
                st.session_state.qa_history.append({"role": "assistant", "content": reply})
                st.rerun()

# ================= TAB 2: CHECKOUT & BOOKINGS =================
with tab_booking:
    st.markdown("### 📅 Secure Trip Booking & Slots Availability")
    
    iti = st.session_state.active_itinerary
    inputs = st.session_state.active_inputs
    costs = cc.calculate_breakdown(iti["cost_per_person"], inputs["days"], inputs["travelers"], inputs["travel_mode"], inputs["hotel_tier"])
    
    col_book, col_receipt = st.columns([1, 1])
    
    with col_book:
        st.markdown("#### 1. Select Travel Date")
        travel_date = st.date_input("Choose Departure Date", value=date.today() + pd.Timedelta(days=15), min_value=date.today())
        
        booked_people = get_bookings_count(travel_date)
        remaining_slots = 16 - booked_people
        
        if remaining_slots <= 0:
            st.markdown(f"""
            <div class="booking-status-badge status-full">
                🔴 Fully Booked on {travel_date.strftime('%d %b %Y')} (16/16 seats taken)
            </div>
            """, unsafe_allow_html=True)
            allow_booking = False
        else:
            st.markdown(f"""
            <div class="booking-status-badge status-available">
                🟢 Available on {travel_date.strftime('%d %b %Y')} ({remaining_slots} slots remaining)
            </div>
            """, unsafe_allow_html=True)
            allow_booking = True
            
        book_travelers = st.number_input("Confirm Number of People", min_value=1, max_value=max(1, remaining_slots), value=min(inputs["travelers"], max(1, remaining_slots)), step=1)
        
        if book_travelers != inputs["travelers"]:
            costs = cc.calculate_breakdown(iti["cost_per_person"], inputs["days"], book_travelers, inputs["travel_mode"], inputs["hotel_tier"])
            
        st.markdown("#### 2. Review Selected Trip Package")
        primary_dest = iti.get("primary_destination", "shimla")
        
        st.markdown(f"""
        <div class="checkout-summary-card">
            <div class="checkout-summary-title">📝 Verification & Order Summary</div>
            <div style="display:flex; gap: 15px; align-items: center;">
                <div style="flex:1;">
                    <h4 style="margin:0; color:white;">{iti['title']}</h4>
                    <p style="margin:5px 0 0 0; font-size:14px; opacity:0.9;">
                        📍 <strong>Route</strong>: {inputs['start_location']} ➡️ {', '.join(inputs['destinations'])} ➡️ {inputs['end_location']}<br>
                        📅 <strong>Departure Date</strong>: {travel_date.strftime('%d %B %Y')}<br>
                        👥 <strong>Travelers count</strong>: {book_travelers} Person(s)<br>
                        💸 <strong>Budget Tier</strong>: {inputs['budget']} ({inputs['hotel_tier']})<br>
                        🚌 <strong>Transit Mode</strong>: {inputs['travel_mode']}
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### 3. Select Payment Option")
        pay_option = st.radio("Select Payment Gateway", ["UPI (GooglePay / PhonePe)", "Credit / Debit Card", "Net Banking", "PayPal"])
        
        with st.form("checkout_payment_form"):
            if pay_option == "UPI (GooglePay / PhonePe)":
                upi_id = st.text_input("UPI Address / Virtual Payment Address", placeholder="e.g. user@okaxis")
            elif pay_option == "Credit / Debit Card":
                card_num = st.text_input("Card Number", placeholder="XXXX XXXX XXXX XXXX")
                c_col1, c_col2 = st.columns(2)
                with c_col1:
                    card_expiry = st.text_input("Expiry Date", placeholder="MM/YY")
                with c_col2:
                    card_cvv = st.text_input("CVV", type="password", placeholder="XXX")
            elif pay_option == "Net Banking":
                bank_select = st.selectbox("Choose Bank", ["State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank", "Punjab National Bank"])
            elif pay_option == "PayPal":
                paypal_email = st.text_input("PayPal Email", placeholder="user@domain.com")
                
            st.markdown(f"### Total Payment: **₹{costs['Total']:,}**")
            
            book_button = st.form_submit_button("Securely Pay & Book Trip", disabled=not allow_booking)
            
            if book_button:
                if not allow_booking:
                    st.error("Booking failed. The selected date is fully booked.")
                else:
                    save_booking(
                        trip_name=iti["title"],
                        dests=", ".join(inputs["destinations"]),
                        start=inputs["start_location"],
                        end=inputs["end_location"],
                        t_date=travel_date,
                        num_people=book_travelers,
                        budget=inputs["budget"],
                        total_paid=costs["Total"],
                        pay_method=pay_option
                    )
                    st.session_state.booking_success = {
                        "trip_name": iti["title"],
                        "destinations": ", ".join(inputs["destinations"]),
                        "date": travel_date.strftime('%d %B %Y'),
                        "people": book_travelers,
                        "amount": costs["Total"],
                        "payment": pay_option,
                        "invoice_num": f"INV-{datetime.now().strftime('%Y%M%S')}"
                    }
                    st.success("Booking Completed Successfully!")
                    st.rerun()

    # Success Ticket Display
    with col_receipt:
        st.markdown("#### Receipt & Tickets")
        if "booking_success" in st.session_state:
            rec = st.session_state.booking_success
            st.markdown(f"""
            <div style="border: 2px dashed #00a896; padding: 25px; border-radius: 12px; background-color: #f7fdfc; animation: fadeInUp 0.4s ease;">
                <h3 style="color: #00a896; text-align: center; margin-top:0;">🎫 SmartTravel Booking Confirmation</h3>
                <p style="text-align: center; color: #7f8c8d; font-size:12px;">Invoice No: {rec['invoice_num']}</p>
                <hr style="border: 1px dashed #00a896;">
                <p><strong>Package Name</strong>: {rec['trip_name']}</p>
                <p><strong>Destinations</strong>: {rec['destinations']}</p>
                <p><strong>Travel Date</strong>: {rec['date']}</p>
                <p><strong>Number of People</strong>: {rec['people']} Ticket(s)</p>
                <p><strong>Payment Mode</strong>: {rec['payment']}</p>
                <h4 style="text-align: right; color:#1a3c40; font-size: 20px; margin-bottom: 0;">Total Paid: ₹{rec['amount']:,}</h4>
                <div style="background-color:#e6f4ea; border-radius: 4px; padding: 10px; color:#137333; font-weight:600; text-align:center; margin-top: 20px;">
                    ✅ Booking Active - Slots Locked!
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Book Another Trip"):
                del st.session_state.booking_success
                st.rerun()
        else:
            st.info("Complete checkout on the left panel to generate your tickets.")

# ================= TAB 3: CURATED DESTINATIONS MENU =================
with tab_menu:
    st.markdown("### 🗺️ Explore Curated Pre-made Itineraries")
    st.markdown("Choose from our pre-planned, budget-optimized trips to popular locations. Load them directly to customize or book.")
    
    m_col1, m_col2 = st.columns(2)
    
    for i, (key, value) in enumerate(pl.ITINERARY_TEMPLATES.items()):
        target_col = m_col1 if i % 2 == 0 else m_col2
        with target_col:
            st.markdown(f"""
            <div class="location-card">
                <div class="location-card-content">
                    <h3 style="margin: 0 0 10px 0; color: #ff7a59;">{value['title']}</h3>
                    <p style="color: #7f8c8d; font-size: 14px; margin-bottom: 15px;">{value['description']}</p>
                    <p>☀️ <strong>Best Season</strong>: {value['best_months']}<br>
                    ⏱️ <strong>Ideal Duration</strong>: {value['best_duration']}<br>
                    💰 <strong>Base Cost (Budget)</strong>: ₹{value['base_cost_per_day']['Budget']} / day</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            if os.path.exists(value["image"]):
                st.image(value["image"], use_container_width=True)
                
            if st.button(f"Load '{value['title']}'", key=f"btn_load_menu_{key}"):
                st.session_state.active_itinerary = pl.get_fallback_itinerary([key], 4, "Moderate", 2)
                st.session_state.active_inputs = {
                    "start_location": "Delhi",
                    "end_location": "Delhi",
                    "destinations": [key.title()],
                    "days": 4,
                    "budget": "Moderate",
                    "travelers": 2,
                    "style": "Relaxation",
                    "travel_mode": "Train (Sleeper/3AC)",
                    "hotel_tier": "Standard Hotel (Moderate)"
                }
                st.session_state.qa_history = []
                st.toast(f"Loaded {value['title']} into active planner!", icon="🗺️")
                st.rerun()
            st.markdown("---")

# ================= TAB 4: CUSTOMER CARE & CONTACT =================
with tab_care:
    col_queries, col_chat = st.columns([1, 1])
    
    with col_queries:
        st.markdown("### 📞 Contact Our Travel Desk")
        
        st.markdown("""
        <div class="contact-card" style="margin-bottom: 25px;">
            <h4 style="margin-top:0; color:#00a896;">SmartTravel HQ</h4>
            <p style="margin-bottom:5px;">📍 <strong>Address</strong>: 4th Floor, Peak View Complex, Mall Road, Shimla, HP, India</p>
            <p style="margin-bottom:5px;">📞 <strong>Hotline</strong>: +1800-245-TRAVEL (Toll Free)</p>
            <p style="margin-bottom:0;">📧 <strong>Email</strong>: support@smarttravel.com</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### Submit custom trip query ticket")
        with st.form("custom_ticket_form", clear_on_submit=True):
            q_name = st.text_input("Your Name")
            q_email = st.text_input("Your Email")
            q_phone = st.text_input("Your Phone Number")
            q_subject = st.text_input("Subject (e.g. Custom 15-day group itinerary)")
            q_msg = st.text_area("Your Requirements / Message")
            
            submit_ticket = st.form_submit_button("Submit Ticket")
            if submit_ticket:
                if not q_name.strip() or not q_email.strip() or not q_msg.strip():
                    st.error("Name, Email, and Message are required.")
                else:
                    save_query(q_name, q_email, q_phone, q_subject, q_msg)
                    st.success("Ticket submitted! Our agent will contact you within 24 hours.")
                    st.rerun()
                    
        with st.expander("📂 View Submitted Inquiries (Admin Console)"):
            queries_df = get_all_queries()
            if not queries_df.empty:
                st.dataframe(queries_df, use_container_width=True)
            else:
                st.info("No queries submitted yet.")

    with col_chat:
        st.markdown("### 🤖 Customer Care Assistant")
        st.markdown("Simulated 24/7 support bot regarding bookings, policies, and upgrades.")
        
        st.markdown("<div class='support-chat-container'>", unsafe_allow_html=True)
        for msg in st.session_state.care_chat_history:
            bubble_class = "user" if msg["role"] == "user" else "bot"
            st.markdown(f"""
            <div class="support-bubble {bubble_class}">
                {msg['content'].replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        with st.form("support_chat_input_form", clear_on_submit=True):
            care_query = st.text_input("Type support message:", placeholder="e.g. 'cancellation policy' or 'how to get a group discount'")
            submit_care = st.form_submit_button("Send")
            
            if submit_care and care_query.strip():
                st.session_state.care_chat_history.append({"role": "user", "content": care_query})
                
                q_low = care_query.lower()
                if "cancel" in q_low or "refund" in q_low:
                    ans = (
                        "📄 **Refund & Cancellation Guidelines:**\n\n"
                        "- **100% Refund**: Cancel 7 days or more prior to departure date.\n"
                        "- **50% Refund**: Cancel 3 to 6 days prior to departure date.\n"
                        "- **0% Refund**: Cancel within 48 hours of departure date."
                    )
                elif "discount" in q_low or "group" in q_low or "cheap" in q_low:
                    ans = (
                        "🏷️ **Group Booking Discounts:**\n\n"
                        "- Get a **10% discount** on base packages for groups of 8+ people.\n"
                        "- Get a **15% discount** on base packages for groups of 12+ people.\n"
                        "- Submit a custom ticket on the left panel to request customized quotes for larger corporate teams!"
                    )
                elif "upgrade" in q_low or "hotel" in q_low or "resort" in q_low:
                    ans = (
                        "🏨 **Hotel Upgrades:**\n\n"
                        "You can configure lodging tiers directly under the **AI Planner & Q&A** tab. Choose *'Premium Resort (Luxury)'* in the accommodation selector to upgrade your stay package."
                    )
                elif "transit" in q_low or "cab" in q_low or "flight" in q_low or "train" in q_low:
                    ans = (
                        "🚌 **Transport & Transits:**\n\n"
                        "We support outstation shared cabs, trains (sleeper/3AC), and economy flights. You can change your preferred travel mode in the cost parameters under the **AI Planner & Q&A** tab."
                    )
                else:
                    ans = (
                        "🤖 I have received your message. If you are experiencing booking issues, "
                        "please submit an inquiry ticket on the left pane, and our human agents will "
                        "call you immediately to resolve it! You can also contact us at +1800-245-TRAVEL."
                    )
                    
                st.session_state.care_chat_history.append({"role": "bot", "content": ans})
                st.rerun()
