import json
import streamlit as st
import pandas as pd
import plotly.express as px
from openai import OpenAI

# ---------------- Load Results ----------------
with open("resume_scoring_results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

# ---------------- Page Setup ----------------
st.set_page_config(
    page_title="Resume Relevance Dashboard",
    layout="wide",
    page_icon="📄"
)

# --- Warm & cute color palette ---
PRIMARY_COLOR = "#d9867f"     # Warm coral pink
SECONDARY_COLOR = "#f2d1c9"   # Soft peach
ACCENT_COLOR = "#f7ede2"      # Creamy off-white
TEXT_COLOR = "#5a3e36"        # Warm brown text

# --- Inject custom CSS ---
st.markdown(
    f"""
    <style>
        body {{
            background-color: {ACCENT_COLOR};
            color: {TEXT_COLOR};
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        .css-1d391kg {{
            padding-top: 1rem;
            padding-bottom: 1rem;
        }}
        .stButton>button {{
            background-color: {PRIMARY_COLOR};
            color: white;
            border-radius: 12px;
            padding: 0.5rem 1.5rem;
            font-weight: 600;
            transition: background-color 0.3s ease;
        }}
        .stButton>button:hover {{
            background-color: #bf726a;
            color: white;
        }}
        .stFileUploader > div {{
            background-color: {SECONDARY_COLOR};
            padding: 15px;
            border-radius: 12px;
            border: 1.5px solid #e1b9b0;
        }}
        .stTextInput > div > input {{
            border-radius: 10px;
            border: 1.5px solid #e1b9b0;
            padding: 0.5rem;
        }}
        .stSelectbox > div > div {{
            border-radius: 10px;
            border: 1.5px solid #e1b9b0;
            padding: 0.5rem;
        }}
        h1, h2, h3 {{
            color: {PRIMARY_COLOR};
            font-weight: 700;
        }}
        .streamlit-expanderHeader {{
            font-weight: 600 !important;
            color: {TEXT_COLOR} !important;
        }}
        hr {{
            border: 1px solid #e1b9b0;
            margin: 1rem 0;
        }}
    </style>
    """,
    unsafe_allow_html=True
)

# --- Title ---
st.markdown(f"<h1 style='text-align:center;'>Resume Relevance Dashboard</h1>", unsafe_allow_html=True)
st.markdown("---")

# --- Filter Section ---
col1, col2 = st.columns([1, 2])

with col1:
    verdict_filter = st.selectbox(
        "Filter by Verdict", 
        ["All", "High", "Medium", "Low"]
    )
with col2:
    search_skill = st.text_input("Search by Skill")

# ---------------- Filter and Prepare Data ----------------
filtered_results = results.copy()
if verdict_filter != "All":
    filtered_results = [r for r in filtered_results if r["verdict"] == verdict_filter]

df = pd.DataFrame(filtered_results)

if search_skill:
    df = df[df.apply(
        lambda x: search_skill.lower() in ' '.join(
            x.get('matched_must_have', []) + x.get('matched_nice_to_have', [])
        ).lower(),
        axis=1
    )]

df = df.sort_values(by="final_score", ascending=False)

# ---------------- OpenAI API ----------------
openai_api_key = st.secrets.get("openai_api_key", None)
if not openai_api_key:
    st.warning("OpenAI API key is missing! Add it to Streamlit secrets to enable suggestions.")
else:
    client = OpenAI(api_key=openai_api_key)

def generate_suggestions(resume_name, missing_skills):
    if not missing_skills:
        return "All required skills are matched."
    prompt = (
        f"Candidate {resume_name} is missing the following skills: "
        f"{', '.join(missing_skills)}. "
        "Suggest actionable steps to improve these skills."
    )
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ Error generating suggestions: {str(e)}"

# ---------------- Visual Analysis ----------------

st.subheader("Visual Analysis")

if not df.empty:
    # Final Score Bar Chart
    fig_score = px.bar(
        df,
        x="resume_name",
        y="final_score",
        color="verdict",
        title="Final Score per Resume",
        labels={"resume_name": "Resume", "final_score": "Score"},
        color_discrete_map={"High": "#7bb661", "Medium": "#eebc63", "Low": "#d97369"},
        template="plotly_white"
    )
    fig_score.update_layout(
        plot_bgcolor=ACCENT_COLOR,
        paper_bgcolor=ACCENT_COLOR,
        font_color=TEXT_COLOR,
        title_font_size=22,
        title_x=0.5,
    )
    st.plotly_chart(fig_score, use_container_width=True)
    st.markdown("Bar chart showing the final relevance score of each resume based on hard and semantic skill matching.")

    # Verdict Distribution Pie Chart
    verdict_counts = df['verdict'].value_counts().reset_index()
    verdict_counts.columns = ['Verdict', 'Count']
    fig_pie = px.pie(
        verdict_counts,
        values='Count',
        names='Verdict',
        title='Verdict Distribution',
        color='Verdict',
        color_discrete_map={"High": "#7bb661", "Medium": "#eebc63", "Low": "#d97369"},
        template="plotly_white"
    )
    fig_pie.update_layout(
        plot_bgcolor=ACCENT_COLOR,
        paper_bgcolor=ACCENT_COLOR,
        font_color=TEXT_COLOR,
        title_font_size=22,
        title_x=0.5,
    )
    st.plotly_chart(fig_pie, use_container_width=True)
    st.markdown("Pie chart displaying the distribution of resumes by verdict (High, Medium, Low).")

    # Matched vs Missing Skills Bar Chart
    chart_df = pd.DataFrame({
        "resume_name": df["resume_name"],
        "matched_count": df.apply(lambda r: len(r.get('matched_must_have', [])) + len(r.get('matched_nice_to_have', [])), axis=1),
        "missing_count": df["missing_skills"].apply(len)
    })
    fig_bar = px.bar(
        chart_df.melt(id_vars="resume_name", value_vars=["matched_count", "missing_count"], 
                      var_name="Skill Status", value_name="Count"),
        x="resume_name",
        y="Count",
        color="Skill Status",
        barmode="group",
        title="Matched vs Missing Skills per Resume",
        labels={"resume_name": "Resume", "Count": "Number of Skills", "Skill Status": "Skill Status"},
        color_discrete_map={"matched_count": "#7bb661", "missing_count": "#d97369"},
        template="plotly_white"
    )
    fig_bar.update_layout(
        plot_bgcolor=ACCENT_COLOR,
        paper_bgcolor=ACCENT_COLOR,
        font_color=TEXT_COLOR,
        title_font_size=22,
        title_x=0.5,
    )
    st.plotly_chart(fig_bar, use_container_width=True)
    st.markdown("Bar chart comparing the number of matched and missing skills for each resume.")

else:
    st.warning("No resumes to visualize. Adjust filters or upload more data.")

# ---------------- Display Resume Cards ----------------
st.subheader("📂 Resume Details")

verdict_color = {"High": "#7bb661", "Medium": "#eebc63", "Low": "#d97369"}

for _, r in df.iterrows():
    with st.expander(f"{r['resume_name']} | Final Score: {r['final_score']} | Verdict: {r['verdict']}"):

        matched_must = r.get('matched_must_have', [])
        matched_nice = r.get('matched_nice_to_have', [])
        matched_all = matched_must + matched_nice
        missing_skills = r.get('missing_skills', [])

        # Basic Scores
        st.write(f"**Hard Score:** {r.get('hard_score', 'N/A')}")
        st.write(f"**Semantic Score:** {r.get('semantic_score', 'N/A')}")

        # Matched Skills Section
        st.markdown("### ✅ Matched Skills")
        if matched_all:
            st.markdown(
                f"<span style='color:green'>{', '.join(matched_all)}</span>",
                unsafe_allow_html=True
            )
        else:
            st.write("No matched skills.")

        # Missing Skills Section
        st.markdown("### ❌ Missing (Mismatched) Skills")
        if missing_skills:
            st.markdown(
                f"<span style='color:#d97369'>{', '.join(missing_skills)}</span>",
                unsafe_allow_html=True
            )
        else:
            st.write("No missing skills.")

        # AI Suggestions
        if missing_skills:
            if openai_api_key:
                suggestion = generate_suggestions(r['resume_name'], missing_skills)
                st.markdown(f"**Suggested Improvements:** {suggestion}")
            else:
                st.info("🔑 Add OpenAI API key to generate suggestions.")
        else:
            st.write("**Suggested Improvements:** None")

        # Verdict Badge
        st.markdown(
            f"**Verdict:** <span style='color:{verdict_color.get(r['verdict'], TEXT_COLOR)}; font-weight:bold'>{r['verdict']}</span>",
            unsafe_allow_html=True
        )
        st.markdown("---")

# ---------------- Download Filtered Results ----------------
csv = df.to_csv(index=False)
st.download_button(
    label="Download Filtered Resumes as CSV",
    data=csv,
    file_name="filtered_resumes.csv",
    mime="text/csv"
)

# ---------------- Sidebar Summary ----------------
st.sidebar.title("Summary")
total = len(df)
high = len(df[df['verdict'] == "High"])
medium = len(df[df['verdict'] == "Medium"])
low = len(df[df['verdict'] == "Low"])

st.sidebar.markdown(f"""
<div style="color: {TEXT_COLOR}; font-weight: 600; font-size: 1.1rem;">
    Total Resumes Displayed: {total}<br>
    <span style="color: #7bb661;">● High: {high}</span><br>
    <span style="color: #eebc63;">● Medium: {medium}</span><br>
    <span style="color: #d97369;">● Low: {low}</span>
</div>
""", unsafe_allow_html=True)
