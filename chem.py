import streamlit as st
import requests
import streamlit.components.v1 as components
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors
import html

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Chemistry Database",
    page_icon="⚗️",
    layout="wide"
)

# ---------------- CSS DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071827, #102c40, #0b1928);
    color: #eaf4ff;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background: #0c2235;
}

h1, h2, h3 {
    color: #5eead4 !important;
}

div[data-testid="stMetric"] {
    background: #15344b;
    border: 1px solid #24516a;
    border-radius: 12px;
    padding: 15px;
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

.header-box {
    background: linear-gradient(120deg, #12354d, #0e253a);
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #28617a;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- MOLECULE DATABASE ----------------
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
    "Urea": "NC(=O)N",
}

DESCRIPTIONS = {
    "Aspirin": "A widely used analgesic, anti-inflammatory and antipyretic drug.",
    "Caffeine": "A natural stimulant found in coffee, tea and several other beverages.",
    "Water": "A fundamental chemical compound essential for life.",
    "Ethanol": "An alcohol commonly used as a solvent and in alcoholic beverages.",
    "Glucose": "A simple sugar and an important energy source for living organisms.",
    "Benzene": "An aromatic hydrocarbon used as an industrial chemical building block.",
    "Methane": "The simplest hydrocarbon and a major component of natural gas.",
    "Acetone": "A common solvent used in laboratories and industrial applications.",
    "Ammonia": "A nitrogen-containing compound used in fertilizers and industrial processes.",
    "Carbon Dioxide": "A gas involved in respiration, photosynthesis and the carbon cycle.",
    "Sodium Chloride": "Common table salt, consisting of sodium and chloride ions.",
    "Ibuprofen": "A non-steroidal anti-inflammatory drug used to relieve pain and inflammation.",
    "Paracetamol": "A medicine commonly used to relieve pain and reduce fever.",
    "Vitamin C": "An antioxidant vitamin important for collagen formation and normal body functions.",
    "Urea": "A nitrogen-containing compound used in fertilizers and biological metabolism."
}

USES = {
    "Aspirin": "Pain relief, fever reduction and inflammation management.",
    "Caffeine": "Stimulant, beverages and pharmaceutical formulations.",
    "Water": "Solvent, drinking water and biological processes.",
    "Ethanol": "Solvent, disinfectant and fuel applications.",
    "Glucose": "Energy source, food and biochemical research.",
    "Benzene": "Industrial chemical synthesis and manufacturing.",
    "Methane": "Fuel and chemical feedstock.",
    "Acetone": "Cleaning, solvent and chemical synthesis.",
    "Ammonia": "Fertilizer production and refrigeration.",
    "Carbon Dioxide": "Carbonation, fire extinguishers and industrial applications.",
    "Sodium Chloride": "Food, chemical production and saline solutions.",
    "Ibuprofen": "Pain, fever and inflammation relief.",
    "Paracetamol": "Pain relief and fever reduction.",
    "Vitamin C": "Nutrition, antioxidant research and food applications.",
    "Urea": "Fertilizers, skincare and laboratory applications."
}


# ---------------- FUNCTIONS ----------------
def get_molecule(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return mol


def generate_3d(mol):
    mol3d = Chem.AddHs(mol)

    result = AllChem.EmbedMolecule(
        mol3d,
        randomSeed=42
    )

    if result == -1:
        return None

    AllChem.MMFFOptimizeMolecule(mol3d)
    return mol3d


def create_xyz(mol3d):
    conf = mol3d.GetConformer()
    atoms = mol3d.GetAtoms()

    xyz = f"{len(atoms)}\nMolecule\n"

    for atom in atoms:
        pos = conf.GetAtomPosition(atom.GetIdx())
        xyz += (
            f"{atom.GetSymbol()} "
            f"{pos.x:.4f} {pos.y:.4f} {pos.z:.4f}\n"
        )

    return xyz


def show_3d_structure(xyz_data):
    safe_xyz = html.escape(xyz_data)

    viewer_html = f"""
    <div id="viewer" style="width:100%;height:450px;
        position:relative;background:#071827;border-radius:15px;">
    </div>

    <script src="https://3dmol.org/build/3Dmol-min.js"></script>

    <script>
    let viewer = $3Dmol.createViewer(
        document.getElementById("viewer"),
        {{backgroundColor:"#071827"}}
    );

    let xyzData = `{safe_xyz}`;

    viewer.addModel(xyzData, "xyz");

    viewer.setStyle({{}}, {{
        stick: {{radius:0.18}},
        sphere: {{scale:0.25}}
    }});

    viewer.zoomTo();
    viewer.zoom(1.1);
    viewer.render();

    </script>
    """

    components.html(viewer_html, height=470)


def get_pubchem_info(name):
    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
        + requests.utils.quote(name)
        + "/property/IUPACName,InChIKey/JSON"
    )

    try:
        response = requests.get(url, timeout=8)
        if response.status_code == 200:
            return response.json()["PropertyTable"]["Properties"][0]
    except Exception:
        return None

    return None


# ---------------- SIDEBAR ----------------
st.sidebar.markdown("## ⚗️ Chemistry Database")
st.sidebar.markdown("---")

selected_molecule = st.sidebar.selectbox(
    "Select a molecule",
    list(MOLECULES.keys())
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔬 About this website")
st.sidebar.write(
    "Explore chemical molecules, their molecular "
    "properties, SMILES notation and 3D structures."
)

st.sidebar.markdown(
    "### 🧪 Molecular Explorer"
)


# ---------------- MAIN HEADER ----------------
st.markdown("""
<div class="header-box">
    <h1>⚗️ Chemistry Database</h1>
    <p style="font-size:18px;color:#d0e8f7;">
        Explore molecules, chemical properties, SMILES notation
        and interactive molecular structures.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- MOLECULE PROCESSING ----------------
smiles = MOLECULES[selected_molecule]
mol = get_molecule(smiles)

if mol is None:
    st.error("Invalid molecule structure.")
    st.stop()

mol3d = generate_3d(mol)

if mol3d is None:
    st.error("Unable to generate a 3D structure for this molecule.")
    st.stop()

xyz_data = create_xyz(mol3d)

formula = rdMolDescriptors.CalcMolFormula(mol)
mol_weight = Descriptors.MolWt(mol)
num_atoms = mol.GetNumAtoms()
num_bonds = mol.GetNumBonds()
logp = Descriptors.MolLogP(mol)


# ---------------- MOLECULE TITLE ----------------
st.markdown(f"## 🧬 {selected_molecule}")

st.markdown(
    f'<div class="info-box">'
    f'<b>Selected Molecule:</b> {selected_molecule}'
    f'</div>',
    unsafe_allow_html=True
)


# ---------------- LAYOUT ----------------
left, right = st.columns([1.35, 1], gap="large")


# ---------------- 3D STRUCTURE ----------------
with left:
    st.markdown("### 🧊 3D Molecular Structure")

    show_3d_structure(xyz_data)

    st.caption(
        "Drag to rotate the molecule and scroll to zoom. "
        "The 3D model is generated using RDKit and displayed "
        "with 3Dmol.js."
    )


# ---------------- DETAILS ----------------
with right:
    st.markdown("### 📋 Molecular Properties")

    st.metric("Molecular Formula", formula)
    st.metric("Molecular Weight", f"{mol_weight:.2f} g/mol")
    st.metric("Atoms (without H)", num_atoms)
    st.metric("Bonds", num_bonds)
    st.metric("LogP", f"{logp:.2f}")

    st.markdown("### 📖 Description")

    st.markdown(
        f'<div class="info-box">'
        f'{DESCRIPTIONS.get(selected_molecule, "No description available.")}'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown("### ⚙️ Uses")

    st.markdown(
        f'<div class="info-box">'
        f'{USES.get(selected_molecule, "No uses available.")}'
        f'</div>',
        unsafe_allow_html=True
    )


# ---------------- SMILES ----------------
st.markdown("---")
st.markdown("### 🧾 SMILES Notation")

st.markdown(
    f'<div class="smiles-box">{smiles}</div>',
    unsafe_allow_html=True
)

st.code(smiles, language="text")

st.download_button(
    label="📥 Download SMILES",
    data=smiles,
    file_name=f"{selected_molecule.replace(' ', '_')}.txt",
    mime="text/plain"
)


# ---------------- PUBCHEM ----------------
st.markdown("---")
st.markdown("### 🌐 External Chemical Database")

with st.expander("View PubChem information"):
    pubchem_data = get_pubchem_info(selected_molecule)

    if pubchem_data:
        st.write("**IUPAC Name:**", pubchem_data.get("IUPACName", "N/A"))
        st.write("**InChI Key:**", pubchem_data.get("InChIKey", "N/A"))

        cid = pubchem_data.get("CID")

        if cid:
            st.markdown(
                f"[Open molecule on PubChem]"
                f"(https://pubchem.ncbi.nlm.nih.gov/compound/{cid})"
            )
        else:
            st.markdown(
                f"[Search molecule on PubChem]"
                f"(https://pubchem.ncbi.nlm.nih.gov/#query={selected_molecule})"
            )
    else:
        st.write(
            "PubChem information could not be retrieved "
            "at the moment. You can search for this molecule "
            "directly on PubChem."
        )

        st.markdown(
            f"[Search on PubChem]"
            f"(https://pubchem.ncbi.nlm.nih.gov/#query={selected_molecule})"
        )


# ---------------- FOOTER ----------------
st.markdown("---")

st.markdown("""
<div style="text-align:center;color:#93b4c8;padding:10px;">
    ⚗️ Chemistry Database | Molecular Explorer<br>
    Built with Python, Streamlit and RDKit
</div>
""", unsafe_allow_html=True)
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
    "Explore chemical molecules, molecular properties, "
    "SMILES notation and 3D structures."
)
# ---------------- ABOUT PAGE ----------------
if page == "ℹ️ About":

    st.markdown("""
    <div class="header-box">
        <h1>ℹ️ About Chemistry Database</h1>
        <p style="font-size:18px;color:#d0e8f7;">
            Discover the world of molecules through an interactive
            chemical database.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ## 🧪 About the Website

    The Chemistry Database is an interactive educational website
    designed to explore chemical molecules and their properties
    in a simple and engaging way.

    This platform allows users to discover different molecules,
    visualize their three-dimensional structures, understand
    their chemical properties and explore their SMILES notation.

    Using an interactive molecular viewer, users can rotate,
    zoom and examine molecular structures in 3D, making chemistry
    easier to understand and explore.
    """)

    st.markdown("---")

    st.markdown("## 🎯 Purpose of the Website")

    st.markdown("""
    - Explore chemical molecules and their structures.
    - Visualize molecules in interactive 3D.
    - Learn molecular formulas and molecular weights.
    - Understand SMILES chemical notation.
    - Discover descriptions and common applications of molecules.
    - Support chemistry learning and scientific exploration.
    """)

    st.markdown("---")

    st.markdown("## ⚙️ Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### 🧊 3D Structure Viewer

        Interactive molecular models that users can rotate
        and zoom to understand molecular geometry.
        """)

        st.markdown("""
        ### 🧾 SMILES Notation

        Displays the SMILES representation of each molecule
        for chemical identification and computational use.
        """)

    with col2:
        st.markdown("""
        ### 📋 Chemical Properties

        Shows molecular formula, molecular weight, atom count,
        bond count and LogP.
        """)

        st.markdown("""
        ### 🌐 PubChem Integration

        Provides access to additional chemical information
        from the PubChem database.
        """)

    st.markdown("---")

    st.markdown("## 🛠️ Technologies Used")

    st.markdown("""
    - **Python** – Main programming language.
    - **Streamlit** – Web application framework.
    - **RDKit** – Molecular processing and 3D coordinate generation.
    - **3Dmol.js** – Interactive 3D molecular visualization.
    - **PubChem** – External chemical information.
    """)

    st.markdown("---")

    st.markdown("""
    <div style="
        background:linear-gradient(135deg,#12354d,#0e253a);
        padding:30px;
        border-radius:18px;
        border:1px solid #28617a;
        text-align:center;
    ">
        <h2 style="color:#5eead4;">👨‍💻 Developed By</h2>
        <h1 style="color:white;">Irfan Ahmed</h1>
        <p style="color:#d0e8f7;font-size:17px;">
            Developer of Chemistry Database
        </p>
        <p style="color:#93b4c8;">
            Built with Python, Streamlit and chemistry tools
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
