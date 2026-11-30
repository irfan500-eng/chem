import streamlit as st
import requests
import streamlit.components.v1 as components
import html

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Chemistry Database",
    page_icon="⚗️",
    layout="wide"
)

# ---------------- STYLING ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071827, #102c40, #0b1928);
    color: #eaf4ff;
}
.block-container {
    padding-top: 1.5rem;
}
[data-testid="stSidebar"] {
    background: #0c2235;
}
h1, h2, h3 {
    color: #5eead4 !important;
}
.header-box {
    background: linear-gradient(120deg, #12354d, #0e253a);
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #28617a;
    margin-bottom: 20px;
}
.info-box {
    background: #122d42;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #26516b;
    margin-bottom: 10px;
}
.smiles-box {
    background: #071522;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #34748a;
    color: #5eead4;
    overflow-wrap: anywhere;
}
div[data-testid="stMetric"] {
    background: #15344b;
    border: 1px solid #24516a;
    border-radius: 12px;
    padding: 15px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------
MOLECULES = {
    "Aspirin": "CC(=O)OC1=CC=CC=C1C(=O)O",
    "Caffeine": "Cn1c(=O)c2c(ncn2C)n(C)c1=O",
    "Water": "O",
    "Ethanol": "CCO",
    "Glucose": "C(C1C(C(C(C(O1)O)O)O)O)O",
    "Benzene": "C1=CC=CC=C1",
    "Methane": "C",
    "Acetone": "CC(=O)C",
    "Ammonia": "N",
    "Carbon Dioxide": "O=C=O",
    "Sodium Chloride": "[Na+].[Cl-]",
    "Ibuprofen": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
    "Paracetamol": "CC(=O)NC1=CC=C(O)C=C1",
    "Vitamin C": "C1C(C(C(C(O1)O)O)O)OC(=O)C=CC(=O)O",
    "Urea": "NC(=O)N"
}

DESCRIPTIONS = {
    "Aspirin": "A widely used analgesic, anti-inflammatory and antipyretic drug.",
    "Caffeine": "A natural stimulant found in coffee, tea and several other beverages.",
    "Water": "A fundamental chemical compound essential for life.",
    "Ethanol": "An alcohol commonly used as a solvent and in industrial applications.",
    "Glucose": "A simple sugar and an important energy source for living organisms.",
    "Benzene": "An aromatic hydrocarbon used as an industrial chemical building block.",
    "Methane": "The simplest hydrocarbon and a major component of natural gas.",
    "Acetone": "A common solvent used in laboratories and industrial applications.",
    "Ammonia": "A nitrogen-containing compound used in fertilizers and industry.",
    "Carbon Dioxide": "A gas involved in respiration, photosynthesis and the carbon cycle.",
    "Sodium Chloride": "Common table salt, consisting of sodium and chloride ions.",
    "Ibuprofen": "A medicine used to relieve pain and inflammation.",
    "Paracetamol": "A medicine commonly used to relieve pain and reduce fever.",
    "Vitamin C": "An antioxidant vitamin important for collagen formation.",
    "Urea": "A nitrogen-containing compound used in fertilizers and biological metabolism."
}

USES = {
    "Aspirin": "Pain relief, fever reduction and inflammation management.",
    "Caffeine": "Stimulant, beverages and pharmaceutical formulations.",
    "Water": "Solvent, drinking water and biological processes.",
    "Ethanol": "Solvent, disinfectant and fuel applications.",
    "Glucose": "Energy source, food and biochemical research.",
    "Benzene": "Industrial chemical synthesis.",
    "Methane": "Fuel and chemical feedstock.",
    "Acetone": "Cleaning, solvent and chemical synthesis.",
    "Ammonia": "Fertilizer production and refrigeration.",
    "Carbon Dioxide": "Carbonation and industrial applications.",
    "Sodium Chloride": "Food, chemical production and saline solutions.",
    "Ibuprofen": "Pain, fever and inflammation relief.",
    "Paracetamol": "Pain relief and fever reduction.",
    "Vitamin C": "Nutrition and antioxidant applications.",
    "Urea": "Fertilizers, skincare and laboratory applications."
}


# ---------------- PUBCHEM FUNCTIONS ----------------
@st.cache_data(ttl=3600)
def get_pubchem_data(name):
    base = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"

    try:
        prop_url = (
            base + requests.utils.quote(name)
            + "/property/MolecularFormula,MolecularWeight,IUPACName,InChIKey/JSON"
        )

        response = requests.get(prop_url, timeout=15)
        response.raise_for_status()

        properties = response.json()["PropertyTable"]["Properties"][0]
        cid = properties["CID"]

        # Fetch 3D structure
        sdf_url = (
            f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/"
            f"cid/{cid}/SDF?record_type=3d"
        )

        sdf_response = requests.get(sdf_url, timeout=20)

        sdf_data = None
        if sdf_response.status_code == 200:
            sdf_data = sdf_response.text

        return properties, sdf_data, cid

    except Exception:
        return None, None, None


# ---------------- 3D VIEWER ----------------
def show_structure(sdf_data):
    if not sdf_data:
        st.warning(
            "A 3D structure could not be retrieved from PubChem "
            "for this molecule."
        )
        return

    safe_sdf = html.escape(sdf_data)

    viewer_html = f"""
    <div id="viewer" style="
        width:100%;
        height:480px;
        position:relative;
        background:#071827;
        border-radius:15px;">
    </div>

    <script src="https://3dmol.org/build/3Dmol-min.js"></script>

    <script>
    let viewer = $3Dmol.createViewer(
        document.getElementById("viewer"),
        {{backgroundColor:"#071827"}}
    );

    let sdfData = `{safe_sdf}`;

    viewer.addModel(sdfData, "sdf");

    viewer.setStyle({{}}, {{
        stick: {{radius:0.18}},
        sphere: {{scale:0.25}}
    }});

    viewer.zoomTo();
    viewer.zoom(1.1);
    viewer.render();

    </script>
    """

    components.html(viewer_html, height=500)


# ---------------- SIDEBAR ----------------
st.sidebar.markdown("## ⚗️ Chemistry Database")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["🧪 Molecule Database", "ℹ️ About"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔬 Chemical Explorer")
st.sidebar.write(
    "Explore molecules, their structures and properties."
)


# ---------------- ABOUT PAGE ----------------
if page == "ℹ️ About":

    st.markdown("""
    <div class="header-box">
        <h1>ℹ️ About Chemistry Database</h1>
        <p style="font-size:18px;color:#d0e8f7;">
            Explore the fascinating world of molecules
            through an interactive chemical database.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ## 🧪 About the Website

    Chemistry Database is an interactive educational website
    created to make exploring molecules and chemical information
    easier, more visual and more engaging.

    Users can explore various chemical compounds, visualize
    their three-dimensional structures, understand their
    chemical properties and view their SMILES notation.

    The website combines interactive visualization with
    chemical information to support students, learners and
    chemistry enthusiasts.
    """)

    st.markdown("---")

    st.markdown("## 🎯 Purpose")

    st.markdown("""
    - Explore different chemical molecules.
    - Visualize molecular structures in 3D.
    - Understand molecular formulas and molecular weights.
    - Explore SMILES notation.
    - Learn about the applications of chemical compounds.
    - Support chemistry education and exploration.
    """)

    st.markdown("---")

    st.markdown("## ⚙️ Website Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### 🧊 3D Molecular Viewer

        Interactive molecular structures that users can
        rotate and zoom.
        """)

        st.markdown("""
        ### 🧾 SMILES Notation

        Displays the chemical SMILES representation
        of selected molecules.
        """)

    with col2:
        st.markdown("""
        ### 📋 Chemical Details

        Displays molecular formula, molecular weight
        and IUPAC name.
        """)

        st.markdown("""
        ### 🌐 PubChem Integration

        Retrieves chemical information and molecular
        structures from PubChem.
        """)

    st.markdown("---")

    st.markdown("## 🛠️ Technologies Used")

    st.markdown("""
    - Python
    - Streamlit
    - PubChem API
    - 3Dmol.js
    - HTML and CSS
    """)

    st.markdown("---")

    st.markdown("""
    <div style="
        background:linear-gradient(135deg,#12354d,#0e253a);
        padding:30px;
        border-radius:18px;
        border:1px solid #28617a;
        text-align:center;">
        <h2 style="color:#5eead4;">👨‍💻 Developed By</h2>
        <h1 style="color:white;">Irfan Ahmed</h1>
        <p style="color:#d0e8f7;font-size:17px;">
            Developer of Chemistry Database
        </p>
        <p style="color:#93b4c8;">
            Built using Python and modern chemical visualization tools.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""
    <div style="text-align:center;color:#93b4c8;">
        ⚗️ Chemistry Database<br>
        Exploring molecules, one structure at a time.
    </div>
    """, unsafe_allow_html=True)

    st.stop()


# ---------------- MAIN DATABASE PAGE ----------------
st.markdown("""
<div class="header-box">
    <h1>⚗️ Chemistry Database</h1>
    <p style="font-size:18px;color:#d0e8f7;">
        Explore molecules, chemical properties, SMILES notation
        and interactive molecular structures.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- MOLECULE SELECTOR ----------------
selected_molecule = st.selectbox(
    "🔍 Select a molecule",
    list(MOLECULES.keys())
)

smiles = MOLECULES[selected_molecule]

st.markdown(f"## 🧬 {selected_molecule}")

# Retrieve PubChem information
with st.spinner("Retrieving chemical information and 3D structure..."):
    properties, sdf_data, cid = get_pubchem_data(selected_molecule)


# ---------------- MAIN LAYOUT ----------------
left, right = st.columns([1.35, 1], gap="large")

with left:
    st.markdown("### 🧊 3D Molecular Structure")
    show_structure(sdf_data)

    st.caption(
        "Drag to rotate and scroll to zoom the molecular structure."
    )

with right:
    st.markdown("### 📋 Molecular Properties")

    if properties:
        st.metric(
            "Molecular Formula",
            properties.get("MolecularFormula", "N/A")
        )

        st.metric(
            "Molecular Weight",
            str(properties.get("MolecularWeight", "N/A")) + " g/mol"
        )

        st.markdown("### 🧪 IUPAC Name")

        st.markdown(
            f'<div class="info-box">'
            f'{html.escape(properties.get("IUPACName", "N/A"))}'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("### 🔑 InChI Key")

        st.markdown(
            f'<div class="info-box">'
            f'{html.escape(properties.get("InChIKey", "N/A"))}'
            f'</div>',
            unsafe_allow_html=True
        )

    else:
        st.warning("Could not retrieve chemical properties from PubChem.")

    st.markdown("### 📖 Description")

    st.markdown(
        f'<div class="info-box">'
        f'{html.escape(DESCRIPTIONS.get(selected_molecule, "No description available."))}'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown("### ⚙️ Common Uses")

    st.markdown(
        f'<div class="info-box">'
        f'{html.escape(USES.get(selected_molecule, "No uses available."))}'
        f'</div>',
        unsafe_allow_html=True
    )


# ---------------- SMILES SECTION ----------------
st.markdown("---")
st.markdown("### 🧾 SMILES Notation")

st.markdown(
    f'<div class="smiles-box">{html.escape(smiles)}</div>',
    unsafe_allow_html=True
)

st.code(smiles, language="text")

st.download_button(
    label="📥 Download SMILES",
    data=smiles,
    file_name=f"{selected_molecule.replace(' ', '_')}_SMILES.txt",
    mime="text/plain"
)


# ---------------- PUBCHEM LINK ----------------
st.markdown("---")
st.markdown("### 🌐 PubChem Database")

if cid:
    st.markdown(
        f"[Open {selected_molecule} on PubChem]"
        f"(https://pubchem.ncbi.nlm.nih.gov/compound/{cid})"
    )
else:
    st.markdown(
        f"[Search {selected_molecule} on PubChem]"
        f"(https://pubchem.ncbi.nlm.nih.gov/#query={selected_molecule})"
    )


# ---------------- FOOTER ----------------
st.markdown("---")

st.markdown("""
<div style="text-align:center;color:#93b4c8;padding:10px;">
    ⚗️ Chemistry Database<br>
    Developed by Irfan Ahmed
</div>
""", unsafe_allow_html=True)
