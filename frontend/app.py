import os
import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()


# API address
API_URL =  os.getenv("API_URL")

if not API_URL:
    raise ValueError("API_URL is missing. Check your .env file.")

PREDICT_URL =  f"{API_URL.rstrip("/")}/predict"






# page configuration

st.set_page_config(
    page_title="Titanic Survival Predictor",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: linear-gradient(135deg, #081526, #102b45);
    font-family: 'Inter', sans-serif;
    color: white;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #102b45, #1b4965);
    padding: 35px;
    border-radius: 18px;
    border: 1px solid #31546c;
    margin-bottom: 25px;
}

.hero h1 {
    color: #f5c76b;
    font-size: 38px;
    font-weight: 800;
}

.hero p {
    color: #d5e2ec;
    font-size: 16px;
}

.section-title {
    color: #f5c76b;
    font-size: 21px;
    font-weight: 700;
    margin-bottom: 15px;
}

div[data-testid="stForm"] {
    background: #102b45;
    padding: 25px;
    border-radius: 16px;
    border: 1px solid #31546c;
}

.stButton > button {
    background: #e9b949;
    color: #102033;
    font-weight: 700;
    border: none;
    border-radius: 9px;
    min-height: 45px;
    width: 100%;
}

.stButton > button:hover {
    background: #ffd477;
    color: #102033;
}

div[data-testid="stMetric"] {
    background: #102b45;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #31546c;
}

.footer {
    text-align: center;
    color: #91a9bb;
    font-size: 12px;
    margin-top: 50px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HERO SECTION ----------------

st.markdown("""
<div class="hero">
    <h1>🚢 Titanic Survival Predictor</h1>
    <p>
        Explore the factors that influenced passenger survival
        aboard the RMS Titanic.
        Enter passenger information to generate a prediction
        using a Machine Learning model.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- INFORMATION CARDS ----------------

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Prediction Engine", "Machine Learning")

with col2:
    st.metric("API Framework", "FastAPI")

with col3:
    st.metric("Interface", "Streamlit")


st.divider()


# ---------------- PASSENGER FORM ----------------

st.markdown(
    '<p class="section-title">👤 Passenger Information</p>',
    unsafe_allow_html=True
)

with st.form("passenger_form"):

    col1, col2 = st.columns(2)

    with col1:
        pclass = st.selectbox(
            "Passenger Class",
            [1, 2, 3],
            format_func=lambda x: {
                1: "1st Class",
                2: "2nd Class",
                3: "3rd Class"
            }[x]
        )

        sex = st.selectbox(
            "Gender",
            ["male", "female"]
        )

        age = st.number_input(
            "Age",
            min_value=0.0,
            max_value=100.0,
            value=25.0
        )

        sibsp = st.number_input(
            "Siblings / Spouses",
            min_value=0,
            max_value=10,
            value=0
        )

    with col2:
        parch = st.number_input(
            "Parents / Children",
            min_value=0,
            max_value=10,
            value=0
        )

        fare = st.number_input(
            "Ticket Fare",
            min_value=0.0,
            value=30.0
        )

        embarked = st.selectbox(
            "Port of Embarkation",
            ["S", "C", "Q"],
            format_func=lambda x: {
                "S": "Southampton",
                "C": "Cherbourg",
                "Q": "Queenstown"
            }[x]
        )

        cabin = st.text_input(
            "Cabin (Optional)",
            placeholder="e.g. C85"
        )

    submitted = st.form_submit_button(
        "🚀 Predict Passenger Survival"
    )


# ---------------- API PREDICTION ----------------

if submitted:

    passenger_data = {
        "Pclass": pclass,
        "Sex": sex,
        "Age": age,
        "SibSp": sibsp,
        "Parch": parch,
        "Fare": fare,
        "Cabin": cabin if cabin.strip() else None,
        "Embarked": embarked
    }

    try:
        with st.spinner("Analyzing passenger information..."):

            response = requests.post(
                PREDICT_URL,
                json=passenger_data,
                timeout=30
            )

            response.raise_for_status()

            result = response.json()

        st.session_state["prediction_result"] = result
        st.session_state["passenger_data"] = passenger_data

    except requests.exceptions.RequestException as error:

        st.error(f"API connection error: {error}")

    except (ValueError, KeyError) as error:

        st.error(f"Invalid prediction response: {error}")


# ---------------- DISPLAY RESULTS ----------------

if "prediction_result" in st.session_state:

    result = st.session_state["prediction_result"]
    passenger = st.session_state["passenger_data"]

    st.divider()

    st.markdown(
        '<p class="section-title">📊 Prediction Results</p>',
        unsafe_allow_html=True
    )

    prediction = int(result["prediction"])

    if prediction == 1:

        st.success(
            "🎉 The model predicts that this passenger would have survived!"
        )

    else:

        st.error(
            "The model predicts that this passenger would not have survived."
        )

    # Show probability only if the API returns it.
    probability = result.get(
        "survival_probability",
        result.get("probability")
    )

    if probability is not None:

        probability = float(probability)

        if 0 <= probability <= 1:
            probability *= 100

        st.metric(
            "Estimated Survival Probability",
            f"{probability:.2f}%"
        )

        st.progress(
            max(0.0, min(1.0, probability / 100))
        )

    with st.expander("View Passenger Details"):

        st.write({
            "Passenger Class": passenger["Pclass"],
            "Gender": passenger["Sex"],
            "Age": passenger["Age"],
            "Siblings / Spouses": passenger["SibSp"],
            "Parents / Children": passenger["Parch"],
            "Fare": passenger["Fare"],
            "Cabin": passenger["Cabin"],
            "Embarked": passenger["Embarked"]
        })


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    Titanic Survival Prediction Project |
    Powered by Python, Streamlit & FastAPI
</div>
""", unsafe_allow_html=True)
