import streamlit as st
from agents.graph_agent import graph
from memory.memory import chat_history, add_message, set_preference
from datetime import datetime, timedelta


def normalize_destination(label: str) -> str:
    """Convert UI destination labels like '🏙️ Mumbai' to plain city names."""
    cleaned = (label or "").strip()
    if not cleaned:
        return cleaned
    return cleaned.split(" ", 1)[1] if " " in cleaned else cleaned


def trip_duration_days(start_date, end_date) -> int:
    """Calculate trip duration safely with minimum of 1 day."""
    return max((end_date - start_date).days, 1)


def budget_amount(label: str) -> str:
    """Human-readable rupee range for budget tiers."""
    ranges = {
        "₹": "₹10,000-25,000",
        "₹₹": "₹25,000-75,000",
        "₹₹₹": "₹75,000+",
    }
    return ranges.get(label, "Custom")

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="AI India Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Outfit:wght@500;700&display=swap');

    html, body, [class*="css"]  {
        font-family: 'DM Sans', sans-serif;
    }

    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        letter-spacing: 0.2px;
    }

    .hero-wrap {
        border-radius: 20px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 1rem;
        background:
            radial-gradient(circle at 15% 15%, rgba(255, 210, 102, 0.35), transparent 35%),
            radial-gradient(circle at 85% 85%, rgba(0, 193, 212, 0.22), transparent 35%),
            linear-gradient(135deg, #0f4c5c 0%, #1a936f 52%, #88d498 100%);
        color: #ffffff;
        box-shadow: 0 12px 30px rgba(10, 56, 68, 0.24);
    }

    .hero-sub {
        opacity: 0.94;
        font-size: 0.98rem;
    }

    .stat-pill {
        border: 1px solid rgba(255, 255, 255, 0.34);
        border-radius: 12px;
        padding: 0.45rem 0.65rem;
        display: inline-block;
        margin-right: 0.5rem;
        font-weight: 500;
        margin-top: 0.45rem;
    }

    .dest-card {
        border: 1px solid #dbe4ea;
        border-radius: 14px;
        padding: 0.9rem;
        background: linear-gradient(180deg, #ffffff 0%, #f7fbfc 100%);
        box-shadow: 0 4px 14px rgba(15, 76, 92, 0.08);
        min-height: 180px;
    }

    .dest-country {
        color: #0f4c5c;
        font-weight: 700;
    }

    .dest-meta {
        color: #1f2d3d;
        font-size: 0.93rem;
    }

    .section-tag {
        display: inline-block;
        border-radius: 999px;
        padding: 0.2rem 0.6rem;
        border: 1px solid #b7dce5;
        color: #0f4c5c;
        background: #eef8fb;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.45rem;
    }

    @media (max-width: 768px) {
        .hero-wrap {
            padding: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "trips" not in st.session_state:
    st.session_state.trips = []
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_trip" not in st.session_state:
    st.session_state.current_trip = None

# Popular destinations
POPULAR_DESTINATIONS = {
    "🏛️ Hyderabad": {"location": "Telangana", "vibe": "Heritage, Food", "budget": "₹₹"},
    "🏙️ Mumbai": {"location": "Maharashtra", "vibe": "Urban, Coastal", "budget": "₹₹"},
    "🌇 Bengaluru": {"location": "Karnataka", "vibe": "Modern, Cafes", "budget": "₹₹"},
    "🏖️ Goa": {"location": "Goa", "vibe": "Beaches, Nightlife", "budget": "₹₹"},
    "🕌 Delhi": {"location": "Delhi NCR", "vibe": "Historic, Street Food", "budget": "₹₹"},
    "💗 Jaipur": {"location": "Rajasthan", "vibe": "Culture, Palaces", "budget": "₹₹"},
    "🚣 Alleppey": {"location": "Kerala", "vibe": "Nature, Backwaters", "budget": "₹₹"},
    "🏔️ Manali": {"location": "Himachal Pradesh", "vibe": "Mountains, Adventure", "budget": "₹₹"},
    "🌲 Ooty": {"location": "Tamil Nadu", "vibe": "Hills, Tea Estates", "budget": "₹₹"},
    "⛰️ Kodaikanal": {"location": "Tamil Nadu", "vibe": "Lakes, Misty Hills", "budget": "₹₹"},
    "🌄 Araku Valley": {"location": "Andhra Pradesh", "vibe": "Valley, Coffee, Nature", "budget": "₹"},
    "⛵ Udaipur": {"location": "Rajasthan", "vibe": "Lakes, Royal Heritage", "budget": "₹₹"},
    "🏞️ Coorg": {"location": "Karnataka", "vibe": "Coffee, Green Hills", "budget": "₹₹"},
    "🌊 Pondicherry": {"location": "Tamil Nadu", "vibe": "Beach, French Quarters", "budget": "₹₹"},
    "🛕 Varanasi": {"location": "Uttar Pradesh", "vibe": "Spiritual, Ghats", "budget": "₹₹"},
    "❄️ Gulmarg": {"location": "Jammu & Kashmir", "vibe": "Snow, Gondola, Scenic", "budget": "₹₹"},
    "🍃 Munnar": {"location": "Kerala", "vibe": "Tea Gardens, Hills", "budget": "₹₹"},
    "🧘 Rishikesh": {"location": "Uttarakhand", "vibe": "Yoga, River Rafting", "budget": "₹"},
}

STATE_OPTIONS = sorted({info["location"] for info in POPULAR_DESTINATIONS.values()})
CITY_OPTIONS = [normalize_destination(name) for name in POPULAR_DESTINATIONS.keys()]

# Travel preferences
TRAVEL_STYLES = ["Adventure", "Relaxation", "Culture", "Food", "Budget", "Luxury"]
TRIP_DURATIONS = ["Weekend (2-3 days)", "Short (4-7 days)", "Standard (1-2 weeks)", "Extended (2+ weeks)"]
BUDGET_RANGES = ["Budget (₹ under 25,000)", "Mid-range (₹25,000-75,000)", "Luxury (₹75,000+)"]

# Sidebar
with st.sidebar:
    st.title("Trip Control Center")
    st.caption("Use this panel to filter Explore and prefill your planner instantly.")
    st.markdown("---")

    st.subheader("🎛️ Explore Controls")
    selected_states = st.multiselect(
        "Filter by State/Region",
        STATE_OPTIONS,
        key="filter_states",
        placeholder="All states"
    )

    st.markdown("---")

    st.subheader("⚡ Quick Planner")
    quick_city = st.selectbox("Set destination", CITY_OPTIONS, key="quick_city")
    default_travelers = st.number_input(
        "Default travelers",
        min_value=1,
        max_value=20,
        value=1,
        key="default_travelers",
    )
    default_style = st.selectbox("Default style", TRAVEL_STYLES, key="default_style")
    if st.button("Use in Plan Trip", use_container_width=True):
        st.session_state.current_trip = quick_city
        st.success(f"Planner prefilled with {quick_city}")

    st.markdown("---")
    
    # Planner defaults
    with st.expander("✨ Planner Defaults", expanded=True):
        st.caption("These defaults help AI generate plans in your preferred style.")
        travel_style = st.multiselect("Preferred Travel Style", TRAVEL_STYLES, max_selections=2, key="pref_style")
        budget_pref = st.selectbox("Preferred Budget", BUDGET_RANGES, key="pref_budget")

        if travel_style:
            st.success("Defaults saved")
        set_preference("budget", budget_pref.split("(")[0].strip().lower())
    
    st.markdown("---")
    
    # Trip Statistics
    if st.session_state.trips:
        st.subheader("📊 Your Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Trips Planned", len(st.session_state.trips))
        with col2:
            total_days = sum(t.get("duration_days", 0) for t in st.session_state.trips)
            st.metric("Total Days", total_days)
    
    st.markdown("---")
    
    # Actions
    if st.button("🗑️ Clear History"):
        st.session_state.messages = []
        chat_history.clear()
        st.success("Chat cleared!")

# Main Navigation Tabs
st.markdown(
    """
    <div style="text-align: center; margin-bottom: 2rem; padding: 1.5rem 0;">
        <h1 style="font-size: 2.8rem; font-weight: 800; background: linear-gradient(135deg, #0f4c5c 0%, #1a936f 50%, #88d498 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin: 0 0 0.5rem 0; font-family: 'Outfit', sans-serif; letter-spacing: -0.5px;">✈️ AI India Travel Planner</h1>
        <p style="font-size: 1.1rem; color: #0f4c5c; margin: 0; font-weight: 500;">Discover India's Best Destinations • Plan Perfect Trips • Book Hotels with AI</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-wrap">
        <h2 style="margin:0;">Plan Better Trips Across India</h2>
        <p class="hero-sub">Build itineraries, discover Indian cities, and chat with your AI travel assistant in one workflow.</p>
        <span class="stat-pill">Real itinerary generation</span>
        <span class="stat-pill">Hotel recommendations</span>
        <span class="stat-pill">Trip memory</span>
    </div>
    """,
    unsafe_allow_html=True,
)

hero_col1, hero_col2, hero_col3 = st.columns(3)
with hero_col1:
    st.metric("Destinations", len(POPULAR_DESTINATIONS))
with hero_col2:
    st.metric("Saved Trips", len(st.session_state.trips))
with hero_col3:
    st.metric("States Covered", len(STATE_OPTIONS))

tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Explore", "🎯 Plan Trip", "💬 AI Chat", "📋 My Trips"])

# ====================== TAB 1: EXPLORE ======================
with tab1:
    st.header("Explore Destinations")
    st.caption("Pick a destination starter, then switch to Plan Trip for a full itinerary.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        search_dest = st.text_input("🔍 Search destinations...", placeholder="Hyderabad, Mumbai, Goa...")
    with col2:
        sort_by = st.selectbox("Sort by", ["Popular", "Budget", "Trending"])
    
    st.subheader("Popular Destinations")

    normalized_items = [
        (dest, info, normalize_destination(dest))
        for dest, info in POPULAR_DESTINATIONS.items()
    ]

    if selected_states:
        normalized_items = [
            item for item in normalized_items
            if item[1]["location"] in selected_states
        ]

    if search_dest:
        search_lower = search_dest.lower().strip()
        normalized_items = [
            item for item in normalized_items
            if search_lower in item[2].lower() or search_lower in item[1]["location"].lower()
        ]

    if sort_by == "Budget":
        normalized_items.sort(key=lambda x: len(x[1]["budget"]))
    elif sort_by == "Trending":
        normalized_items.sort(key=lambda x: x[2])
    
    if not normalized_items:
        st.info("No destinations matched your search. Try another Indian city.")
    else:
        # Display destinations in grid
        cols = st.columns(4)
        for idx, (dest, info, plain_city) in enumerate(normalized_items):
            with cols[idx % 4]:
                st.markdown(
                    f"""
                    <div class="dest-card">
                        <h4 style="margin-bottom:0.35rem;">{dest}</h4>
                        <div class="dest-country">📍 {plain_city}, {info['location']}</div>
                        <div class="dest-meta" style="margin-top:0.4rem;">{info['vibe']}</div>
                        <div class="dest-meta" style="margin-top:0.3rem;">Budget: {info['budget']} ({budget_amount(info['budget'])})</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("Explore", key=f"explore_{idx}", use_container_width=True):
                    st.session_state.current_trip = plain_city
                    st.success(f"Selected {plain_city}! Go to Plan Trip tab →")

# ====================== TAB 2: PLAN TRIP ======================
with tab2:
    st.header("Plan Your Trip")
    st.markdown('<span class="section-tag">Trip Builder</span>', unsafe_allow_html=True)
    
    with st.form("trip_planner", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            destination = st.text_input("🗺️ Destination", 
                                       value=st.session_state.current_trip or "",
                                       placeholder="Where do you want to go?")
            start_date = st.date_input("📅 Start Date", value=datetime.now().date())
        
        with col2:
            duration = st.selectbox("⏱️ Duration", TRIP_DURATIONS)
            end_date = st.date_input("📅 End Date", value=(datetime.now() + timedelta(days=5)).date())
        
        col3, col4 = st.columns(2)
        with col3:
            style = st.multiselect(
                "🎯 Travel Style",
                TRAVEL_STYLES,
                default=[st.session_state.get("default_style", "Culture")],
                max_selections=2,
            )
            budget = st.selectbox("💰 Budget", BUDGET_RANGES)
        
        with col4:
            travelers = st.number_input(
                "👥 Number of Travelers",
                min_value=1,
                max_value=20,
                value=int(st.session_state.get("default_travelers", 1)),
            )
            activities = st.multiselect("🎪 Activities", 
                                       ["Sightseeing", "Dining", "Adventure", "Shopping", "Museums", "Nightlife"])
        
        submitted = st.form_submit_button("✨ Generate Itinerary", use_container_width=True, type="primary")
        
        if submitted and not destination.strip():
            st.warning("Please enter a destination.")
        elif submitted and end_date <= start_date:
            st.warning("End date must be after start date.")
        elif submitted and destination:
            destination_clean = normalize_destination(destination)
            # Create trip request
            trip_request = f"Plan a {duration.split('(')[1].split(')')[0]} trip to {destination_clean} "
            trip_request += f"for {travelers} traveler(s) with {style[0] if style else 'balanced'} travel style. "
            trip_request += f"Budget: {budget}. "
            trip_request += f"Interests: {', '.join(activities) if activities else 'general tourism'}."
            
            # Get AI response
            with st.spinner("Creating your itinerary... ✈️"):
                try:
                    result = graph.invoke({"input": trip_request})
                    response = result["output"]
                    
                    # Store trip
                    trip = {
                        "destination": destination_clean,
                        "start_date": str(start_date),
                        "end_date": str(end_date),
                        "duration_days": trip_duration_days(start_date, end_date),
                        "travelers": travelers,
                        "budget": budget,
                        "style": style,
                        "activities": activities,
                        "itinerary": response,
                        "created_at": datetime.now().isoformat()
                    }
                    st.session_state.trips.append(trip)
                    
                    # Display itinerary
                    st.markdown("### 🎯 Your Itinerary")
                    st.markdown(response)
                    
                    # Trip summary cards
                    st.markdown("---")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("📍 Destination", destination_clean)
                    with col2:
                        days = trip_duration_days(start_date, end_date)
                        st.metric("⏰ Duration", f"{days} days")
                    with col3:
                        st.metric("👥 Travelers", travelers)
                    with col4:
                        st.metric("💰 Budget", budget.split('(')[0].strip())
                    
                    st.success(f"✅ Trip saved! View it in 'My Trips'")
                    
                except Exception as e:
                    st.error(f"Error generating itinerary: {str(e)}")

# ====================== TAB 3: AI CHAT ======================
with tab3:
    st.header("Chat with AI Travel Assistant")
    st.markdown('<span class="section-tag">Conversational Planning</span>', unsafe_allow_html=True)
    
    # Chat interface
    st.markdown("**Quick tips:**")
    st.caption("• 'Find budget hotels in Hyderabad'")
    st.caption("• 'What's best food in Mumbai?'")
    st.caption("• 'Plan 3-day Goa itinerary'")
    st.caption("• 'Best time to visit Manali?'")
    
    st.markdown("---")

    # Keep replies in an upper scrollable container and input at the bottom.
    chat_container = st.container(height=460, border=True)
    with chat_container:
        if not st.session_state.messages:
            st.caption("Start by asking about hotels, food, budget, or day-wise plans.")
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # Chat input should stay below the message container.
    user_input = st.chat_input("Ask anything about travel...", key="chat_input")

    if user_input:
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        add_message("user", user_input)

        with st.spinner("Thinking... 🤔"):
            try:
                result = graph.invoke({"input": user_input})
                response = result["output"]
            except Exception as e:
                response = f"I hit an error while planning your trip: {str(e)}"

        st.session_state.messages.append({
            "role": "assistant",
            "content": response or "Error processing request"
        })
        add_message("assistant", response or "Error processing request")
        st.rerun()

# ====================== TAB 4: MY TRIPS ======================
with tab4:
    st.header("Your Trips")
    st.markdown('<span class="section-tag">Saved Plans</span>', unsafe_allow_html=True)
    
    if not st.session_state.trips:
        st.info("📭 No trips planned yet. Go to 'Plan Trip' to create your first adventure!")
    else:
        for idx, trip in enumerate(st.session_state.trips):
            with st.expander(f"🗺️ {trip['destination']} ({trip['start_date']} → {trip['end_date']})", expanded=False):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("📍 Location", trip['destination'])
                with col2:
                    st.metric("👥 Travelers", trip['travelers'])
                with col3:
                    st.metric("💰 Budget", trip['budget'].split('(')[0].strip())
                with col4:
                    st.metric("🎯 Style", trip['style'][0] if trip['style'] else "Mixed")
                
                st.markdown("**Activities:**")
                st.write(", ".join(trip['activities']) if trip['activities'] else "General sightseeing")
                
                st.markdown("**Itinerary:**")
                st.markdown(trip['itinerary'][:500] + "..." if len(trip['itinerary']) > 500 else trip['itinerary'])
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"📋 Full Details", key=f"details_{idx}"):
                        st.write(trip['itinerary'])
                with col2:
                    if st.button(f"🗑️ Delete", key=f"delete_{idx}"):
                        st.session_state.trips.pop(idx)
                        st.success("Trip deleted!")
                        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <small>✈️ AI India Travel Planner | Powered by LangGraph + Groq | 🇮🇳 Explore • 📋 Plan • 🗺️ Discover</small>
</div>
""", unsafe_allow_html=True)