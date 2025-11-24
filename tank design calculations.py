import math

# --- DVS 2205-5 TABLE 1 DATA ---
# This dictionary holds the coefficients for interpolation.
# Ensure these values are correct as they are critical for safety.
DVS_TABLE_1 = {
    0.5: {'alpha_1': 0.0009, 'beta_1': 0.09, 'alpha_2': 0.00092, 'beta_2': 0.074, 'alpha_3': 0.0019, 'beta_3': 0.13},
    0.6: {'alpha_1': 0.0020, 'beta_1': 0.10, 'alpha_2': 0.0020,  'beta_2': 0.097, 'alpha_3': 0.0037, 'beta_3': 0.17},
    0.7: {'alpha_1': 0.0035, 'beta_1': 0.12, 'alpha_2': 0.0032,  'beta_2': 0.12,  'alpha_3': 0.0061, 'beta_3': 0.22},
    0.8: {'alpha_1': 0.0055, 'beta_1': 0.15, 'alpha_2': 0.0049,  'beta_2': 0.15,  'alpha_3': 0.0090, 'beta_3': 0.26},
    0.9: {'alpha_1': 0.0075, 'beta_1': 0.18, 'alpha_2': 0.0068,  'beta_2': 0.18,  'alpha_3': 0.012,  'beta_3': 0.29},
    1.0: {'alpha_1': 0.011,  'beta_1': 0.21, 'alpha_2': 0.0088,  'beta_2': 0.21,  'alpha_3': 0.015,  'beta_3': 0.31},
    1.2: {'alpha_1': 0.017,  'beta_1': 0.27, 'alpha_2': 0.013,   'beta_2': 0.26,  'alpha_3': 0.021,  'beta_3': 0.39},
    1.4: {'alpha_1': 0.028,  'beta_1': 0.33, 'alpha_2': 0.017,   'beta_2': 0.31,  'alpha_3': 0.025,  'beta_3': 0.44},
    1.6: {'alpha_1': 0.046,  'beta_1': 0.43, 'alpha_2': 0.020,   'beta_2': 0.34,  'alpha_3': 0.028,  'beta_3': 0.47},
    1.8: {'alpha_1': 0.061,  'beta_1': 0.45, 'alpha_2': 0.022,   'beta_2': 0.35,  'alpha_3': 0.029,  'beta_3': 0.49},
    2.0: {'alpha_1': 0.082,  'beta_1': 0.50, 'alpha_2': 0.024,   'beta_2': 0.36,  'alpha_3': 0.031,  'beta_3': 0.50},
    2.5: {'alpha_1': 0.138,  'beta_1': 0.64, 'alpha_2': 0.0258,  'beta_2': 0.37,  'alpha_3': 0.031,  'beta_3': 0.50},
    3.0: {'alpha_1': 0.194,  'beta_1': 0.74, 'alpha_2': 0.0260,  'beta_2': 0.37,  'alpha_3': 0.031,  'beta_3': 0.50},
    4.0: {'alpha_1': 0.269,  'beta_1': 0.87, 'alpha_2': 0.0264,  'beta_2': 0.38,  'alpha_3': 0.031,  'beta_3': 0.50},
}

def get_coeffs(ratio, table_data, alpha_key, beta_key):
    """
    Finds coefficients from the table, interpolating if necessary.
    """
    if ratio in table_data:
        return table_data[ratio][alpha_key], table_data[ratio][beta_key]

    ratios = sorted(table_data.keys())
    for i in range(len(ratios) - 1):
        r_low, r_high = ratios[i], ratios[i+1]
        if r_low <= ratio < r_high:
            val_low, val_high = table_data[r_low], table_data[r_high]
            alpha_low, alpha_high = val_low[alpha_key], val_high[alpha_key]
            beta_low, beta_high = val_low[beta_key], val_high[beta_key]
            factor = (ratio - r_low) / (r_high - r_low)
            alpha_interp = alpha_low + factor * (alpha_high - alpha_low)
            beta_interp = beta_low + factor * (beta_high - beta_low)
            return alpha_interp, beta_interp
            
    raise ValueError(f"Ratio {ratio} is outside the interpolation range of the table.")


# --- INPUTS ---
# --------------------------------------------------------------------------
# Tank & Fluid Properties
a = 5700             # Length of tank wall [mm]
b = 2400             # Height of tank wall [mm]
rho = 1.0e-6         # Density of water [kg/mm³]
g = 9.810             # Gravity

# Material Properties
K = 11.5             # Creep strength [N/mm²]
f_s = 0.8            # Joint factor
A_2 = 1              # Reduction factor for medium
A_4 = 1.1            # Reduction factor for specific strength
S = 1.5              # Safety factor
E_c = 125            # Creep modulus [N/mm²] eerst 400

#strengthening Properties
I_beam = 0
E_beam = 0

# --------------------------------------------------------------------------


# --- CASE SELECTION ---
print("Please select the tank design case:")
print("  1: No strengthening")
print("  2: Edge strengthening")
print("  3: All-round horizontal strengthening")
print("  4: Yoke strengthening")
design_case = int(input("Enter case number (1-4): "))
print("-" * 30)


# --- Stap 1 & 2: General Parameters ---
σ_toe = 25
print(f"Toelaatbare spanning (σ_toe): {σ_toe:.3f} N/mm²")
ε = σ_toe / E_c
print(f"Strain (ε): {ε:.6f} (should be < 0.03)")
print("-" * 30)


# --- DVS2205-5 Tank Dimensioning ---
p_total = rho * g * b
side_ratio_total = a / b
print(f"Overall Tank dimensions: a={a} mm, b={b} mm")
print(f"Pressure at bottom (p_total): {p_total:.4f} N/mm²")
print(f"Overall Side ratio (a/b): {side_ratio_total:.2f}")


# --- CALCULATION ROUTING ---

if design_case == 1:
    print("\n--- Case 1: No strengthening ---")
    side_ratio = side_ratio_total
    p = p_total
    print(p_total)
    if side_ratio < 0.5:
        print("\n--> Using formulas for a/b < 0.5")
        s = math.sqrt((p * a**2) / (2.5 * σ_toe))
        k = 1 + 2 * side_ratio
        f = (p * a**4) / (k * 32 * E_c * s**3)
    elif 0.5 <= side_ratio <= 4:
        print("\n--> Using formulas for 0.5 <= a/b <= 4")
        α_1, β_1 = get_coeffs(side_ratio, DVS_TABLE_1, 'alpha_1', 'beta_1')
        print(f"Interpolated for ratio {side_ratio:.2f}: α₁={α_1:.5f}, β₁={β_1:.4f}")
        s = math.sqrt(β_1*(p * b**2) / σ_toe)
        f = (α_1 * p * b**4) / (E_c * s**3)
    else: # side_ratio > 4
        print("\n--> Using formulas for a/b > 4")
        s = math.sqrt((p * b**2) / σ_toe)
        f = (p * b**4) / (2.5 * E_c * s**3)
    print(f"\nRequired wall thickness (s): {s:.2f} mm")
    print(f"Maximum deflection (f): {f:.2f} mm")

elif design_case == 2:
    print("\n--- Case 2: Edge strengthening ---")
    side_ratio = side_ratio_total
    p = p_total
    print("\nPart 1: Wall Calculation")
    if side_ratio < 0.5:
        print("--> Using formulas for a/b < 0.5")
        s = math.sqrt((p * a**2) / (3 * σ_toe))
        k = 1 + 2 * side_ratio
        f_wall = (p * a**4) / (k * 32 * E_c * s**3)
    elif 0.5 <= side_ratio <= 2:
        print("--> Using formulas for 0.5 <= a/b <= 2")
        α_2, β_2 = get_coeffs(side_ratio, DVS_TABLE_1, 'alpha_2', 'beta_2')
        print(f"Interpolated for ratio {side_ratio:.2f}: α₂={α_2:.5f}, β₂={β_2:.4f}")
        s = β_2 * math.sqrt((p * b**2) / σ_toe)
        f_wall = (α_2 * p * b**4) / (E_c * s**3)
    else: # side_ratio > 2
        print("--> Using formulas for a/b > 2")
        s = math.sqrt((p * b**2) / (2.5 * σ_toe))
        f_wall = (p * b**4) / (35 * E_c * s**3)
    print(f"\nRequired wall thickness (s): {s:.2f} mm")
    print(f"Maximum wall deflection (f_wall): {f_wall:.2f} mm")
    print("\nPart 2: Edge Strengthening Calculation")
    f_beam_allowed = 0.01 * min(a, b)
    f_beam = (p*b*a**4)/(1280*E_beam*J_beam)
    print(f"Max allowed beam deflection (f_beam): {f_beam:.2f} mm")
    print(f"beam deflection (f_beam): {f_beam:.2f} mm")
    J_req = (p * b * a**4) / (1280 * E_c * f_beam)
    W_req = (p * b * a**2) / (100 * σ_toe)
    print(f"Required Moment of Inertia (J): {J_req:,.2f} mm⁴")
    print(f"Required Section Modulus (W): {W_req:,.2f} mm³")

elif design_case == 3:
    print("\n--- Case 3: All-round horizontal strengthening ---")
    
    # --- User-friendly Input for Rib Heights ---
    num_beams = int(input("Enter the number of horizontal strengthening beams (ribs): "))
    
    if num_beams > 0:
        rib_heights_from_bottom = []
        print(f"Please enter the height of each of the {num_beams} ribs, measured from the TANK BOTTOM.")
        for i in range(num_beams):
            height = float(input(f"  Enter height for rib {i+1} from bottom [mm]: "))
            rib_heights_from_bottom.append(height)
        
        # Sort the rib heights to ensure correct order from bottom to top
        rib_heights_from_bottom.sort()

        # --- Automatic Calculation of Panel Heights ---
        panel_heights = []
        # The lowest panel is from the bottom (0) to the first rib
        panel_heights.append(rib_heights_from_bottom[0])
        # Intermediate panels are the distance between consecutive ribs
        for i in range(len(rib_heights_from_bottom) - 1):
            panel_heights.append(rib_heights_from_bottom[i+1] - rib_heights_from_bottom[i])
        # The top panel is from the highest rib to the total tank height
        panel_heights.append(b - rib_heights_from_bottom[-1])
        
        # Reverse the list to have panels from top to bottom, as required by the DVS logic
        panel_heights.reverse()

        print("\n--- Automatically Calculated Panel Heights (Top to Bottom) ---")
        for i, h in enumerate(panel_heights):
            print(f"  Panel {i+1} height: {h:.2f} mm")

    else: # If there are no beams, there is only one panel equal to the tank height
        panel_heights = [b]

    # --- Panel Calculations ---
    current_depth = 0
    for i, panel_b in enumerate(panel_heights):
        panel_side_ratio = a / panel_b
        print(f"\n--- Calculating for Panel {i+1} (height b={panel_b} mm, ratio={panel_side_ratio:.2f}) ---")
        
        if i == 0: # Upper Panel Calculation
            p_panel = rho * g * panel_b
            print(f"Upper panel pressure (p): {p_panel:.4f} N/mm²")
            if panel_side_ratio < 0.5:
                s = math.sqrt((p_panel * a**2) / (3 * σ_toe))
                k = 1 + 2 * panel_side_ratio
                f = (p_panel * a**4) / (k * 32 * E_c * s**3)
            elif 0.5 <= panel_side_ratio <= 2:
                α_3, β_3 = get_coeffs(panel_side_ratio, DVS_TABLE_1, 'alpha_3', 'beta_3')
                print(f"Interpolated: α₃={α_3:.5f}, β₃={β_3:.4f}")
                s = math.sqrt((β_3 *p_panel * panel_b**2) / σ_toe)
                f = (α_3 * p_panel * panel_b**4) / (E_c * s**3)
            else: # > 2
                s = math.sqrt((p_panel * panel_b**2) / (2.5 * σ_toe))
                f = (p_panel * panel_b**4) / (32 * E_c * s**3)
        else: # Lower Panels Calculation
            p_top = rho * g * current_depth
            p_bottom = rho * g * (current_depth + panel_b)
            p_m = (p_top + p_bottom) / 2.0
            print(f"Lower panel mean pressure (p_m): {p_m:.4f} N/mm²")
            if panel_side_ratio < 0.5:
                 s = math.sqrt((p_m * a**2) / (3 * σ_toe))
                 k = 1 + 2 * panel_side_ratio
                 f = (p_m * a**4) / (k * 32 * E_c * s**3)
            elif 0.5 <= panel_side_ratio <= 2:
                α_3, β_3 = get_coeffs(panel_side_ratio, DVS_TABLE_1, 'alpha_3', 'beta_3')
                print(f"Interpolated: α₃={α_3:.5f}, β₃={β_3:.4f}")
                s = math.sqrt((β_3 * p_m * panel_b**2) / σ_toe)
                f = (α_3 * p_m * panel_b**4) / (E_c * s**3)
            else: # > 2
                s = math.sqrt((p_m * panel_b**2) / (2 * σ_toe))
                f = (p_m * panel_b**4) / (32 * E_c * s**3)

        print(f"  Required Wall Thickness (s): {s:.2f} mm")
        print(f"  Maximum Wall Deflection (f): {f:.2f} mm")
        current_depth += panel_b

    # --- Strengthening Beam Calculations ---
    print("\n" + "="*50)
    print("--- Strengthening Beam Calculations ---")
    
    # Top Edge Strengthening
    p_edge = rho * g * panel_heights[0]
    f_beam_allowed = 0.01 * min(a, panel_heights[0])
    f_beam = (p_edge * panel_heights[0] * a**4)/(128*E_beam*J_beam)
    print(f"Max allowed beam deflection (f_beam): {f_beam:.2f} mm")
    W_req_edge = (p_edge * panel_heights[0] * a**2) / (10 * σ_toe)
    J_req_edge = (p_edge * panel_heights[0] * a**2) / (1280 * E_c * f_beam)
    print(f"\n--- Top Edge Strengthening Profile ---")
    print(f"  Required Moment of Inertia (J): {J_req_edge:,.2f} mm⁴")
    print(f"  Required Section Modulus (W): {W_req_edge:,.2f} mm³")

    # Intermediate Horizontal Beams
    current_depth = panel_heights[0]
    for i in range(num_beams):
        b_prime = (panel_heights[i] + panel_heights[i+1]) / 2.0
        p_n = rho * g * current_depth
        W_req = (p_n * b_prime * a**2) / (10 * σ_toe)
        
        if i == num_beams - 1: # Lowest beam has a deflection limit
            f_limit = 0.01 * panel_heights[-1]
            J_req = (p_n * b_prime * a**4) / (128 * E_c * f_limit)
            print(f"\n--- Horizontal Beam {i+1} (Lowest Beam) ---")
            print(f"  (Deflection limited to {f_limit:.2f} mm)")
        else:
            J_req = None
            print(f"\n--- Horizontal Beam {i+1} ---")

        print(f"  Required Section Modulus (W): {W_req:,.2f} mm³")
        if J_req is not None:
             print(f"  Required Moment of Inertia (J): {J_req:,.2f} mm⁴")
        
        current_depth += panel_heights[i+1]

elif design_case == 4:
    print("\n--- Case 4: Yoke strengthening ---")

    # --- User Input for Yoke and Cover Configuration ---
    num_yokes = int(input("Enter the number of vertical yokes: "))
    yoke_spacing = float(input("Enter the spacing between yokes (dimension 'a' in Fig. 9) [mm]: "))
    tank_width = float(input("Enter the width of the tank (dimension 'c' in Fig. 9) [mm]: "))
    cover_type = input("Is there a cover? (yes/no): ").lower()

    if cover_type == 'yes':
        is_cover_fixed = input("Is the cover fixed or freely supported? (fixed/free): ").lower()
        if is_cover_fixed == 'fixed':
            has_stiffening = input("Does the fixed cover have stiffening? (yes/no): ").lower()

    # --- Part 1: Side Wall Calculation (subclause 4.4.1 -> uses 4.2.1 logic) ---
    print("\n" + "="*50)
    print("--- Side Wall Calculation (between yokes) ---")
    
    a_panel = yoke_spacing
    b_panel = b
    p = p_total
    side_ratio = a_panel / b_panel
    print(f"Panel dimensions: a={a_panel} mm, b={b_panel} mm, Ratio={side_ratio:.2f}")

    if side_ratio < 0.5:
        s = math.sqrt((p * a_panel**2) / (3 * σ_toe))
        k = 1 + 2 * side_ratio
        f_wall = (p * a_panel**4) / (k * 16 * E_c * s**3)
    elif 0.5 <= side_ratio <= 2:
        α_3, β_3 = get_coeffs(side_ratio, DVS_TABLE_1, 'alpha_3', 'beta_3')
        print(f"Interpolated for ratio {side_ratio:.2f}: α₃={α_3:.5f}, β₃={β_3:.4f}")
        s = β_2 * math.sqrt((p * b_panel**2) / σ_toe)
        f_wall = (α_2 * p * b_panel**4) / (E_c * s**3)
    else: # > 2
        s = math.sqrt((p * b_panel**2) / (2 * σ_toe))
        f_wall = (p * b_panel**4) / (32 * E_c * s**3)

    print(f"\nRequired Side Wall Thickness (s): {s:.2f} mm")
    print(f"Maximum Side Wall Deflection (f): {f_wall:.2f} mm")

    # --- Part 2: Tank Bottom Calculation (subclause 4.4.2) ---
    print("\n" + "="*50)
    print("--- Tank Bottom Calculation ---")
    
    a_bottom = yoke_spacing
    c_bottom = tank_width
    p = p_total
    side_ratio = a_bottom / c_bottom
    print(f"Bottom panel dimensions: a={a_bottom} mm, c={c_bottom} mm, Ratio={side_ratio:.2f}")

    if side_ratio < 0.5:
        s = math.sqrt((p * a_bottom**2) / (3 * σ_toe))
        k = 1 + 2 * side_ratio
        f_bottom = (p * a_bottom**4) / (k * 16 * E_c * s**3)
    elif 0.5 <= side_ratio <= 2:
        α_3, β_3 = get_coeffs(side_ratio, DVS_TABLE_1, 'alpha_3', 'beta_3')
        print(f"Interpolated for ratio {side_ratio:.2f}: α₃={α_3:.5f}, β₃={β_3:.4f}")
        s = β_3 * math.sqrt((p * c_bottom**2) / σ_toe)
        f_bottom = (α_3 * p * c_bottom**4) / (E_c * s**3)
    else: # > 2
        s = math.sqrt((p * c_bottom**2) / (2 * σ_toe))
        f_bottom = (p * c_bottom**4) / (32 * E_c * s**3)

    print(f"\nRequired Tank Bottom Thickness (s): {s:.2f} mm")
    print(f"Maximum Tank Bottom Deflection (f): {f_bottom:.2f} mm")
    
    # --- Part 3: Yoke Calculation (subclause 4.4.3 -> uses 4.2.2 logic) ---
    #print("\n" + "="*50)
    #print("--- Yoke Calculation ---")
    
    #f_yoke_allowed = 0.01 * min(yoke_spacing, b)
    #print(f"Max allowed yoke deflection (1% of shorter side): {f_yoke_allowed:.2f} mm")
    
    #J_req = (p_total * b * yoke_spacing**4) / (1280 * E_c * f_yoke_allowed)
    #W_req = (p_total * b * yoke_spacing**2) / (100 * σ_toe)

    #print(f"Required Yoke Moment of Inertia (J): {J_req:,.2f} mm⁴")
    #print(f"Required Yoke Section Modulus (W): {W_req:,.2f} mm³")

    # --- Part 4: Cover Calculation (subclause 4.5) ---
    if cover_type == 'yes':
        print("\n" + "="*50)
        print("--- Cover Calculation ---")
        
        p_cover = 0.0025 # N/mm²
        print(f"Assuming example cover load p = {p_cover} N/mm²")
        
        a_cover = a
        c_cover = tank_width
        side_ratio = a_cover / c_cover
        
        if is_cover_fixed == 'free':
            print("\nCalculating for Freely Supported Cover (subclause 4.5.1)")
            print(f"Cover dimensions: a={a_cover} mm, c={c_cover} mm, Ratio={side_ratio:.2f}")
            α_5, β_5 = get_coeffs(side_ratio, DVS_TABLE_1, 'alpha_5', 'beta_5')
            print(f"Interpolated for ratio {side_ratio:.2f}: α₅={α_5:.5f}, β₅={β_5:.4f}")

            s_cover = math.sqrt((β_5 * p_cover * c_cover**2) / σ_toe)
            f_cover = (α_5 * p_cover * c_cover**4) / (E_c * s_cover**3)
            print(f"\nRequired Cover Thickness (s): {s_cover:.2f} mm")
            print(f"Maximum Cover Deflection (f): {f_cover:.2f} mm")
            
        elif is_cover_fixed == 'fixed':
            print("\nCalculating for Fixed Cover (subclause 4.5.2)")
            print(f"Cover dimensions: a={a_cover} mm, c={c_cover} mm, Ratio={side_ratio:.2f}")

            if 1 <= side_ratio <= 2:
                α_3, β_3 = get_coeffs(side_ratio, DVS_TABLE_1, 'alpha_3', 'beta_3')
                print(f"Interpolated for ratio {side_ratio:.2f}: α₃={α_3:.5f}, β₃={β_3:.4f}")
                s_cover = math.sqrt((β_3 * p_cover * c_cover**2) / σ_toe)
                f_cover = (α_3 * p_cover * c_cover**4) / (E_c * s_cover**3)
            elif side_ratio > 2:
                s_cover = math.sqrt((p_cover * c_cover**2) / (2 * σ_toe))
                f_cover = (p_cover * c_cover**4) / (32 * E_c * s_cover**3)
            else:
                print("Side ratio a/c < 1 is not specified for this case.")
                s_cover, f_cover = float('nan'), float('nan')
                
            print(f"\nRequired Cover Thickness (s): {s_cover:.2f} mm")
            print(f"Maximum Cover Deflection (f): {f_cover:.2f} mm")

        if has_stiffening == 'yes':
            print("\nCalculating for Stiffened Cover (subclause 4.5.3)")
            W_req_stiff = (a_cover**2 * c_cover * p_cover) / (8 * σ_toe)
            print(f"Required Section Modulus for stiffening (W): {W_req_stiff:,.2f} mm³")

            f_design = float(input("Enter the maximum allowed design deflection for the cover [mm]: "))
            J_req_stiff = (5 * p_cover * c_cover * a_cover**4) / (384 * E_c * f_design)
            print(f"Required Moment of Inertia for stiffening (J): {J_req_stiff:,.2f} mm⁴")
                
else:
    print("\nInvalid case selected. Please choose a valid case number.")