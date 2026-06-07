import streamlit as st
import textwrap
import utils

# Set page configurations
st.set_page_config(
    page_title="Just 3D Print Cost & Profit Calculator",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply premium styling (Custom CSS override)
st.markdown(utils.apply_custom_css(), unsafe_allow_html=True)

# Initialize global configuration settings in session state if not present
if "config" not in st.session_state:
    st.session_state.config = utils.load_config()

# App Header
st.markdown(
    '<div style="display: flex; align-items: center; margin-bottom: 25px; border-bottom: 1px solid #1E2530; padding-bottom: 20px;">'
    '<div style="background-color: #DEFF00; color: #0C0F12; padding: 12px; border-radius: 8px; font-size: 24px; font-weight: bold; margin-right: 15px; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 10px rgba(222, 255, 0, 0.3);">'
    '⚙️'
    '</div>'
    '<div>'
    '<h1 style="margin: 0; font-size: 2.1rem; font-weight: 800; color: #FFFFFF; letter-spacing: -0.03em;">Just 3D Print Cost and Profit Calculator</h1>'
    '<p style="margin: 3px 0 0 0; color: #9CA3AF; font-size: 0.95rem; font-weight: 400; letter-spacing: 0.01em;">Completely free to use • Made by Abhilash Reddy using Antigravity 2.0</p>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

# ==========================================
# 1. GLOBAL SIDEBAR SETTINGS (Persistent Defaults)
# ==========================================
st.sidebar.markdown("<h2>PERSISTENT DEFAULTS</h2>", unsafe_allow_html=True)
st.sidebar.markdown(
    "Configure baseline printer metrics, local utility rates, and buffer overheads to persist across sessions."
)
st.sidebar.markdown("<hr style='border-color: #1E2530; margin-top: 10px; margin-bottom: 15px;'>", unsafe_allow_html=True)

# Input elements populated by session state values
sb_filament_cost = st.sidebar.number_input(
    "Default Filament Cost (₹/kg)",
    min_value=1.0,
    max_value=20000.0,
    value=float(st.session_state.config["filament_cost_per_kg"]),
    step=50.0,
    format="%.2f",
    help="Purchase price for a standard 1kg spool of 3D printing filament."
)

sb_tariff = st.sidebar.number_input(
    "Electricity Tariff (₹/kWh)",
    min_value=0.0,
    max_value=150.0,
    value=float(st.session_state.config["electricity_tariff_per_kwh"]),
    step=0.5,
    format="%.2f",
    help="Your local residential or commercial electricity rate per kilowatt-hour."
)

sb_wattage = st.sidebar.number_input(
    "Printer Wattage (W)",
    min_value=1.0,
    max_value=3000.0,
    value=float(st.session_state.config["printer_wattage_w"]),
    step=10.0,
    format="%.1f",
    help="Average power draw of the printer (bed + nozzle heating + motors)."
)

sb_depreciation = st.sidebar.number_input(
    "Depreciation Fee (₹/hour)",
    min_value=0.0,
    max_value=1000.0,
    value=float(st.session_state.config["depreciation_cost_per_hour"]),
    step=0.5,
    format="%.2f",
    help="Estimated hourly cost allocation for nozzle wear, maintenance, belts, and machine lifetime depreciation."
)

sb_failure_rate = st.sidebar.slider(
    "Failure Rate Buffer (%)",
    min_value=0.0,
    max_value=100.0,
    value=float(st.session_state.config["failure_rate_pct"]),
    step=1.0,
    help="Waste percentage buffer added to production cost to cover print failures, bed leveling, and testing."
)

st.sidebar.markdown("<br>", unsafe_allow_html=True)

# Update config on button press
if st.sidebar.button("💾 SAVE CONFIG DEFAULTS"):
    new_config = {
        "filament_cost_per_kg": sb_filament_cost,
        "electricity_tariff_per_kwh": sb_tariff,
        "printer_wattage_w": sb_wattage,
        "depreciation_cost_per_hour": sb_depreciation,
        "failure_rate_pct": sb_failure_rate
    }
    if utils.save_config(new_config):
        st.session_state.config = new_config
        st.sidebar.success("Defaults saved successfully!")
    else:
        st.sidebar.error("Could not write config.json. Permissions issue?")

# Construct active configuration dictionary for calculations
active_config = {
    "filament_cost_per_kg": sb_filament_cost,
    "electricity_tariff_per_kwh": sb_tariff,
    "printer_wattage_w": sb_wattage,
    "depreciation_cost_per_hour": sb_depreciation,
    "failure_rate_pct": sb_failure_rate
}

# Add reference details in sidebar footer
st.sidebar.markdown('<br><hr style="border-color: #1E2530;">', unsafe_allow_html=True)
st.sidebar.markdown(
    '<div style="font-size: 0.8rem; color: #6B7280; text-align: center;">'
    'Configuration source: config.json<br>3D Cost & Profit Engine v1.0.0'
    '</div>',
    unsafe_allow_html=True
)

# Create tabs for application navigation
tab1, tab2 = st.tabs(["📊 PURE PRINTING COST CALCULATOR", "💼 TOTAL PROFIT & SALES BLUEPRINT"])

# ==========================================
# 2. TAB 1: PURE PRINTING COST CALCULATOR
# ==========================================
with tab1:
    col1_in, col1_out = st.columns([1, 1], gap="large")
    
    with col1_in:
        with st.container(border=True):
            st.markdown("<div class='section-title'>Print Specifications</div>", unsafe_allow_html=True)
            
            # Model weight input
            weight_g = st.number_input(
                "Model Weight (grams)",
                min_value=0.0,
                max_value=50000.0,
                value=120.0,
                step=10.0,
                help="The net weight of the sliced model in grams (excluding waste unless specified)."
            )
            
            # Multi-color settings toggle
            is_multicolor = st.toggle(
                "Multi-Color / Material Print?",
                value=False,
                help="Enable if your print utilizes multiple colors, which incurs filament changes, purge blocks, or wipe towers."
            )
            
            purge_weight_g = 0.0
            if is_multicolor:
                st.markdown(
                    "<div style='background-color: #171B21; padding: 15px; border-radius: 8px; margin-bottom: 20px; border: 1px solid #28323F;'>", 
                    unsafe_allow_html=True
                )
                waste_method = st.radio(
                    "Waste Calculation Method",
                    ["Waste Weight (g)", "Waste Multiplier (%)"],
                    horizontal=True,
                    help="Select how color-change purge material is estimated."
                )
                
                if waste_method == "Waste Weight (g)":
                    purge_weight_g = st.number_input(
                        "Purge / Flush Tower Weight (grams)",
                        min_value=0.0,
                        max_value=10000.0,
                        value=40.0,
                        step=5.0,
                        help="Calculated weight of the purge block, prime tower, or wipe shield."
                    )
                else:
                    waste_multiplier = st.number_input(
                        "Waste Multiplier (%)",
                        min_value=0.0,
                        max_value=500.0,
                        value=25.0,
                        step=5.0,
                        help="Percent increase on base model weight to represent purge waste (e.g. 25% waste increase)."
                    )
                    purge_weight_g = weight_g * (waste_multiplier / 100.0)
                st.markdown("</div>", unsafe_allow_html=True)
            
            # Print duration inputs
            st.markdown("<div style='font-size: 0.95rem; font-weight: 600; margin-bottom: 6px;'>Estimated Slicer Print Time</div>", unsafe_allow_html=True)
            time_cols = st.columns(2)
            with time_cols[0]:
                print_hours = st.number_input(
                    "Hours",
                    min_value=0,
                    max_value=2000,
                    value=4,
                    step=1,
                    help="Hours portion of the estimated print time."
                )
            with time_cols[1]:
                print_minutes = st.slider(
                    "Minutes",
                    min_value=0,
                    max_value=59,
                    value=15,
                    step=1,
                    help="Minutes portion of the estimated print time."
                )
                
            total_print_time_hours = print_hours + (print_minutes / 60.0)

    with col1_out:
        if total_print_time_hours == 0 and weight_g == 0:
            st.warning("Please input model weight or print time to calculate costs.")
        else:
            # Perform raw production cost calculation
            raw_costs = utils.calculate_raw_cost(
                weight_g, 
                purge_weight_g, 
                total_print_time_hours, 
                active_config
            )
            
            # Save raw production cost globally for reference in Tab 2
            st.session_state.raw_cost = raw_costs["total_raw_cost"]
            
            # Render custom HTML summary dashboard card
            st.markdown(
                f'<div class="summary-card" style="margin-bottom: 15px;">'
                f'<div class="summary-card-title">Total Raw Production Cost</div>'
                f'<div class="summary-card-value">₹{raw_costs["total_raw_cost"]:,.2f}</div>'
                f'<div style="font-size: 0.88rem; color: #9CA3AF; margin-top: -6px; margin-bottom: 12px; line-height: 1.4;">'
                f'Baseline machine-level cost including materials, energy consumption, wear-and-tear, and a {active_config["failure_rate_pct"]}% failure buffer.'
                f'</div>'
                f'<div class="summary-grid">'
                f'<div class="summary-item-label">Total Filament ({raw_costs["total_filament_g"]:.1f}g)</div>'
                f'<div class="summary-item-value">₹{raw_costs["filament_cost"]:,.2f}</div>'
                f'<div class="summary-item-label">Power Consumption ({(active_config["printer_wattage_w"] * total_print_time_hours / 1000.0):.3f} kWh)</div>'
                f'<div class="summary-item-value">₹{raw_costs["power_cost"]:,.2f}</div>'
                f'<div class="summary-item-label">Printer Depreciation ({total_print_time_hours:.2f} hrs)</div>'
                f'<div class="summary-item-value">₹{raw_costs["depreciation_cost"]:,.2f}</div>'
                f'<div class="summary-item-label">Failure Buffer ({active_config["failure_rate_pct"]}%)</div>'
                f'<div class="summary-item-value">₹{raw_costs["failure_buffer_cost"]:,.2f}</div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            
            # Display interactive Plotly Pie chart in framed container
            with st.container(border=True):
                st.markdown("<div style='font-weight: 700; font-size: 1.05rem; color: #FFFFFF; border-left: 3px solid #DEFF00; padding-left: 8px; margin-bottom: 10px;'>Production Cost Allocation</div>", unsafe_allow_html=True)
                pie_fig = utils.render_cost_pie_chart(
                    raw_costs["filament_cost"],
                    raw_costs["power_cost"],
                    raw_costs["depreciation_cost"],
                    raw_costs["failure_buffer_cost"]
                )
                st.plotly_chart(pie_fig, width="stretch", config={"displayModeBar": False})

# ==========================================
# 3. TAB 2: TOTAL PROFIT & SALES BLUEPRINT
# ==========================================
with tab2:
    # Retrieve manufacturing cost baseline from Tab 1
    raw_production_cost = st.session_state.get("raw_cost", 0.0)
    
    if raw_production_cost <= 0:
        st.markdown("<br>", unsafe_allow_html=True)
        st.warning(
            "⚠️ No printing specifications entered. Please configure Tab 1 (Pure Printing Cost Calculator) "
            "first to establish a raw manufacturing baseline cost."
        )
    else:
        # Display the pulled baseline cost prominently
        st.markdown(
            f'<div style="background-color: #13171D; border: 1px solid #1E2530; border-left: 5px solid #DEFF00; padding: 16px 20px; border-radius: 8px; margin-bottom: 25px; display: flex; justify-content: space-between; align-items: center;">'
            f'<div>'
            f'<span style="color: #9CA3AF; font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;">Referenced Cost Baseline</span>'
            f'<h3 style="margin: 0; color: #FFFFFF; font-size: 1.4rem; font-weight: 700;">Tab 1 Raw Production Cost</h3>'
            f'</div>'
            f'<div style="text-align: right;">'
            f'<span style="color: #DEFF00; font-size: 1.8rem; font-weight: 800;">₹{raw_production_cost:,.2f}</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        
        col2_in, col2_out = st.columns([1, 1], gap="large")
        
        with col2_in:
            with st.container(border=True):
                st.markdown("<div class='section-title'>Post-Processing & Logistics</div>", unsafe_allow_html=True)
                
                # Labor settings
                labor_cols = st.columns(2)
                with labor_cols[0]:
                    labor_time = st.number_input(
                        "Labor / Cleanup Time (Hours)",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.5,
                        step=0.25,
                        help="Time spent removing support columns, cleaning surfaces, painting, or gluing parts together."
                    )
                with labor_cols[1]:
                    labor_rate = st.number_input(
                        "Hourly Labor Rate (₹/hour)",
                        min_value=0.0,
                        max_value=10000.0,
                        value=200.0,
                        step=10.0,
                        help="Your personal hourly wage or labor cost rate allocated for handling files and post-processing."
                    )
                    
                # Material / Delivery costs
                packaging_cost = st.number_input(
                    "Packaging & Materials Cost (₹)",
                    min_value=0.0,
                    max_value=5000.0,
                    value=40.0,
                    step=5.0,
                    help="Costs for product packaging, cardboard boxes, bubble wrap, stickers, and custom branding."
                )
                
                delivery_fee = st.number_input(
                    "Delivery & Shipping Fee (₹)",
                    min_value=0.0,
                    max_value=5000.0,
                    value=80.0,
                    step=5.0,
                    help="Logistics fee to courier the final product to the customer."
                )
            
            with st.container(border=True):
                st.markdown("<div class='section-title'>Commercial Pricing Strategy</div>", unsafe_allow_html=True)
                
                # Profit margin slider
                profit_margin_pct = st.slider(
                    "Desired Profit Margin Markup (%)",
                    min_value=20.0,
                    max_value=300.0,
                    value=100.0,
                    step=5.0,
                    help="Percentage markup applied to the loaded costs (Raw cost + Labor + Packaging + Shipping)."
                )
            
        with col2_out:
            # Calculate loaded business expenses and recommended margins
            sales_data = utils.calculate_loaded_cost(
                raw_production_cost,
                labor_time,
                labor_rate,
                packaging_cost,
                delivery_fee,
                profit_margin_pct
            )
            
            with st.container(border=True):
                st.markdown("<div class='section-title'>Sales Composition Blueprint</div>", unsafe_allow_html=True)
                # Render horizontal stacked bar chart
                sales_bar_fig = utils.render_sales_bar_chart(
                    raw_production_cost,
                    sales_data["labor_cost"],
                    packaging_cost,
                    delivery_fee,
                    sales_data["net_profit"]
                )
                st.plotly_chart(sales_bar_fig, width="stretch", config={"displayModeBar": False})
                
                # Dynamic visual spacing
                st.markdown('<div style="height: 20px;"></div>', unsafe_allow_html=True)
                
                # Dynamic cost loading summary grid
                st.markdown(
                    f'<div class="summary-grid" style="border-top: 1px solid #28323F; padding-top: 15px;">'
                    f'<div class="summary-item-label">Raw Production Cost (Tab 1)</div>'
                    f'<div class="summary-item-value">₹{raw_production_cost:,.2f}</div>'
                    f'<div class="summary-item-label">Labor Cost ({labor_time:.2f} hrs)</div>'
                    f'<div class="summary-item-value">₹{sales_data["labor_cost"]:,.2f}</div>'
                    f'<div class="summary-item-label">Packaging & Shipping Logistics</div>'
                    f'<div class="summary-item-value">₹{(packaging_cost + delivery_fee):,.2f}</div>'
                    f'<div class="summary-item-label" style="font-weight: 700; color: #FFFFFF;">Total Out-of-Pocket Loaded Cost</div>'
                    f'<div class="summary-item-value" style="font-weight: 700; color: #FFFFFF;">₹{sales_data["loaded_cost"]:,.2f}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
                # Highlighted profit strategy summary banner
                st.markdown(
                    f'<div style="background-color: rgba(222, 255, 0, 0.07); border-left: 4px solid #DEFF00; padding: 14px 18px; border-radius: 8px; margin-top: 20px;">'
                    f'<span style="font-size: 0.85rem; color: #DEFF00; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Commercial Margin Blueprint</span>'
                    f'<p style="margin: 5px 0 0 0; font-size: 0.9rem; color: #E5E7EB; line-height: 1.5;">'
                    f'Applying a <strong>{profit_margin_pct}% profit markup</strong> on loaded costs yields a net profit of <strong style="color: #DEFF00;">₹{sales_data["net_profit"]:,.2f}</strong> per sale.'
                    f'</p>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        # Space divider
        st.markdown("<br><hr style='border-color: #1E2530; margin-top: 15px; margin-bottom: 25px;'>", unsafe_allow_html=True)
        st.markdown("<h3 style='color: #FFFFFF; font-size: 1.25rem; font-weight: 700; margin-bottom: 15px;'>Final Commercial Output</h3>", unsafe_allow_html=True)

        # Output Metric Cards
        metric_cols = st.columns(3)
        with metric_cols[0]:
            st.metric(
                label="Recommended Sale Price",
                value=f"₹{sales_data['recommended_price']:,.2f}",
                help="Recommended retail price calculated from Loaded Cost + Desired Markup Margin."
            )
        with metric_cols[1]:
            st.metric(
                label="Total Out-of-Pocket Cost",
                value=f"₹{sales_data['loaded_cost']:,.2f}",
                help="Loaded cost threshold representing raw manufacturing, packaging, shipment, and labor costs combined."
            )
        with metric_cols[2]:
            st.metric(
                label="Absolute Net Profit",
                value=f"₹{sales_data['net_profit']:,.2f}",
                help="Gross profit generated per successful print sale (Sale Price minus Loaded Cost)."
            )
