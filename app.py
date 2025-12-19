import streamlit as st

# --- APP CONFIGURATION ---
st.set_page_config(page_title="NCCN Cervical Cancer Guide", page_icon="🎗️", layout="wide")

# --- CSS STYLING FOR BETTER UI ---
st.markdown("""
    <style>
    .stAlert { border-radius: 10px; }
    .main-header { font-size: 2.5rem; color: #2E86C1; font-weight: bold; }
    .sub-header { font-size: 1.5rem; color: #117864; font-weight: bold; margin-top: 20px;}
    </style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown('<div class="main-header">NCCN Cervical Cancer Decision Support</div>', unsafe_allow_html=True)
st.markdown("**Based on NCCN Guidelines Version 2.2026**")
st.warning("⚠️ **Disclaimer:** This tool is for educational/demonstration purposes only. It does not replace professional clinical judgment.")

# --- SIDEBAR: PATIENT INPUTS ---
st.sidebar.header("1. Patient Profile")

# A. Demographics
age = st.sidebar.number_input("Patient Age", min_value=10, max_value=100, value=45)
if age < 35:
    st.sidebar.info("ℹ️ Guideline Note: Consider HIV testing for younger patients.")

# B. Operability & Fertility
st.sidebar.markdown("---")
st.sidebar.subheader("Treatment Goals & Status")
perf_status = st.sidebar.selectbox("Performance Status (ECOG)", 
                                   ["0 - Fully Active", "1 - Restricted physically", "2 - Ambulatory >50%", "3 - Confined >50%", "4 - Completely disabled"])
comorbidities = st.sidebar.checkbox("Significant Comorbidities? (Cardiac/Pulmonary contraindications to surgery)")
fertility_desire = st.sidebar.radio("Fertility Sparing Desired?", ["No", "Yes"])

# Determine Medical Operability
is_operable = True
if "3" in perf_status or "4" in perf_status or comorbidities:
    is_operable = False
    st.sidebar.error("🚨 Patient flagged as MEDICALLY INOPERABLE due to status/comorbidities.")

# --- MAIN PAGE: TUMOR FEATURES & STAGING ---
st.markdown('<div class="sub-header">2. Tumor Features & Staging</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    histology = st.selectbox("Histology (Tissue Type)", 
                             ["Squamous Cell Carcinoma", 
                              "Adenocarcinoma (Usual Type)", 
                              "Adenocarcinoma (Gastric Type)", 
                              "Small Cell Neuroendocrine (NECC)"])
    
    tumor_size_cat = st.selectbox("Tumor Size Category", 
                                  ["Microscopic (IA)", 
                                   "Visible ≤ 2 cm (IB1)", 
                                   "Visible 2–4 cm (IB2)", 
                                   "Visible > 4 cm (IB3)",
                                   "Extension to Upper Vagina (IIA)",
                                   "Parametrial Invasion (IIB)",
                                   "Pelvic Sidewall / Hydronephrosis (III)"])

with col2:
    lvsi = st.checkbox("Lymphovascular Space Invasion (LVSI)?")
    if tumor_size_cat == "Microscopic (IA)":
        depth = st.slider("Depth of Invasion (mm)", 0.0, 10.0, 1.0, 0.1)
    else:
        depth = 10.0 # Default >5mm for visible tumors

    st.markdown("**Metastatic Workup:**")
    nodes_pelvic = st.checkbox("Positive Pelvic Lymph Nodes?")
    nodes_para = st.checkbox("Positive Para-aortic Lymph Nodes?")
    distant_mets = st.checkbox("Distant Metastasis (IVB)?")

# --- LOGIC ENGINE: CALCULATE STAGE ---
stage = "Unknown"

if distant_mets:
    stage = "IVB"
elif nodes_para or nodes_pelvic:
    stage = "IIIC (Node Positive)" 
elif "Hydronephrosis" in tumor_size_cat:
    stage = "IIIA/IIIB"
elif "Parametrial" in tumor_size_cat:
    stage = "IIB"
elif "Upper Vagina" in tumor_size_cat:
    stage = "IIA"
elif "Visible > 4 cm" in tumor_size_cat:
    stage = "IB3"
elif "Visible 2–4 cm" in tumor_size_cat:
    stage = "IB2"
elif "Visible ≤ 2 cm" in tumor_size_cat:
    stage = "IB1"
elif "Microscopic" in tumor_size_cat:
    if depth <= 3:
        stage = "IA1"
    elif depth <= 5:
        stage = "IA2"
    else:
        stage = "IB1"

st.metric(label="Calculated Clinical Stage (FIGO 2018)", value=f"Stage {stage}")

# --- TREATMENT DECISION TREE ---
st.markdown("---")
st.markdown('<div class="sub-header">3. Recommended Treatment Plan</div>', unsafe_allow_html=True)

# LOGIC BRANCHES

# 1. Distant Metastasis
if stage == "IVB":
    st.error("### Systemic Therapy (Palliative)")
    st.write("**Standard of Care:** Platinum/Paclitaxel + Bevacizumab + Pembrolizumab")
    st.info("💡 **Clinical Pearl:** Check PD-L1 status. If CPS ≥ 1, Pembrolizumab is Category 1.")
    st.write("Consider Palliative Radiation for bleeding/pain control.")

# 2. Advanced / Node Positive
elif "IIIC" in stage or stage in ["IIIA/IIIB", "IIB", "IB3", "IIA"]:
    # Check if IIA is small enough for surgery, otherwise chemorad
    if stage == "IIA" and "Visible ≤ 4 cm" in tumor_size_cat:
         st.warning("### Option A: Radical Surgery")
         st.write("**Radical Hysterectomy + Lymphadenectomy**")
    
    st.success("### Primary Treatment: Chemoradiation")
    st.write("**Protocol:**")
    st.markdown("- **EBRT:** Pelvic External Beam Radiation")
    st.markdown("- **Chemo:** Concurrent Cisplatin-based chemotherapy")
    st.markdown("- **Boost:** Brachytherapy")
    
    if "IIIC" in stage:
         st.write("For Para-aortic node involvement: Extend radiation field to Para-aortic region.")
    
    if stage in ["III", "IVA"]:
        st.info("💡 **New Guideline:** Consider adding Pembrolizumab (Category 1) to Chemoradiation.")

# 3. Early Stage (IA - IB2)
else:
    # FERTILITY SPARING PATHWAY
    if fertility_desire == "Yes":
        st.header("🤰 Fertility Sparing Pathway")
        
        # Exclusion Criteria
        if histology in ["Small Cell Neuroendocrine (NECC)", "Adenocarcinoma (Gastric Type)"]:
            st.error(f"❌ **STOP:** {histology} is high-risk and NOT suitable for fertility sparing.")
            st.write("Proceed to Radical Hysterectomy or Chemoradiation.")
        elif stage == "IB3":
             st.error("❌ **STOP:** Tumor >4cm is generally not suitable for fertility sparing.")
        else:
            # IA1 No LVSI
            if stage == "IA1" and not lvsi:
                st.success("**Recommendation:** Cone Biopsy")
                st.write("- Must have negative margins.")
                st.write("- Observation is acceptable if margins are clear.")
            # IA1 + LVSI or IA2 or IB1
            elif (stage == "IA1" and lvsi) or stage == "IA2" or stage == "IB1":
                st.success("**Recommendation:** Radical Trachelectomy")
                st.write("- **Plus:** Pelvic Lymph Node Assessment (Sentinel Lymph Node Mapping preferred).")
            # IB2
            elif stage == "IB2":
                st.warning("**Recommendation:** Abdominal Radical Trachelectomy")
                st.write("- **Category 2B Evidence:** Discuss higher recurrence risk with patient.")
                st.write("- Pelvic Lymphadenectomy required.")

    # NON-FERTILITY PATHWAY
    else:
        st.header("🏥 Standard Curative Pathway")
        
        if not is_operable:
            st.error("**Patient is Medically Inoperable**")
            st.write("**Definitive Radiation Therapy:** EBRT + Brachytherapy ± Chemotherapy.")
        
        else:
            # IA1 No LVSI
            if stage == "IA1" and not lvsi:
                st.success("**Recommendation:** Extrafascial Hysterectomy (Type A)")
                st.write("*Note: Ovaries may be preserved in pre-menopausal patients.*")
            
            # IA1+LVSI, IA2, IB1, IB2
            elif stage in ["IA1", "IA2", "IB1", "IB2"]:
                st.success("**Recommendation:** Radical Hysterectomy (Type B or C)")
                st.write("- **Plus:** Pelvic Lymphadenectomy (or SLN Mapping).")
                st.write("- **SLN Mapping:** Best utilized for tumors < 2cm.")
                
                if stage == "IB2":
                    st.info("⚠️ **Alternative:** Definitive Pelvic Chemoradiation is also a Category 1 option for Stage IB2.")

# --- FOOTER ---
st.markdown("---")
st.caption("App generated for clinical decision support prototyping.")