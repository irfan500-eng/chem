
import streamlit as st
import requests
import py3Dmol
import streamlit.components.v1 as components
from urllib.parse import quote

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Chemistry Molecule Database",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 Chemistry Molecule Database")
st.caption("Explore chemical molecules, structures and applications")

# -------------------------------
# MOLECULE USES DATABASE
# -------------------------------

molecule_uses = {
    "water": "Used for drinking, cleaning, agriculture and laboratory experiments.",
    "ethanol": "Used as a solvent, in sanitizers and in chemical industries.",
    "methane": "Used as a fuel for cooking, heating and electricity generation.",
    "benzene": "Used as an industrial chemical raw material.",
    "glucose": "An important source of energy for living organisms.",
    "aspirin": "Used as a medicine for pain and fever.",
    "ammonia": "Used in fertilizers and industrial chemical production.",
    "carbon dioxide": "Used in carbonated drinks, fire extinguishers and refrigeration."
}

# -------------------------------
# FETCH MOLECULE INFORMATION
# -------------------------------

def get_molecule(name):

    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/"
        f"compound/name/{quote(name)}/property/"
        "IUPACName,MolecularFormula,MolecularWeight,"
        "CanonicalSMILES,IsomericSMILES/JSON"
    )

    response = requests.get(url, timeout=20)

    if response.status_code != 200:
        return None

    data = response.json()

    return data["PropertyTable"]["Properties"][0]


# -------------------------------
# FETCH 3D STRUCTURE
# -------------------------------

def get_3d_structure(cid):

    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/"
        f"compound/cid/{cid}/record/SDF"
        "?record_type=3d"
    )

    response = requests.get(url, timeout=30)

    if response.status_code != 200:
        return None

    return response.text


# -------------------------------
# DISPLAY 3D MODEL
# -------------------------------

def show_3d(sdf):

    view = py3Dmol.view(
        width=800,
        height=500
    )

    view.addModel(sdf, "sdf")

    view.setStyle({
        "stick": {},
        "sphere": {"scale": 0.3}
    })

    view.setBackgroundColor("#FFFFFF")
    view.zoomTo()

    components.html(
        view._make_html(),
        height=520,
        scrolling=False
    )


# -------------------------------
# SEARCH INTERFACE
# -------------------------------

st.sidebar.header("🔍 Search Molecule")

search_name = st.sidebar.text_input(
    "Enter molecule name",
    placeholder="Example: Water"
)

st.sidebar.markdown("### Example molecules")

examples = [
    "Water",
    "Ethanol",
    "Methane",
    "Benzene",
    "Glucose",
    "Aspirin",
    "Ammonia",
    "Carbon dioxide"
]

selected = st.sidebar.selectbox(
    "Choose a molecule",
    ["Select"] + examples
)

if selected != "Select":
    search_name = selected

# -------------------------------
# MAIN APPLICATION
# -------------------------------

if search_name:

    try:
        with st.spinner("Searching PubChem database..."):

            molecule = get_molecule(search_name)

        if molecule:

            name = search_name.lower()
            cid = molecule["CID"]

            st.success("Molecule found successfully!")

            # MOLECULAR DETAILS

            st.header("📋 Molecular Information")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Molecular Formula",
                molecule.get("MolecularFormula", "N/A")
            )

            col2.metric(
                "Molecular Weight",
                str(molecule.get("MolecularWeight", "N/A"))
            )

            col3.metric(
                "PubChem CID",
                str(cid)
            )

            st.write(
                "**IUPAC Name:**",
                molecule.get("IUPACName", "N/A")
            )

            # SMILES NOTATION

            st.header("🧬 SMILES Notation")

            st.write("**Canonical SMILES:**")

            smiles = molecule.get("CanonicalSMILES", "N/A")

            st.code(smiles, language="text")

            st.write("**Isomeric SMILES:**")

            st.code(
                molecule.get("IsomericSMILES", "N/A"),
                language="text"
            )

            # 3D STRUCTURE

            st.header("🔬 3D Molecular Structure")

            sdf = get_3d_structure(cid)

            if sdf:
                show_3d(sdf)
                st.caption(
                    "You can rotate and zoom the 3D molecular model."
                )
            else:
                st.warning(
                    "A 3D structure is not available for this molecule."
                )

            # MOLECULE USES

            st.header("⚗️ Molecule Uses")

            use = molecule_uses.get(
                name,
                "Uses information is not included in the local database."
            )

            st.info(use)

            # PUBCHEM LINK

            st.link_button(
                "View on PubChem",
                f"https://pubchem.ncbi.nlm.nih.gov/compound/{cid}"
            )

        else:
            st.error("Molecule not found. Check the spelling.")

    except requests.RequestException:
        st.error(
            "Unable to connect to PubChem. "
            "Check your internet connection."
        )

    except Exception as e:
        st.error(f"Something went wrong: {e}")

else:

    st.info(
        "Enter a molecule name in the sidebar "
        "to explore its chemical information."
    )

    st.header("Welcome to Chemistry Database")

    st.write(
        "Search for chemical compounds and explore "
        "their molecular formulas, SMILES notation, "
        "3D structures and applications."
    )

    st.subheader("Available example molecules")

    st.write(", ".join(examples))

st.divider()

st.caption(
    "Chemistry Molecule Database | Powered by Python, "
    "Streamlit and PubChem"
)
