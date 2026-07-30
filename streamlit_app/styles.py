import streamlit as st


def load_css():

    st.markdown("""
    <style>

    /* Main App */
    .stApp{
        background-color:#f7f9fc;
    }

    /* Hide Streamlit Branding */
    #MainMenu {visibility:hidden;}
    footer {visibility:hidden;}
    header {visibility:hidden;}

    /* Sidebar */
    section[data-testid="stSidebar"]{
        background:#1e293b;
    }

    section[data-testid="stSidebar"] *{
        color:white;
    }

    /* Metric Cards */
    div[data-testid="metric-container"]{

        background:white;

        border-radius:14px;

        padding:18px;

        border:1px solid #e6e6e6;

        box-shadow:0px 3px 12px rgba(0,0,0,0.08);

    }

    div[data-testid="metric-container"]:hover{

        transform:translateY(-3px);

        transition:0.2s;

    }

    /* DataFrame */

    div[data-testid="stDataFrame"]{

        border-radius:12px;

        border:1px solid #ddd;

    }

    /* Buttons */

    .stButton>button{

        border-radius:10px;

        border:none;

        background:#2563eb;

        color:white;

        padding:0.6rem 1.2rem;

    }

    .stDownloadButton>button{

        border-radius:10px;

        background:#059669;

        color:white;

        border:none;

    }

    /* Charts */

    div[data-testid="stPlotlyChart"]{

        background:white;

        padding:10px;

        border-radius:15px;

        box-shadow:0px 3px 10px rgba(0,0,0,.08);

        margin-bottom:15px;

    }

    h1,h2,h3{

        color:#1f2937;

    }

    </style>

    """, unsafe_allow_html=True)