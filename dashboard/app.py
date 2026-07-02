



# # dashboard/app.py


# dashboard/app.py
import streamlit as st
from importlib import import_module
import os

st.set_page_config(page_title="VvE Energy Dashboard", layout="wide", initial_sidebar_state="expanded")

# Basic styling (optional)
st.markdown(
    """
    <style>
    .stApp { background-color: #f7fbfc; }
    .block-container { padding-top: 1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Pages available (module path under pages/)
PAGES = {
    "Living Unit": "pages.lower_level",
    "City Level": "pages.city_level",
    "Province Level": "pages.province_level", 
}

st.sidebar.title("Navigation")
selection = st.sidebar.radio("Go to", list(PAGES.keys()), index=0)

# dynamic import and run
page_module = import_module(PAGES[selection])
page_module.run()



# import streamlit as st
# from importlib import import_module
# import os

# st.set_page_config(page_title="VvE Energy Dashboard", layout="wide", initial_sidebar_state="expanded")

# # Basic styling (optional)
# st.markdown(
#     """
#     <style>
#     .stApp { background-color: #f7fbfc; }
#     .block-container { padding-top: 1rem; }
#     </style>
#     """,
#     unsafe_allow_html=True,
# )

# # Pages available (module path under pages/)
# PAGES = {
#     "Lower Level (Living Units)": "pages.lower_level",
#     "Province Level": "pages.province_level",  # optional, use your existing code
# }

# st.sidebar.title("Navigation")
# selection = st.sidebar.radio("Go to", list(PAGES.keys()), index=0)

# # dynamic import and run
# page_module = import_module(PAGES[selection])
# page_module.run()
