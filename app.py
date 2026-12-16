import streamlit as st
import os
import base64
from pdf_searcher import search_part_number_in_pdf

# ── DEBE SER LO PRIMERO SIEMPRE ──────────────────────────────────────────────
st.set_page_config(
    page_title="TCCC 175 Certificate Finder",
    page_icon="📄",
    layout="centered"
)

# ── ESTILOS SLB ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Fondo general */
    .stApp {
        background-color: #F5F5F5;
    }

    /* Header top bar */
    .slb-header {
        background-color: #003B6F;
        padding: 1.2em 2em;
        border-radius: 10px;
        margin-bottom: 1.5em;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .slb-header h1 {
        color: white;
        font-size: 22px;
        margin: 0;
    }
    .slb-badge {
        background-color: #0066CC;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }

    /* Botón principal */
    .stButton>button {
        background-color: #0066CC;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6em 2.5em;
        font-size: 15px;
        font-weight: bold;
        transition: background-color 0.3s;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #003B6F;
        color: white;
    }

    /* Input */
    .stTextInput>div>div>input {
        border: 2px solid #0066CC;
        border-radius: 8px;
        font-size: 15px;
        padding: 0.5em;
    }
    .stTextInput>div>div>input:focus {
        border-color: #003B6F;
        box-shadow: 0 0 0 2px rgba(0,102,204,0.2);
    }

    /* Tarjeta de resultado */
    .result-card {
        background: white;
        border-left: 6px solid #0066CC;
        padding: 1em 1.5em;
        margin: 0.5em 0;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        font-size: 15px;
        color: #1A1A1A;
    }

    /* Footer */
    .slb-footer {
        background-color: #003B6F;
        color: white;
        padding: 0.8em;
        border-radius: 8px;
        text-align: center;
        font-size: 12px;
        margin-top: 2em;
    }

    /* Login card */
    .login-card {
        background: white;
        padding: 2.5em;
        border-radius: 12px;
        box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        margin: 3em auto;
        max-width: 420px;
        border-top: 6px solid #0066CC;
    }
</style>
""", unsafe_allow_html=True)

# --- PROTECCIÓN CON CONTRASEÑA ---
def check_password():
    if st.session_state.get("authenticated"):
        return True

    st.markdown("""
    <div class='login-card'>
        <div style='text-align:center; margin-bottom:1em;'>
            <span style='font-size:40px;'>🔐</span>
            <h2 style='color:#003B6F; margin:0;'>TCC175 Finder</h2>
            <p style='color:#666; font-size:13px;'>SLB Global Business Services · Colombia</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    pwd = st.text_input("Contraseña de acceso:", type="password", placeholder="Ingresa tu clave...")

    if st.button("🔓 Entrar"):
        if pwd == "GBS2026":
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("❌ Contraseña incorrecta. Intenta de nuevo.")
    return False

if not check_password():
    st.stop()

# ── HEADER SLB ────────────────────────────────────────────────────────────────
st.markdown("""
<div class='slb-header'>
    <h1>📄 TCCC 175 Certificate Finder</h1>
    <span class='slb-badge'>GBS Colombia</span>
</div>
""", unsafe_allow_html=True)

st.markdown("Ingresa un **Part Number** para encontrar su certificado TCCC 175.")
st.divider()

# ── Carpeta de certificados ───────────────────────────────────────────────────
CERT_FOLDER = os.path.join(os.path.dirname(__file__), "certificados")

# ── Input ─────────────────────────────────────────────────────────────────────
part_number = st.text_input(
    "🔢 Part Number",
    placeholder="Ej: 1432",
    max_chars=50
).strip()

search_btn = st.button("🔍 Buscar Certificado")

# ── Búsqueda ──────────────────────────────────────────────────────────────────
if search_btn:
    if not part_number:
        st.warning("⚠️ Por favor ingresa un Part Number antes de buscar.")
    else:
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
                    "name": filename,
                    "bytes": pdf_bytes
                })
            progress.progress(
                (i + 1) / len(pdf_files),
                text=f"Revisando {i+1} de {len(pdf_files)} certificados..."
            )

        progress.empty()
        st.divider()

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

# ── FOOTER SLB ────────────────────────────────────────────────────────────────
st.markdown("""
<div class='slb-footer'>
    📄 TCCC 175 Finder &nbsp;|&nbsp; SLB Logistics &nbsp;|&nbsp; GBS Colombia &nbsp;|&nbsp; 2026
</div>
""", unsafe_allow_html=True)