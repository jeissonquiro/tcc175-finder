import streamlit as st
import os
import base64
from pdf_searcher import search_part_number_in_pdf
import streamlit as st

# --- PROTECCIÓN CON CONTRASEÑA ---
def check_password():
    if st.session_state.get("authenticated"):
        return True
    
    st.title("🔐 TCC175 Finder - GBS Colombia")
    st.markdown("Ingresa la clave de acceso para continuar")
    pwd = st.text_input("Contraseña:", type="password")
    
    if st.button("Entrar"):
        if pwd == "GBS2026":  # puedes cambiar esta clave
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("❌ Contraseña incorrecta")
    return False

if not check_password():
    st.stop()
    
# ── Configuración de página ──────────────────────────────────────────────────
st.set_page_config(
    page_title="TCCC 175 Certificate Finder",
    page_icon="📄",
    layout="centered"
)

st.markdown("""
    <style>
        .stButton>button {
            background-color: #0066CC;
            color: white;
            border-radius: 8px;
            padding: 0.5em 2em;
            font-size: 16px;
        }
        .result-card {
            background: white;
            border-left: 5px solid #0066CC;
            padding: 1em;
            margin: 0.5em 0;
            border-radius: 6px;
            box-shadow: 0 1px 4px rgba(0,0,0,0.1);
        }
    </style>
""", unsafe_allow_html=True)

# ── Encabezado ───────────────────────────────────────────────────────────────
st.title("📄 TCCC 175 Certificate Finder")
st.markdown("**Logistics Tool — SLB Global Business Services**")
st.markdown("Ingresa un Part Number para encontrar su certificado TCCC 175.")
st.divider()

# ── Carpeta de certificados ───────────────────────────────────────────────────
CERT_FOLDER = os.path.join(os.path.dirname(__file__), "certificados")

# ── Input ────────────────────────────────────────────────────────────────────
part_number = st.text_input(
    "🔢 Part Number",
    placeholder="Ej: 1432",
    max_chars=50
).strip()

search_btn = st.button("🔍 Buscar Certificado")

# ── Búsqueda ─────────────────────────────────────────────────────────────────
if search_btn:
    if not part_number:
        st.warning("⚠️ Por favor ingresa un Part Number antes de buscar.")
    else:
        # Listar PDFs en la carpeta local
        pdf_files = [
            f for f in os.listdir(CERT_FOLDER)
            if f.lower().endswith(".pdf")
        ]

        if not pdf_files:
            st.error("❌ No se encontraron PDFs en la carpeta 'certificados'.")
            st.stop()

        st.info(f"🔎 Buscando **{part_number}** en {len(pdf_files)} certificados...")

        found_files = []
        progress = st.progress(0, text="Analizando certificados...")

        for i, filename in enumerate(pdf_files):
            filepath = os.path.join(CERT_FOLDER, filename)
            with open(filepath, "rb") as f:
                pdf_bytes = f.read()

            if search_part_number_in_pdf(pdf_bytes, part_number):
                found_files.append({
                    "name":  filename,
                    "bytes": pdf_bytes
                })

            progress.progress(
                (i + 1) / len(pdf_files),
                text=f"Revisando {i+1} de {len(pdf_files)} certificados..."
            )

        progress.empty()
        st.divider()

        # ── Resultados ────────────────────────────────────────────────────────
        if not found_files:
            st.error(f"❌ No se encontró certificado con Part Number **{part_number}**.")
            st.markdown("💡 Verifica que el número esté escrito correctamente.")

        elif len(found_files) == 1:
            result = found_files[0]
            st.success("✅ ¡Certificado encontrado!")
            st.markdown(
                f"<div class='result-card'>📄 <strong>{result['name']}</strong></div>",
                unsafe_allow_html=True
            )
            st.download_button(
                label="⬇️ Descargar PDF",
                data=result["bytes"],
                file_name=result["name"],
                mime="application/pdf"
            )
            with st.expander("👁️ Vista previa del certificado"):
                b64 = base64.b64encode(result["bytes"]).decode()
                st.markdown(
                    f'<iframe src="data:application/pdf;base64,{b64}" '
                    f'width="100%" height="600px"></iframe>',
                    unsafe_allow_html=True
                )

        else:
            st.warning(
                f"⚠️ Se encontraron **{len(found_files)} certificados** "
                f"con ese Part Number:"
            )
            for idx, result in enumerate(found_files):
                st.markdown(
                    f"<div class='result-card'>📄 <strong>{idx+1}. {result['name']}</strong></div>",
                    unsafe_allow_html=True
                )
                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        label=f"⬇️ Descargar #{idx+1}",
                        data=result["bytes"],
                        file_name=result["name"],
                        mime="application/pdf",
                        key=f"dl_{idx}"
                    )

# ── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<center><small>TCCC 175 Finder — SLB Logistics · GBS Colombia · 2026</small></center>",
    unsafe_allow_html=True)