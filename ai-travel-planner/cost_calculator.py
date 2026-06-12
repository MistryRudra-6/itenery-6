import plotly.express as px
import pandas as pd

def calculate_breakdown(cost_per_person, days, travelers, travel_mode, hotel_tier):
    """
    Computes a realistic travel cost breakdown in INR.
    """
    # Base budget scale
    # Cost per person from template represents general average cost per day
    base_subtotal = cost_per_person * travelers
    
    # 1. Accommodation calculations
    hotel_multipliers = {
        "Homestay / Hostel (Budget)": 0.7,
        "Standard Hotel (Moderate)": 1.2,
        "Premium Resort (Luxury)": 2.2
    }
    hotel_mult = hotel_multipliers.get(hotel_tier, 1.0)
    # Approx 35% of budget goes to lodging
    accommodation_cost = int(base_subtotal * 0.35 * hotel_mult)
    
    # 2. Transport calculations
    # Transits flat fees per traveler + daily local shuttle
    transit_fees = {
        "Train (Sleeper/3AC)": 1200,      # per person
        "Shared Outstation Cab": 3500,    # total shared cab
        "Flight (Economy)": 5500          # per person
    }
    
    if travel_mode == "Shared Outstation Cab":
        transport_base = transit_fees[travel_mode] # Shared flat cost
    else:
        transport_base = transit_fees.get(travel_mode, 1500) * travelers # Per person cost
        
    # Add daily local commute (approx 10% of base)
    local_commute = int(base_subtotal * 0.12)
    transport_cost = int(transport_base + local_commute)
    
    # 3. Food calculations (approx 25% of base)
    food_cost = int(base_subtotal * 0.25)
    
    # 4. Sightseeing & Activities (approx 20% of base)
    activities_cost = int(base_subtotal * 0.18)
    
    # Subtotal before emergency buffer
    subtotal = accommodation_cost + transport_cost + food_cost + activities_cost
    
    # 5. Emergency Buffer (approx 8% of subtotal)
    buffer_cost = int(subtotal * 0.08)
    
    total_cost = subtotal + buffer_cost
    
    return {
        "Accommodation": accommodation_cost,
        "Transport": transport_cost,
        "Food": food_cost,
        "Sightseeing & Activities": activities_cost,
        "Emergency Buffer": buffer_cost,
        "Total": total_cost,
        "Per Person": int(total_cost / travelers)
    }

def render_pie_chart(breakdown):
    """
    Generates a Plotly Pie Chart representing the budget distribution.
    """
    # Exclude Total and Per Person from chart
    chart_data = {k: v for k, v in breakdown.items() if k not in ["Total", "Per Person"]}
    
    df = pd.DataFrame(list(chart_data.items()), columns=["Category", "Amount (INR)"])
    
    fig = px.pie(
        df,
        names="Category",
        values="Amount (INR)",
        hole=0.4,
        color_discrete_sequence=["#e74c3c", "#f39c12", "#2ecc71", "#3498db", "#9b59b6"],
        title="Budget Allocation Breakdown"
    )
    
    fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    
    return fig
