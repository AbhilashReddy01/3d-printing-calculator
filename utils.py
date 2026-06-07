import os
import json
import plotly.graph_objects as go

# File path for configurations
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

def load_config():
    """
    Loads configuration settings from a local config.json file.
    Falls back to defaults if file does not exist or fails to load.
    """
    default_config = {
        "filament_cost_per_kg": 1200.0,
        "electricity_tariff_per_kwh": 8.0,
        "printer_wattage_w": 300.0,
        "depreciation_cost_per_hour": 5.0,
        "failure_rate_pct": 10.0
    }
    
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                config = json.load(f)
                # Ensure all default keys exist in loaded config
                for key, val in default_config.items():
                    if key not in config:
                        config[key] = val
                return config
        except Exception:
            return default_config
    return default_config

def save_config(config):
    """
    Saves configuration settings to the config.json file.
    """
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=4)
        return True
    except Exception:
        return False

def calculate_raw_cost(weight_g, purge_weight_g, print_time_hours, config):
    """
    Calculates pure machine-level printing costs.
    """
    total_filament_g = weight_g + purge_weight_g
    
    # Cost calculations
    filament_cost = (total_filament_g / 1000.0) * config["filament_cost_per_kg"]
    
    power_kwh = (config["printer_wattage_w"] * print_time_hours) / 1000.0
    power_cost = power_kwh * config["electricity_tariff_per_kwh"]
    
    depreciation_cost = print_time_hours * config["depreciation_cost_per_hour"]
    
    base_cost = filament_cost + power_cost + depreciation_cost
    failure_buffer_cost = base_cost * (config["failure_rate_pct"] / 100.0)
    total_raw_cost = base_cost + failure_buffer_cost
    
    return {
        "total_filament_g": total_filament_g,
        "filament_cost": round(filament_cost, 2),
        "power_cost": round(power_cost, 2),
        "depreciation_cost": round(depreciation_cost, 2),
        "failure_buffer_cost": round(failure_buffer_cost, 2),
        "total_raw_cost": round(total_raw_cost, 2)
    }

def calculate_loaded_cost(raw_cost, labor_hours, labor_rate, packaging_cost, delivery_fee, margin_pct):
    """
    Calculates business cost and recommended selling price.
    """
    labor_cost = labor_hours * labor_rate
    loaded_cost = raw_cost + labor_cost + packaging_cost + delivery_fee
    recommended_price = loaded_cost * (1.0 + (margin_pct / 100.0))
    net_profit = recommended_price - loaded_cost
    
    return {
        "labor_cost": round(labor_cost, 2),
        "loaded_cost": round(loaded_cost, 2),
        "recommended_price": round(recommended_price, 2),
        "net_profit": round(net_profit, 2)
    }

def apply_custom_css():
    """
    Returns custom CSS code block to inject into Streamlit.
    Creates dark premium cards and electric lime highlight accents.
    """
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    /* Font style overrides */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Global sidebar modifications */
    section[data-testid="stSidebar"] {
        border-right: 1px solid #1E2530;
    }
    
    /* Sidebar Headers */
    section[data-testid="stSidebar"] h2 {
        color: #DEFF00 !important;
        font-weight: 700;
        font-size: 1.5rem;
        margin-bottom: 1rem;
    }
    
    /* Modern Dashboard Cards for Metric Displays */
    div[data-testid="stMetric"] {
        background-color: #13171D !important;
        border: 1px solid #1E2530 !important;
        border-top: 4px solid #DEFF00 !important;
        padding: 20px 25px !important;
        border-radius: 12px !important;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.4), 0 4px 6px -2px rgba(0, 0, 0, 0.2) !important;
        transition: transform 0.2s ease, border-color 0.2s ease !important;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #DEFF00 !important;
        box-shadow: 0 12px 20px -3px rgba(222, 255, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.3) !important;
    }
    div[data-testid="stMetricValue"] {
        color: #DEFF00 !important;
        font-size: 2.25rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
    }
    div[data-testid="stMetricLabel"] {
        color: #9CA3AF !important;
        font-size: 0.9rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 8px !important;
    }
    
    /* Custom vertical block containers styling for border=True elements */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid #1E2530 !important;
        background-color: #11151C !important;
        border-radius: 12px !important;
        padding: 24px !important;
        box-shadow: 0 8px 16px -4px rgba(0, 0, 0, 0.4) !important;
        margin-bottom: 20px !important;
    }
    
    /* Custom inputs styling (number boxes, selectors) */
    div[data-testid="stNumberInput"] input, div[data-testid="stTextInput"] input {
        background-color: #171B21 !important;
        color: #F3F4F6 !important;
        border: 1px solid #28323F !important;
        border-radius: 8px !important;
        font-family: 'Outfit', sans-serif !important;
        padding-top: 8px !important;
        padding-bottom: 8px !important;
    }
    div[data-testid="stNumberInput"] input:focus, div[data-testid="stTextInput"] input:focus {
        border-color: #DEFF00 !important;
        box-shadow: 0 0 10px rgba(222, 255, 0, 0.25) !important;
    }
    
    /* Style slider active color */
    div[data-testid="stSlider"] [data-values] {
        color: #DEFF00 !important;
    }
    
    /* Custom buttons style */
    div.stButton > button {
        background-color: #DEFF00 !important;
        color: #0C0F12 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 800 !important;
        font-size: 1rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        width: 100% !important;
        box-shadow: 0 4px 6px -1px rgba(222, 255, 0, 0.2) !important;
    }
    div.stButton > button:hover {
        background-color: #EFFF4D !important;
        box-shadow: 0 0 20px rgba(222, 255, 0, 0.6) !important;
        transform: translateY(-2px) !important;
    }
    div.stButton > button:active {
        transform: translateY(0px) !important;
    }
    
    /* Styled Subtitles and Dividers */
    .section-title {
        color: #F3F4F6;
        font-weight: 700;
        font-size: 1.35rem;
        margin-top: 0rem; /* Reset margin inside card wrappers */
        margin-bottom: 1rem;
        border-left: 4px solid #DEFF00;
        padding-left: 10px;
    }
    
    /* Table / Dataframe styling modifications */
    div[data-testid="stTable"] table {
        border-collapse: collapse;
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Streamlit Tab Custom styling (Electric Lime active state) */
    button[data-baseweb="tab"] {
        font-weight: 600 !important;
        color: #9CA3AF !important;
        font-size: 1.05rem !important;
        padding: 12px 24px !important;
        background-color: transparent !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #DEFF00 !important;
        border-bottom-color: #DEFF00 !important;
    }
    
    /* Custom box styling for summary boxes */
    .summary-card {
        background-color: #171B21;
        border: 1px solid #1E2530;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
    }
    .summary-card-title {
        color: #9CA3AF;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        margin-bottom: 8px;
    }
    .summary-card-value {
        color: #DEFF00;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 12px;
    }
    .summary-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 12px;
        margin-top: 15px;
        border-top: 1px solid #28323F;
        padding-top: 15px;
    }
    .summary-item-label {
        color: #9CA3AF;
        font-size: 0.85rem;
    }
    .summary-item-value {
        color: #F3F4F6;
        font-size: 0.95rem;
        font-weight: 600;
        text-align: right;
    }
    </style>
    """

def render_cost_pie_chart(filament_cost, power_cost, depreciation_cost, failure_buffer_cost):
    """
    Renders an interactive, premium styled Plotly Donut chart for Tab 1.
    """
    labels = ["Filament Cost", "Power Cost", "Depreciation", "Failure Buffer"]
    values = [filament_cost, power_cost, depreciation_cost, failure_buffer_cost]
    
    # Modern cyber theme palette
    colors = ["#DEFF00", "#00E5FF", "#9B5DE5", "#FF9F1C"]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=colors, line=dict(color="#0C0F12", width=3)),
        textinfo="percent",
        hoverinfo="label+value",
        textfont=dict(size=14, color="#FFFFFF", family="Outfit"),
        insidetextorientation="radial"
    )])
    
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(color="#9CA3AF", size=11, family="Outfit")
        ),
        margin=dict(t=10, b=30, l=10, r=10),
        height=280,
    )
    
    return fig

def render_sales_bar_chart(raw_cost, labor_cost, packaging_cost, delivery_cost, net_profit):
    """
    Renders a clean horizontal stacked bar chart showing pricing composition for Tab 2.
    """
    y_label = ["Price Breakdown"]
    
    # Colors matching design style
    colors = {
        "Raw Prod. Cost": "#9CA3AF",      # Gray/neutral for base manufacturing
        "Labor Cost": "#00B4D8",          # Cyan/blue for effort
        "Packaging Cost": "#9B5DE5",      # Purple for packing
        "Delivery Fee": "#FF9F1C",        # Orange for shipping
        "Net Profit": "#DEFF00"           # Electric Lime for Profit/Markup!
    }
    
    fig = go.Figure()
    
    # Add stacks
    items = [
        ("Raw Prod. Cost", raw_cost),
        ("Labor Cost", labor_cost),
        ("Packaging Cost", packaging_cost),
        ("Delivery Fee", delivery_cost),
        ("Net Profit", net_profit)
    ]
    
    for name, value in items:
        if value > 0:
            fig.add_trace(go.Bar(
                name=name,
                y=y_label,
                x=[value],
                orientation="h",
                marker=dict(color=colors[name], line=dict(color="#0C0F12", width=1.5)),
                hovertemplate=f"<b>{name}</b>: ₹{value:,.2f}<extra></extra>",
                text=f"₹{value:,.0f}" if value > (sum([v for _, v in items]) * 0.08) else "",
                textposition="inside",
                textfont=dict(color="#000000" if colors[name] == "#DEFF00" else "#FFFFFF", family="Outfit", weight="bold")
            ))
            
    fig.update_layout(
        barmode="stack",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.15,
            xanchor="center",
            x=0.5,
            font=dict(color="#9CA3AF", size=10, family="Outfit")
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="#1E2530",
            zeroline=False,
            tickfont=dict(color="#9CA3AF", family="Outfit"),
            tickprefix="₹"
        ),
        yaxis=dict(
            showgrid=False,
            showticklabels=False
        ),
        margin=dict(t=40, b=30, l=10, r=10),
        height=200,
    )
    
    return fig
