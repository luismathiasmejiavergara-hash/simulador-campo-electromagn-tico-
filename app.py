"""Main Streamlit entrypoint for the electromagnetic loss simulator."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from pages import simulator


APP_DIR = Path(__file__).resolve().parent
APP_NAME = "Simulador de Perdidas EM"


def load_css() -> None:
    """Inject the custom interface theme."""

    css_path = APP_DIR / "assets" / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def main() -> None:
    st.set_page_config(
        page_title=APP_NAME,
        page_icon=":material/electric_bolt:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    load_css()
    simulator.render()


if __name__ == "__main__":
    main()
