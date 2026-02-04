import streamlit as st
import xml.etree.ElementTree as ET
import pandas as pd
from io import BytesIO

# Namespaces voor UBL
NS = {
    'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2',
    'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'
}

def process_ubls(uploaded_files):
    results = []
    for uploaded_file in uploaded_files:
        try:
            tree = ET.parse(uploaded_file)
            root = tree.getroot()
            
            # Zoek naar PayableRoundingAmount onder LegalMonetaryTotal
            rounding_node = root.find('.//cac:LegalMonetaryTotal/cbc:PayableRoundingAmount', NS)
            
            if rounding_node is not None:
                results.append({
                    "Bestandsnaam": uploaded_file.name,
                    "Afrondingsbedrag": float(rounding_node.text),
                    "Valuta": rounding_node.get('currencyID', 'EUR')
                })
        except Exception as e:
            st.error(f"Fout bij verwerken van {uploaded_file.name}: {e}")
    return results

# --- Streamlit Interface ---
st.set_page_config(page_title="UBL Afronding Checker", layout="centered")

st.title("📂 UBL Afronding Extractor")
st.write("Upload je UBL-bestanden (.xml) om afrondingsverschillen te vinden.")

# 1. Upload sectie
uploaded_files = st.file_uploader("Kies UBL bestanden", type="xml", accept_multiple_files=True)

if uploaded_files:
    st.info(f"{len(uploaded_files)} bestanden geselecteerd.")
    
    # 2. Startknop
    if st.button("🚀 Start Analyse"):
        data = process_ubls(uploaded_files)
        
        if data:
            df = pd.DataFrame(data)
            st.success(f"Analyse voltooid! {len(df)} bestanden met afronding gevonden.")
            
            # Toon tabel
            st.dataframe(df, use_container_width=True)
            
            # 3. Excel Download
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Afrondingen')
            
            st.download_button(
                label="📥 Download resultaten als Excel",
                data=output.getvalue(),
                file_name="ubl_afrondingen.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.warning("Geen <PayableRoundingAmount> gevonden in de geüploade bestanden.")