# pyrefly: ignore [missing-import]
from flask import Flask, render_template, request, session

app = Flask(__name__, template_folder=".", static_folder=".", static_url_path="")
app.secret_key = "formula_bharat_secret_key_2027_iad"

def run_complete_optimization(materials, target_energy=7358.0, vehicle_mass=300.0):
    # Retrieve densities and SEAs from materials database
    m_dict = {m["name"]: m for m in materials}
    density = [
        m_dict.get("CFRP", {}).get("density", 1600.0),
        m_dict.get("Aluminium Honeycomb", {}).get("density", 80.0),
        m_dict.get("Aluminium Foam", {}).get("density", 450.0),
        m_dict.get("PU Foam", {}).get("density", 120.0)
    ]
    sea_material = [
        m_dict.get("CFRP", {}).get("sea", 1.15),
        m_dict.get("Aluminium Honeycomb", {}).get("sea", 26.30),
        m_dict.get("Aluminium Foam", {}).get("sea", 4.77),
        m_dict.get("PU Foam", {}).get("sea", 9.20)
    ]

    # --- Program 23 (Unconstrained) ---
    p23_best_score = -1.0
    p23_best_mass = 0.0
    p23_best_energy = 0.0
    p23_best_sea = 0.0
    p23_best_force = 0.0
    p23_best_g = 0.0
    p23_best_cfrp = 0
    p23_best_honey = 0
    p23_best_foam = 0
    p23_best_pu = 0
    p23_best_width = 0
    p23_best_height = 0

    # --- Program 25 (Constrained) ---
    p25_best_score = -1.0
    p25_best_mass = 0.0
    p25_best_energy = 0.0
    p25_best_sea = 0.0
    p25_best_force = 0.0
    p25_best_g = 0.0
    p25_best_safety = 0.0
    p25_best_cfrp = 0
    p25_best_honey = 0
    p25_best_foam = 0
    p25_best_pu = 0
    p25_best_width = 0
    p25_best_height = 0

    # Loop over design space (from Program 23 and 25)
    for tc in range(10, 31, 10):
        for th in range(40, 91, 10):
            for tf in range(30, 81, 10):
                for tp in range(20, 71, 10):
                    for width in range(70, 111, 10):
                        for height in range(140, 221, 20):
                            thickness = [tc, th, tf, tp]
                            total_mass = 0.0
                            total_energy = 0.0
                            for i in range(4):
                                # volume calculation matching program code exactly
                                volume = (width * height * thickness[i]) / 1_000_000_000.0
                                mass = density[i] * volume
                                energy = sea_material[i] * mass * 1000.0
                                total_mass += mass
                                total_energy += energy
                            
                            overall_sea = total_energy / (1000.0 * total_mass) if total_mass > 0.0 else 0.0
                            total_thickness = tc + th + tf + tp
                            peak_force = total_energy / (total_thickness / 1000.0) if total_thickness > 0.0 else 0.0
                            peak_g = peak_force / (vehicle_mass * 9.81) if vehicle_mass > 0.0 else 0.0
                            safety = 40.0 / peak_g if peak_g > 0.0 else 0.0

                            # Score Program 23 (Unconstrained)
                            p23_score = (
                                0.35 * (overall_sea / 10.0)
                                + 0.35 * (total_energy / target_energy)
                                + 0.20 * (1.5 - total_mass)
                                + 0.10 * (40.0 / peak_g if peak_g > 0.0 else 0.0)
                            )
                            if p23_score > p23_best_score:
                                p23_best_score = p23_score
                                p23_best_mass = total_mass
                                p23_best_energy = total_energy
                                p23_best_sea = overall_sea
                                p23_best_force = peak_force
                                p23_best_g = peak_g
                                p23_best_cfrp = tc
                                p23_best_honey = th
                                p23_best_foam = tf
                                p23_best_pu = tp
                                p23_best_width = width
                                p23_best_height = height

                            # Constraints check for Program 25 (Constrained)
                            if (
                                total_energy >= target_energy
                                and total_mass <= 2.0
                                and peak_force <= 80000.0
                                and peak_g <= 40.0
                                and overall_sea >= 5.0
                            ):
                                p25_score = (
                                    0.30 * (total_energy / target_energy)
                                    + 0.25 * (overall_sea / 6.0)
                                    + 0.20 * (1.0 - total_mass / 2.0)
                                    + 0.15 * (40.0 / peak_g if peak_g > 0.0 else 0.0)
                                    + 0.10 * (80000.0 / peak_force if peak_force > 0.0 else 0.0)
                                )
                                if p25_score > p25_best_score:
                                    p25_best_score = p25_score
                                    p25_best_mass = total_mass
                                    p25_best_energy = total_energy
                                    p25_best_sea = overall_sea
                                    p25_best_force = peak_force
                                    p25_best_g = peak_g
                                    p25_best_safety = safety
                                    p25_best_cfrp = tc
                                    p25_best_honey = th
                                    p25_best_foam = tf
                                    p25_best_pu = tp
                                    p25_best_width = width
                                    p25_best_height = height

    p23_results = {
        "cfrp": p23_best_cfrp,
        "honeycomb": p23_best_honey,
        "foam": p23_best_foam,
        "pu": p23_best_pu,
        "width": p23_best_width,
        "height": p23_best_height,
        "total_thickness": p23_best_cfrp + p23_best_honey + p23_best_foam + p23_best_pu,
        "mass": p23_best_mass,
        "energy": p23_best_energy,
        "sea": p23_best_sea,
        "force": p23_best_force,
        "peak_g": p23_best_g,
        "safety": 40.0 / p23_best_g if p23_best_g > 0.0 else 0.0,
        "score": p23_best_score
    }

    if p25_best_score < 0.0:
        p25_results = None
    else:
        p25_results = {
            "cfrp": p25_best_cfrp,
            "honeycomb": p25_best_honey,
            "foam": p25_best_foam,
            "pu": p25_best_pu,
            "width": p25_best_width,
            "height": p25_best_height,
            "total_thickness": p25_best_cfrp + p25_best_honey + p25_best_foam + p25_best_pu,
            "mass": p25_best_mass,
            "energy": p25_best_energy,
            "sea": p25_best_sea,
            "force": p25_best_force,
            "peak_g": p25_best_g,
            "safety": p25_best_safety,
            "score": p25_best_score
        }

    return p23_results, p25_results


default_materials = [
    {"name": "CFRP", "density": 1600.0, "sea": 1.15},
    {"name": "Aluminium Honeycomb", "density": 80.0, "sea": 26.30},
    {"name": "Aluminium Foam", "density": 450.0, "sea": 4.77},
    {"name": "PU Foam", "density": 120.0, "sea": 9.20},
    {"name": "PVC Foam", "density": 70.0, "sea": 12.50},
    {"name": "PET Foam", "density": 110.0, "sea": 11.20},
]

def run_parameter_sweeps(opt_inputs):
    # Extracted inputs for readability
    w = opt_inputs["width"]
    h = opt_inputs["height"]
    t_val = opt_inputs["thickness"]
    dens = opt_inputs["density"]
    sea_val = opt_inputs["sea"]
    
    t_min = max(1, opt_inputs.get("t_min", 10))
    t_max = max(t_min, opt_inputs.get("t_max", 100))
    t_step = max(1, opt_inputs.get("t_step", 5))
    
    w_min = max(1, opt_inputs.get("w_min", 100))
    w_max = max(w_min, opt_inputs.get("w_max", 300))
    w_step = max(1, opt_inputs.get("w_step", 10))
    
    h_min = max(1, opt_inputs.get("h_min", 50))
    h_max = max(h_min, opt_inputs.get("h_max", 200))
    h_step = max(1, opt_inputs.get("h_step", 10))
    
    d_min = max(1, opt_inputs.get("d_min", 100))
    d_max = max(d_min, opt_inputs.get("d_max", 2000))
    d_step = max(1, opt_inputs.get("d_step", 100))

    # 1. Thickness Sweep Optimization (Program 11)
    best_mass_t = float('inf')
    best_t = None
    best_energy_t = 0.0
    for t in range(t_min, t_max + 1, t_step):
        vol = (w * h * t) / 1_000_000_000.0
        m = dens * vol
        e = sea_val * m * 1000.0
        if e >= 7350.0 and m < best_mass_t:
            best_mass_t = m
            best_t = t
            best_energy_t = e
    
    # 2. Width Sweep Optimization (Program 12)
    best_mass_w = float('inf')
    best_w = None
    best_energy_w = 0.0
    for width in range(w_min, w_max + 1, w_step):
        area = width * h
        vol = (area * t_val) / 1_000_000_000.0
        m = dens * vol
        e = sea_val * m * 1000.0
        if e >= 7350.0 and m < best_mass_w:
            best_mass_w = m
            best_w = width
            best_energy_w = e
            
    # 3. Height Sweep Optimization (Program 13)
    best_mass_h = float('inf')
    best_h = None
    best_energy_h = 0.0
    for height in range(h_min, h_max + 1, h_step):
        area = w * height
        vol = (area * t_val) / 1_000_000_000.0
        m = dens * vol
        e = sea_val * m * 1000.0
        if e >= 7350.0 and m < best_mass_h:
            best_mass_h = m
            best_h = height
            best_energy_h = e
            
    # 4. Density Sweep Optimization (Program 14)
    best_mass_d = float('inf')
    best_d = None
    best_energy_d = 0.0
    for density in range(d_min, d_max + 1, d_step):
        vol = (w * h * t_val) / 1_000_000_000.0
        m = density * vol
        e = sea_val * m * 1000.0
        if e >= 7350.0 and m < best_mass_d:
            best_mass_d = m
            best_d = density
            best_energy_d = e

    return {
        "thickness": {
            "param": "Thickness",
            "opt_val": f"{best_t:.2f} mm" if best_t is not None else "N/A",
            "mass": best_mass_t if best_t is not None else None,
            "energy": best_energy_t if best_t is not None else None,
            "status": "FEASIBLE" if best_t is not None else "NOT FEASIBLE"
        },
        "width": {
            "param": "Width",
            "opt_val": f"{best_w:.2f} mm" if best_w is not None else "N/A",
            "mass": best_mass_w if best_w is not None else None,
            "energy": best_energy_w if best_w is not None else None,
            "status": "FEASIBLE" if best_w is not None else "NOT FEASIBLE"
        },
        "height": {
            "param": "Height",
            "opt_val": f"{best_h:.2f} mm" if best_h is not None else "N/A",
            "mass": best_mass_h if best_h is not None else None,
            "energy": best_energy_h if best_h is not None else None,
            "status": "FEASIBLE" if best_h is not None else "NOT FEASIBLE"
        },
        "density": {
            "param": "Density",
            "opt_val": f"{best_d:.2f} kg/m³" if best_d is not None else "N/A",
            "mass": best_mass_d if best_d is not None else None,
            "energy": best_energy_d if best_d is not None else None,
            "status": "FEASIBLE" if best_d is not None else "NOT FEASIBLE"
        }
    }

def run_material_optimization(mat_opt_inputs, materials):
    m_dict = {m["name"]: m for m in materials}
    
    # 1. Program 15 (Material Combination)
    comb_results = []
    comb_total_mass = 0.0
    comb_total_energy = 0.0
    for i in range(1, 5):
        mat_name = mat_opt_inputs[f"mat_{i}"]
        w = mat_opt_inputs[f"w_{i}"]
        h = mat_opt_inputs[f"h_{i}"]
        t = mat_opt_inputs[f"t_{i}"]
        
        density = m_dict.get(mat_name, {}).get("density", 0.0) if mat_name in m_dict else 0.0
        sea = m_dict.get(mat_name, {}).get("sea", 0.0) if mat_name in m_dict else 0.0
        
        vol = (w * h * t) / 1_000_000_000.0
        mass = density * vol
        energy = sea * mass * 1000.0
        comb_total_mass += mass
        comb_total_energy += energy
        comb_results.append({
            "layer_num": i,
            "material": mat_name,
            "mass": mass,
            "energy": energy
        })
    comb_overall_sea = comb_total_energy / (1000.0 * comb_total_mass) if comb_total_mass > 0 else 0.0
    comb_status = "FEASIBLE DESIGN" if comb_total_energy >= 7350 else "NOT FEASIBLE"
    
    # 2. Program 16 (Layer Sequence Optimization)
    sequences = [
        [0, 1, 2, 3],
        [0, 2, 1, 3],
        [1, 0, 2, 3],
        [1, 2, 3, 0],
        [2, 1, 0, 3],
        [3, 2, 1, 0]
    ]
    seq_materials = ["CFRP", "Aluminium Honeycomb", "Aluminium Foam", "PU Foam"]
    weights = [4, 3, 2, 1]
    
    best_score_seq = -1.0
    best_seq_index = 0
    best_seq_totals = {"mass": 0.0, "energy": 0.0, "overall_sea": 0.0, "names": []}
    
    for s in range(len(sequences)):
        total_mass = 0.0
        total_energy = 0.0
        score = 0.0
        seq_details = []
        
        for i in range(4):
            m_idx = sequences[s][i]
            mat_name = seq_materials[m_idx]
            
            # Get dimensions entered for position i
            w = mat_opt_inputs[f"w_{i+1}"]
            h = mat_opt_inputs[f"h_{i+1}"]
            t = mat_opt_inputs[f"t_{i+1}"]
            
            density = m_dict.get(mat_name, {}).get("density", 0.0) if mat_name in m_dict else 0.0
            sea = m_dict.get(mat_name, {}).get("sea", 0.0) if mat_name in m_dict else 0.0
            
            vol = (w * h * t) / 1_000_000_000.0
            mass = density * vol
            energy = sea * mass * 1000.0
            
            score += sea * weights[i]
            total_mass += mass
            total_energy += energy
            seq_details.append(mat_name)
        
        if score > best_score_seq:
            best_score_seq = score
            best_seq_index = s
            best_seq_totals = {
                "mass": total_mass,
                "energy": total_energy,
                "overall_sea": total_energy / (1000.0 * total_mass) if total_mass > 0 else 0.0,
                "names": seq_details
            }
    
    # 3. Honeycomb Cell Size Optimization (Program 17)
    hc_layer = 2
    for i in range(1, 5):
        if mat_opt_inputs[f"mat_{i}"] == "Aluminium Honeycomb":
            hc_layer = i
            break
    w_hc = mat_opt_inputs[f"w_{hc_layer}"]
    h_hc = mat_opt_inputs[f"h_{hc_layer}"]
    t_hc = mat_opt_inputs[f"t_{hc_layer}"]
    vol_hc = (w_hc * h_hc * t_hc) / 1_000_000_000.0
    
    cell_sizes = [3.2, 4.8, 6.4, 9.5, 12.7, 19.0]
    dens_hc = m_dict.get("Aluminium Honeycomb", {}).get("density", 80.0) if "Aluminium Honeycomb" in m_dict else 80.0
    sea_hc = m_dict.get("Aluminium Honeycomb", {}).get("sea", 26.3) if "Aluminium Honeycomb" in m_dict else 26.3
    
    best_score_hc = -1.0
    best_cell = None
    best_mass_hc = 0.0
    best_energy_hc = 0.0
    
    for cell in cell_sizes:
        mass = dens_hc * vol_hc
        energy = sea_hc * mass * 1000.0
        stress = 250.0 / cell
        efficiency = 100.0 / cell
        score = (energy * efficiency) / (stress + 1.0)
        if score > best_score_hc:
            best_score_hc = score
            best_cell = cell
            best_mass_hc = mass
            best_energy_hc = energy
    
    # 4. Foam Density Optimization (Program 18)
    foam_layer = 3
    for i in range(1, 5):
        if mat_opt_inputs[f"mat_{i}"] == "Aluminium Foam":
            foam_layer = i
            break
    w_f = mat_opt_inputs[f"w_{foam_layer}"]
    h_f = mat_opt_inputs[f"h_{foam_layer}"]
    t_f = mat_opt_inputs[f"t_{foam_layer}"]
    vol_f = (w_f * h_f * t_f) / 1_000_000_000.0
    
    foam_densities = [200, 300, 400, 500, 600, 700]
    foam_seas = [5.60, 5.30, 5.00, 4.77, 4.40, 4.10]
    
    best_score_f = -1.0
    best_density_f = None
    best_sea_f = 0.0
    best_mass_f = 0.0
    best_energy_f = 0.0
    
    for i in range(len(foam_densities)):
        d = foam_densities[i]
        s = foam_seas[i]
        mass = d * vol_f
        energy = s * mass * 1000.0
        plateau = 0.045 * d
        score = (
            0.40 * (energy / 7350.0)
            + 0.30 * (s / 6.0)
            + 0.20 * (plateau / 30.0)
            + 0.10 * (1.0 - mass / 1.5)
        )
        if score > best_score_f:
            best_score_f = score
            best_density_f = d
            best_sea_f = s
            best_mass_f = mass
            best_energy_f = energy
            
    # 5. CFRP Ply Optimization (Program 19)
    cfrp_layer = 1
    for i in range(1, 5):
        if mat_opt_inputs[f"mat_{i}"] == "CFRP":
            cfrp_layer = i
            break
    w_c = mat_opt_inputs[f"w_{cfrp_layer}"]
    h_c = mat_opt_inputs[f"h_{cfrp_layer}"]
    t_c = mat_opt_inputs[f"t_{cfrp_layer}"]
    vol_c = (w_c * h_c * t_c) / 1_000_000_000.0
    
    laminates = [
        {"layup": "[0]8", "sea": 0.95, "stiffness": 10, "delamination": 4},
        {"layup": "[0/90]2s", "sea": 1.10, "stiffness": 9, "delamination": 6},
        {"layup": "[+45/-45]2s", "sea": 1.45, "stiffness": 6, "delamination": 10},
        {"layup": "[0/+45/-45/90]s", "sea": 1.35, "stiffness": 8, "delamination": 9},
        {"layup": "[0/45/-45/90]s", "sea": 1.30, "stiffness": 8, "delamination": 9},
        {"layup": "[0/0/+45/-45/90]s", "sea": 1.20, "stiffness": 9, "delamination": 8}
    ]
    dens_c = m_dict.get("CFRP", {}).get("density", 1600.0) if "CFRP" in m_dict else 1600.0
    
    best_score_c = -1.0
    best_layup = None
    best_sea_c = 0.0
    best_mass_c = 0.0
    best_energy_c = 0.0
    
    for lam in laminates:
        s = lam["sea"]
        stiff = lam["stiffness"]
        delam = lam["delamination"]
        mass = dens_c * vol_c
        energy = s * mass * 1000.0
        score = (
            0.40 * (energy / 7350.0)
            + 0.30 * (s / 1.50)
            + 0.20 * (stiff / 10.0)
            + 0.10 * (delam / 10.0)
        )
        if score > best_score_c:
            best_score_c = score
            best_layup = lam["layup"]
            best_sea_c = s
            best_mass_c = mass
            best_energy_c = energy

    return {
        "combination": {
            "mass": comb_total_mass,
            "energy": comb_total_energy,
            "sea": comb_overall_sea,
            "status": comb_status,
            "layers": comb_results
        },
        "sequence": {
            "best_name": " > ".join(best_seq_totals["names"]),
            "score": best_score_seq,
            "mass": best_seq_totals["mass"],
            "energy": best_seq_totals["energy"],
            "sea": best_seq_totals["overall_sea"]
        },
        "honeycomb": {
            "best_cell": best_cell,
            "score": best_score_hc,
            "mass": best_mass_hc,
            "energy": best_energy_hc
        },
        "foam": {
            "best_density": best_density_f,
            "best_sea": best_sea_f,
            "score": best_score_f,
            "mass": best_mass_f,
            "energy": best_energy_f
        },
        "cfrp": {
            "best_layup": best_layup,
            "best_sea": best_sea_c,
            "score": best_score_c,
            "mass": best_mass_c,
            "energy": best_energy_c
        }
    }

def run_crash_performance(crash_inputs, mat_opt_inputs, materials):
    # Fetch layer configurations from Material Optimization
    m_dict = {m["name"]: m for m in materials}
    layer_details = []
    total_mass = 0.0
    best_efficiency = -1.0
    best_layer_num = 1
    best_layer_material = "CFRP"
    
    energy_total = crash_inputs["energy"]
    vehicle_mass = crash_inputs["mass"]
    
    ratios = [
        crash_inputs["ratio_1"],
        crash_inputs["ratio_2"],
        crash_inputs["ratio_3"],
        crash_inputs["ratio_4"]
    ]
    
    for i in range(1, 5):
        mat_name = mat_opt_inputs[f"mat_{i}"]
        w = mat_opt_inputs[f"w_{i}"]
        h = mat_opt_inputs[f"h_{i}"]
        t = mat_opt_inputs[f"t_{i}"]
        
        density = m_dict.get(mat_name, {}).get("density", 0.0) if mat_name in m_dict else 0.0
        material_sea = m_dict.get(mat_name, {}).get("sea", 0.0) if mat_name in m_dict else 0.0
        
        vol = (w * h * t) / 1_000_000_000.0
        m = density * vol
        e = (ratios[i-1] / 100.0) * energy_total
        
        calculated_sea = e / (m * 1000.0) if m > 0 else 0.0
        efficiency = (calculated_sea / material_sea) * 100.0 if material_sea > 0 else 0.0
        
        layer_details.append({
            "layer_num": i,
            "material": mat_name,
            "mass": m,
            "energy": e,
            "calculated_sea": calculated_sea,
            "material_sea": material_sea,
            "efficiency": efficiency
        })
        
        total_mass += m
        if efficiency > best_efficiency:
            best_efficiency = efficiency
            best_layer_num = i
            best_layer_material = mat_name
    
    overall_sea = energy_total / (total_mass * 1000.0) if total_mass > 0 else 0.0
    
    # 2. Program 21 (Peak Impact Force Optimization)
    crush_distances = [40, 50, 60, 70, 80, 90, 100, 110, 120]
    peak_factors = [1.20, 1.30, 1.40, 1.50]
    
    best_score_p21 = -1.0
    p21_results = {}
    
    for d in crush_distances:
        avg_force = energy_total / (d / 1000.0)
        for f in peak_factors:
            peak_force = avg_force * f
            accel = peak_force / vehicle_mass
            peak_g = accel / 9.81
            safety = (40.0 / peak_g) if peak_g > 0.0 else 0.0
            score = 0.5 * (100000.0 / peak_force if peak_force > 0.0 else 0.0) + 0.3 * safety + 0.2 * (d / 120.0)
            
            if score > best_score_p21:
                best_score_p21 = score
                p21_results = {
                    "distance": d,
                    "factor": f,
                    "avg_force": avg_force,
                    "peak_force": peak_force,
                    "peak_g": peak_g,
                    "safety": safety,
                    "score": score
                }
    
    # 3. Program 22 (Peak Deceleration Optimization)
    best_score_p22 = -1.0
    p22_results = {}
    
    for d in crush_distances:
        avg_force = energy_total / (d / 1000.0)
        for f in peak_factors:
            peak_force = avg_force * f
            accel = peak_force / vehicle_mass
            peak_g = accel / 9.81
            injury = peak_g / 40.0
            safety = (40.0 / peak_g) if peak_g > 0.0 else 0.0
            score = 0.40 * safety + 0.30 * (1.0 - peak_g / 100.0) + 0.30 * (d / 120.0)
            
            if score > best_score_p22:
                best_score_p22 = score
                p22_results = {
                    "distance": d,
                    "factor": f,
                    "avg_force": avg_force,
                    "peak_force": peak_force,
                    "peak_g": peak_g,
                    "injury": injury,
                    "safety": safety,
                    "score": score
                }
    
    return {
        "energy_distribution": layer_details,
        "totals": {
            "mass": total_mass,
            "energy": energy_total,
            "overall_sea": overall_sea
        },
        "best_layer": {
            "num": best_layer_num,
            "material": best_layer_material,
            "efficiency": best_efficiency
        },
        "p21": p21_results,
        "p22": p22_results
    }

def run_rule_checker(checker_inputs):
    """Run Program 24 constraint checks against all 8 Formula Bharat rules."""
    passed = 0
    total_constraints = 8

    # 1. Width Check: 70 ≤ W ≤ 110 mm
    width_passed = 70.0 <= checker_inputs["width"] <= 110.0
    if width_passed: passed += 1

    # 2. Height Check: 140 ≤ H ≤ 220 mm
    height_passed = 140.0 <= checker_inputs["height"] <= 220.0
    if height_passed: passed += 1

    # 3. Total Thickness Check: 120 ≤ T ≤ 250 mm
    tot_thick = (checker_inputs["tcfrp"] + checker_inputs["thoney"]
                 + checker_inputs["tfoam"] + checker_inputs["tpu"])
    thick_passed = 120.0 <= tot_thick <= 250.0
    if thick_passed: passed += 1

    # 4. Mass Check: M ≤ 2.0 kg
    mass_passed = checker_inputs["total_mass"] <= 2.0
    if mass_passed: passed += 1

    # 5. Energy Check: E ≥ 7358 J
    energy_passed = checker_inputs["total_energy"] >= 7358.0
    if energy_passed: passed += 1

    # 6. Peak Force Check: F ≤ 80,000 N
    force_passed = checker_inputs["peak_force"] <= 80000.0
    if force_passed: passed += 1

    # 7. Peak Deceleration Check: G ≤ 40 g
    g_passed = checker_inputs["peak_g"] <= 40.0
    if g_passed: passed += 1

    # 8. Overall SEA Check: SEA ≥ 5.0 kJ/kg
    sea_passed = checker_inputs["overall_sea"] >= 5.0
    if sea_passed: passed += 1

    compliance = (passed * 100.0) / total_constraints
    status = "ACCEPTED" if passed == total_constraints else "REJECTED"

    return {
        "width": "PASS" if width_passed else "FAIL",
        "height": "PASS" if height_passed else "FAIL",
        "thickness": "PASS" if thick_passed else "FAIL",
        "tot_thick": tot_thick,
        "mass": "PASS" if mass_passed else "FAIL",
        "energy": "PASS" if energy_passed else "FAIL",
        "force": "PASS" if force_passed else "FAIL",
        "peak_g": "PASS" if g_passed else "FAIL",
        "sea": "PASS" if sea_passed else "FAIL",
        "passed_count": passed,
        "total_count": total_constraints,
        "compliance_pct": compliance,
        "status": status
    }

@app.route("/", methods=["GET", "POST"])
def index():
    materials = session.get("materials", default_materials)
    active_tab = session.get("active_tab", "module-materials")
    
    # Form 1 inputs (Geometry Designer)
    inputs = session.get("inputs", {
        "width": 200.0,
        "height": 100.0,
        "t1": 50.0,
        "t2": 40.0,
        "t3": 30.0,
        "t4": 20.0
    })
    results = session.get("results")
    if results is None:
        area_calc = inputs["width"] * inputs["height"]
        results = {
            "area": area_calc,
            "v1": area_calc * inputs["t1"],
            "v2": area_calc * inputs["t2"],
            "v3": area_calc * inputs["t3"],
            "v4": area_calc * inputs["t4"],
            "total_thickness": inputs["t1"] + inputs["t2"] + inputs["t3"] + inputs["t4"],
            "total_volume": area_calc * (inputs["t1"] + inputs["t2"] + inputs["t3"] + inputs["t4"])
        }
    
    # Form 2 inputs (Layer Builder)
    layer_inputs = session.get("layer_inputs", {
        "mat_1": "CFRP", "w_1": 200.0, "h_1": 100.0, "t_1": 50.0,
        "mat_2": "Aluminium Honeycomb", "w_2": 200.0, "h_2": 100.0, "t_2": 40.0,
        "mat_3": "Aluminium Foam", "w_3": 200.0, "h_3": 100.0, "t_3": 30.0,
        "mat_4": "PU Foam", "w_4": 200.0, "h_4": 100.0, "t_4": 20.0
    })
    layer_results = session.get("layer_results")
    totals = session.get("totals")
    if layer_results is None or totals is None:
        m_dict = {m["name"]: m for m in materials}
        layer_results = []
        total_mass = 0.0
        total_energy = 0.0
        total_area = 0.0
        
        for i in range(1, 5):
            mat_name = layer_inputs[f"mat_{i}"]
            w = layer_inputs[f"w_{i}"]
            h = layer_inputs[f"h_{i}"]
            t = layer_inputs[f"t_{i}"]
            
            density = m_dict.get(mat_name, {}).get("density", 0.0) if mat_name in m_dict else 0.0
            sea = m_dict.get(mat_name, {}).get("sea", 0.0) if mat_name in m_dict else 0.0
            
            area = w * h
            volume = area * t
            mass = volume * 1e-9 * density
            energy = mass * sea * 1000.0
            
            layer_results.append({
                "layer_num": i,
                "material": mat_name,
                "area": area,
                "volume": volume,
                "mass": mass,
                "energy": energy,
                "sea": sea
            })
            total_mass += mass
            total_energy += energy
            total_area += area
            
        for r in layer_results:
            r["area_pct"] = (r["area"] / total_area * 100.0) if total_area > 0.0 else 0.0
            r["mass_pct"] = (r["mass"] / total_mass * 100.0) if total_mass > 0.0 else 0.0
            r["energy_pct"] = (r["energy"] / total_energy * 100.0) if total_energy > 0.0 else 0.0
            
        overall_sea = total_energy / (total_mass * 1000.0) if total_mass > 0.0 else 0.0
        totals = {
            "total_mass": total_mass,
            "total_energy": total_energy,
            "overall_sea": overall_sea
        }

    # Form 3 inputs (Parameter Optimization)
    opt_inputs = session.get("opt_inputs", {
        "material": "CFRP",
        "width": 200.0,
        "height": 100.0,
        "thickness": 50.0,
        "density": 1600.0,
        "sea": 1.15,
        "t_min": 10, "t_max": 100, "t_step": 5,
        "w_min": 100, "w_max": 300, "w_step": 10,
        "h_min": 50, "h_max": 200, "h_step": 10,
        "d_min": 100, "d_max": 2000, "d_step": 100
    })
    opt_results = session.get("opt_results")
    if opt_results is None:
        opt_results = run_parameter_sweeps(opt_inputs)

    # Form 4 inputs (Material Optimization)
    mat_opt_inputs = session.get("mat_opt_inputs", {
        "mat_1": "CFRP", "w_1": 70.0, "h_1": 140.0, "t_1": 20.0,
        "mat_2": "Aluminium Honeycomb", "w_2": 80.0, "h_2": 160.0, "t_2": 70.0,
        "mat_3": "Aluminium Foam", "w_3": 90.0, "h_3": 180.0, "t_3": 60.0,
        "mat_4": "PU Foam", "w_4": 100.0, "h_4": 200.0, "t_4": 50.0
    })
    mat_opt_results = session.get("mat_opt_results")
    if mat_opt_results is None:
        mat_opt_results = run_material_optimization(mat_opt_inputs, materials)

    # Form 5 inputs (Crash Performance)
    crash_inputs = session.get("crash_inputs", {
        "energy": 7358.0,
        "mass": 300.0,
        "ratio_1": 10.0,
        "ratio_2": 40.0,
        "ratio_3": 35.0,
        "ratio_4": 15.0
    })
    crash_results = session.get("crash_results")
    if crash_results is None:
        crash_results = run_crash_performance(crash_inputs, mat_opt_inputs, materials)
    
    # Complete Optimization Results (Module 7)
    complete_opt_p23 = session.get("complete_opt_p23")
    complete_opt_p25 = session.get("complete_opt_p25")
    complete_opt_run = session.get("complete_opt_run", False)
    if not complete_opt_run:
        target_energy = float(crash_inputs.get("energy", 7358.0))
        vehicle_mass_val = float(crash_inputs.get("mass", 300.0))
        complete_opt_p23, complete_opt_p25 = run_complete_optimization(
            materials, target_energy=target_energy, vehicle_mass=vehicle_mass_val
        )
        complete_opt_run = True
        # Persist immediately so subsequent GET requests don't re-run the heavy optimization
        session["complete_opt_p23"] = complete_opt_p23
        session["complete_opt_p25"] = complete_opt_p25
        session["complete_opt_run"] = complete_opt_run

    # Rule Checker (Module 8) — declare once here; second declaration below is removed
    
    # Generate dynamic prefilled parameters if not set yet in session
    prefilled_params = {
        "width": 200.0,
        "height": 100.0,
        "tcfrp": 50.0,
        "thoney": 40.0,
        "tfoam": 30.0,
        "tpu": 20.0,
        "total_mass": 0.0,
        "total_energy": 0.0,
        "peak_force": 0.0,
        "peak_g": 0.0,
        "overall_sea": 0.0
    }
    
    if complete_opt_p25:
        prefilled_params["width"] = complete_opt_p25.get("width", 200.0)
        prefilled_params["height"] = complete_opt_p25.get("height", 100.0)
        prefilled_params["tcfrp"] = complete_opt_p25.get("cfrp", 50.0)
        prefilled_params["thoney"] = complete_opt_p25.get("honeycomb", 40.0)
        prefilled_params["tfoam"] = complete_opt_p25.get("foam", 30.0)
        prefilled_params["tpu"] = complete_opt_p25.get("pu", 20.0)
        prefilled_params["total_mass"] = complete_opt_p25.get("mass", 0.0)
        prefilled_params["total_energy"] = complete_opt_p25.get("energy", 0.0)
        prefilled_params["peak_force"] = complete_opt_p25.get("force", 0.0)
        prefilled_params["peak_g"] = complete_opt_p25.get("peak_g", 0.0)
        prefilled_params["overall_sea"] = complete_opt_p25.get("sea", 0.0)
    elif crash_results and "totals" in crash_results:
        prefilled_params["width"] = mat_opt_inputs.get("w_1", 200.0)
        prefilled_params["height"] = mat_opt_inputs.get("h_1", 100.0)
        for i in range(1, 5):
            mat_name = mat_opt_inputs.get(f"mat_{i}")
            mat_thick = mat_opt_inputs.get(f"t_{i}", 0.0)
            if mat_name == "CFRP":
                prefilled_params["tcfrp"] = mat_thick
            elif mat_name == "Aluminium Honeycomb":
                prefilled_params["thoney"] = mat_thick
            elif mat_name == "Aluminium Foam":
                prefilled_params["tfoam"] = mat_thick
            elif mat_name == "PU Foam":
                prefilled_params["tpu"] = mat_thick
        prefilled_params["total_mass"] = crash_results.get("totals", {}).get("mass", 0.0)
        prefilled_params["total_energy"] = crash_results.get("totals", {}).get("energy", 0.0)
        prefilled_params["overall_sea"] = crash_results.get("totals", {}).get("overall_sea", 0.0)
        prefilled_params["peak_force"] = crash_results.get("p21", {}).get("peak_force", 0.0)
        prefilled_params["peak_g"] = crash_results.get("p22", {}).get("peak_g", 0.0)
    elif totals:
        prefilled_params["width"] = layer_inputs.get("w_1", 200.0)
        prefilled_params["height"] = layer_inputs.get("h_1", 100.0)
        for i in range(1, 5):
            mat_name = layer_inputs.get(f"mat_{i}")
            mat_thick = layer_inputs.get(f"t_{i}", 0.0)
            if mat_name == "CFRP":
                prefilled_params["tcfrp"] = mat_thick
            elif mat_name == "Aluminium Honeycomb":
                prefilled_params["thoney"] = mat_thick
            elif mat_name == "Aluminium Foam":
                prefilled_params["tfoam"] = mat_thick
            elif mat_name == "PU Foam":
                prefilled_params["tpu"] = mat_thick
        prefilled_params["total_mass"] = totals.get("total_mass", 0.0)
        prefilled_params["total_energy"] = totals.get("total_energy", 0.0)
        prefilled_params["overall_sea"] = totals.get("overall_sea", 0.0)

    checker_inputs = session.get("checker_inputs", prefilled_params)

    # Rule Checker results — pre-calculate on GET so results are always visible
    checker_results = session.get("checker_results")
    checker_run = session.get("checker_run", False)
    if not checker_run:
        checker_results = run_rule_checker(checker_inputs)
        checker_run = True
        session["checker_results"] = checker_results
        session["checker_run"] = checker_run

    if request.method == "POST":
        form_id = request.form.get("form_id")
        
        if form_id == "add_material":
            active_tab = "module-materials"
            try:
                name = request.form.get("name", "").strip()
                density = float(request.form.get("density", 0.0))
                sea = float(request.form.get("sea", 0.0))
                if name:
                    # Check if it already exists
                    found = False
                    for m in materials:
                        if m["name"].lower() == name.lower():
                            m["density"] = density
                            m["sea"] = sea
                            found = True
                            break
                    if not found:
                        materials.append({"name": name, "density": density, "sea": sea})
            except ValueError:
                pass

        elif form_id == "delete_material":
            active_tab = "module-materials"
            name = request.form.get("name", "").strip()
            materials = [m for m in materials if m["name"].lower() != name.lower()]

        elif form_id == "geometry":
            active_tab = "module-geometry"
            try:
                inputs["width"] = float(request.form.get("width", 200.0))
                inputs["height"] = float(request.form.get("height", 100.0))
                inputs["t1"] = float(request.form.get("t1", 50.0))
                inputs["t2"] = float(request.form.get("t2", 40.0))
                inputs["t3"] = float(request.form.get("t3", 30.0))
                inputs["t4"] = float(request.form.get("t4", 20.0))
                
                # Calculations
                area = inputs["width"] * inputs["height"]
                v1 = area * inputs["t1"]
                v2 = area * inputs["t2"]
                v3 = area * inputs["t3"]
                v4 = area * inputs["t4"]
                total_thickness = inputs["t1"] + inputs["t2"] + inputs["t3"] + inputs["t4"]
                total_volume = area * total_thickness
                
                results = {
                    "area": area,
                    "v1": v1,
                    "v2": v2,
                    "v3": v3,
                    "v4": v4,
                    "total_thickness": total_thickness,
                    "total_volume": total_volume
                }
            except ValueError:
                pass
                
        elif form_id == "layers":
            active_tab = "module-layers"
            try:
                # Read Layer inputs
                for i in range(1, 5):
                    layer_inputs[f"mat_{i}"] = request.form.get(f"mat_{i}", "CFRP")
                    layer_inputs[f"w_{i}"] = float(request.form.get(f"w_{i}", 200.0))
                    layer_inputs[f"h_{i}"] = float(request.form.get(f"h_{i}", 100.0))
                    layer_inputs[f"t_{i}"] = float(request.form.get(f"t_{i}", 10.0))
                
                # Perform engineering calculations
                m_dict = {m["name"]: m for m in materials}
                layer_results = []
                total_mass = 0.0
                total_energy = 0.0
                total_area = 0.0
                
                for i in range(1, 5):
                    mat_name = layer_inputs[f"mat_{i}"]
                    w = layer_inputs[f"w_{i}"]
                    h = layer_inputs[f"h_{i}"]
                    t = layer_inputs[f"t_{i}"]
                    
                    density = m_dict.get(mat_name, {}).get("density", 0.0) if mat_name in m_dict else 0.0
                    sea = m_dict.get(mat_name, {}).get("sea", 0.0) if mat_name in m_dict else 0.0
                    
                    area = w * h
                    volume = area * t
                    mass = volume * 1e-9 * density
                    energy = mass * sea * 1000.0
                    
                    layer_results.append({
                        "layer_num": i,
                        "material": mat_name,
                        "area": area,
                        "volume": volume,
                        "mass": mass,
                        "energy": energy,
                        "sea": sea
                    })
                    total_mass += mass
                    total_energy += energy
                    total_area += area
                
                # Calculate percentages
                for r in layer_results:
                    r["area_pct"] = (r["area"] / total_area * 100.0) if total_area > 0.0 else 0.0
                    r["mass_pct"] = (r["mass"] / total_mass * 100.0) if total_mass > 0.0 else 0.0
                    r["energy_pct"] = (r["energy"] / total_energy * 100.0) if total_energy > 0.0 else 0.0
                
                overall_sea = total_energy / (total_mass * 1000.0) if total_mass > 0 else 0.0
                
                totals = {
                    "total_mass": total_mass,
                    "total_energy": total_energy,
                    "overall_sea": overall_sea
                }
            except ValueError:
                pass
        elif form_id == "optimization":
            active_tab = "module-optimization"
            try:
                # Read inputs
                opt_inputs["material"] = request.form.get("material", "CFRP")
                opt_inputs["width"] = float(request.form.get("width", 200.0))
                opt_inputs["height"] = float(request.form.get("height", 100.0))
                opt_inputs["thickness"] = float(request.form.get("thickness", 50.0))
                opt_inputs["density"] = float(request.form.get("density", 1600.0))
                opt_inputs["sea"] = float(request.form.get("sea", 1.15))
                
                opt_inputs["t_min"] = int(request.form.get("t_min", 10))
                opt_inputs["t_max"] = int(request.form.get("t_max", 100))
                opt_inputs["t_step"] = int(request.form.get("t_step", 5))
                
                opt_inputs["w_min"] = int(request.form.get("w_min", 100))
                opt_inputs["w_max"] = int(request.form.get("w_max", 300))
                opt_inputs["w_step"] = int(request.form.get("w_step", 10))
                
                opt_inputs["h_min"] = int(request.form.get("h_min", 50))
                opt_inputs["h_max"] = int(request.form.get("h_max", 200))
                opt_inputs["h_step"] = int(request.form.get("h_step", 10))
                
                opt_inputs["d_min"] = int(request.form.get("d_min", 100))
                opt_inputs["d_max"] = int(request.form.get("d_max", 2000))
                opt_inputs["d_step"] = int(request.form.get("d_step", 100))
                
                opt_results = run_parameter_sweeps(opt_inputs)
            except ValueError:
                pass

        elif form_id == "mat_optimization":
            active_tab = "module-mat-optimization"
            try:
                # Read Layer inputs
                for i in range(1, 5):
                    mat_opt_inputs[f"mat_{i}"] = request.form.get(f"mat_{i}", "CFRP")
                    mat_opt_inputs[f"w_{i}"] = float(request.form.get(f"w_{i}", 70.0))
                    mat_opt_inputs[f"h_{i}"] = float(request.form.get(f"h_{i}", 140.0))
                    mat_opt_inputs[f"t_{i}"] = float(request.form.get(f"t_{i}", 20.0))
                
                mat_opt_results = run_material_optimization(mat_opt_inputs, materials)
            except ValueError:
                pass

        elif form_id == "crash_performance":
            active_tab = "module-crash"
            try:
                # Read inputs
                crash_inputs["energy"] = float(request.form.get("energy", 7358.0))
                crash_inputs["mass"] = float(request.form.get("mass", 300.0))
                crash_inputs["ratio_1"] = float(request.form.get("ratio_1", 10.0))
                crash_inputs["ratio_2"] = float(request.form.get("ratio_2", 40.0))
                crash_inputs["ratio_3"] = float(request.form.get("ratio_3", 35.0))
                crash_inputs["ratio_4"] = float(request.form.get("ratio_4", 15.0))
                
                crash_results = run_crash_performance(crash_inputs, mat_opt_inputs, materials)
            except ValueError:
                pass

        elif form_id == "complete_optimization":
            active_tab = "module-complete-optimization"
            try:
                target_energy = float(crash_inputs.get("energy", 7358.0))
                vehicle_mass = float(crash_inputs.get("mass", 300.0))
                
                # Run optimization search space calculations
                complete_opt_p23, complete_opt_p25 = run_complete_optimization(
                    materials, target_energy=target_energy, vehicle_mass=vehicle_mass
                )
                complete_opt_run = True
            except (ValueError, TypeError):
                pass

        elif form_id == "rule_checker":
            active_tab = "module-rule-checker"
            try:
                # Read manual/override inputs from form
                checker_inputs["width"] = float(request.form.get("width", 200.0))
                checker_inputs["height"] = float(request.form.get("height", 100.0))
                checker_inputs["tcfrp"] = float(request.form.get("tcfrp", 0.0))
                checker_inputs["thoney"] = float(request.form.get("thoney", 0.0))
                checker_inputs["tfoam"] = float(request.form.get("tfoam", 0.0))
                checker_inputs["tpu"] = float(request.form.get("tpu", 0.0))
                checker_inputs["total_mass"] = float(request.form.get("total_mass", 0.0))
                checker_inputs["total_energy"] = float(request.form.get("total_energy", 0.0))
                checker_inputs["peak_force"] = float(request.form.get("peak_force", 0.0))
                checker_inputs["peak_g"] = float(request.form.get("peak_g", 0.0))
                checker_inputs["overall_sea"] = float(request.form.get("overall_sea", 0.0))
                
                checker_results = run_rule_checker(checker_inputs)
                checker_run = True
            except ValueError:
                pass

    # Save state to session
    session["active_tab"] = active_tab
    session["materials"] = materials
    session["inputs"] = inputs
    session["results"] = results
    session["layer_inputs"] = layer_inputs
    session["layer_results"] = layer_results
    session["totals"] = totals
    session["opt_inputs"] = opt_inputs
    session["opt_results"] = opt_results
    session["mat_opt_inputs"] = mat_opt_inputs
    session["mat_opt_results"] = mat_opt_results
    session["crash_inputs"] = crash_inputs
    session["crash_results"] = crash_results
    session["complete_opt_p23"] = complete_opt_p23
    session["complete_opt_p25"] = complete_opt_p25
    session["complete_opt_run"] = complete_opt_run
    session["checker_inputs"] = checker_inputs
    session["checker_results"] = checker_results
    session["checker_run"] = checker_run

    return render_template(
        "index.html",
        materials=materials,
        active_tab=active_tab,
        inputs=inputs,
        results=results,
        layer_inputs=layer_inputs,
        layer_results=layer_results,
        totals=totals,
        opt_inputs=opt_inputs,
        opt_results=opt_results,
        mat_opt_inputs=mat_opt_inputs,
        mat_opt_results=mat_opt_results,
        crash_inputs=crash_inputs,
        crash_results=crash_results,
        complete_opt_p23=complete_opt_p23,
        complete_opt_p25=complete_opt_p25,
        complete_opt_run=complete_opt_run,
        checker_inputs=checker_inputs,
        checker_results=checker_results,
        checker_run=checker_run
    )

if __name__ == "__main__":
    app.run(debug=True, port=8000)