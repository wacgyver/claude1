#!/usr/bin/env python3
from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from vpd_to_usr import ProcessOptions, process_vpd_file


st.set_page_config(page_title="VPD Processor", layout="wide")
st.title("Valeport VPD -> USR")
st.caption("Manuell prosessering med preview og eksport.")

uploaded = st.file_uploader("Last opp .vpd", type=["vpd"])
if not uploaded:
    st.info("Velg en .vpd-fil for å starte.")
    st.stop()

col1, col2, col3 = st.columns(3)
with col1:
    match_existing = st.checkbox("Match existing output", value=True)
    use_unesco_depth = st.checkbox("Use UNESCO depth", value=False)
with col2:
    conductivity_threshold = st.number_input(
        "Conductivity threshold", min_value=0.0, value=20.0, step=0.1
    )
    min_depth = st.number_input("Min depth", min_value=0.0, value=1.0, step=0.1)
with col3:
    interval = st.number_input("Depth interval", min_value=0.1, value=0.75, step=0.05)
    latitude = st.number_input("Latitude", min_value=-90.0, max_value=90.0, value=60.0)

if st.button("Prosesser fil", type="primary"):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        input_path = tmp_dir / uploaded.name
        usr_path = tmp_dir / f"{Path(uploaded.name).stem}_SVP.usr"
        pdf_path = tmp_dir / f"{Path(uploaded.name).stem}_SVP_QA.pdf"
        input_path.write_bytes(uploaded.getvalue())

        options = ProcessOptions(
            conductivity_threshold=conductivity_threshold,
            min_depth=min_depth,
            interval=interval,
            match_existing=match_existing,
            use_unesco_depth=use_unesco_depth,
            latitude=latitude,
            report_pdf=pdf_path,
        )
        rows = process_vpd_file(input_path, usr_path, options)
        st.success(f"Ferdig. Genererte {rows} punkter.")

        usr_text = usr_path.read_text(encoding="utf-8")
        st.download_button(
            "Last ned USR",
            data=usr_text,
            file_name=usr_path.name,
            mime="text/plain",
        )

        pdf_bytes = pdf_path.read_bytes()
        st.download_button(
            "Last ned QA PDF",
            data=pdf_bytes,
            file_name=pdf_path.name,
            mime="application/pdf",
        )

        st.subheader("USR preview")
        st.code("\n".join(usr_text.splitlines()[:20]), language="text")
