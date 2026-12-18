from pathlib import Path
import re
import sqlite3
from datetime import date

import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "it_roles.csv"
DB_PATH = BASE_DIR / "careerpath_ai.db"

st.set_page_config(page_title="CareerPath AI", page_icon="🧭", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f6f9fc; color: #19283d; }
.block-container { max-width: 1180px; padding-top: 1.6rem; }
[data-testid="stSidebar"] { background: #14233d; }
[data-testid="stSidebar"] * { color: #f8fafc !important; }
div[data-testid="stMetric"] { background: white; padding: 15px; border: 1px solid #e4ebf1; border-radius: 14px; }
div.stButton > button { border-radius: 10px; font-weight: 700; }
.hero { padding: 30px 34px; border-radius: 22px; color: white; background: linear-gradient(115deg,#14233d,#20506b 68%,#0d9488); margin-bottom: 22px; }
.hero h1 { color: white !important; font-family: Manrope,sans-serif; font-size: 2.35rem; margin: 0 0 8px; }
.hero p { color: #e2edf8; font-size: 1.05rem; margin: 0; }
.tile { background: white; border: 1px solid #e2eaf0; border-radius: 16px; padding: 20px; min-height: 150px; }
.tile h3 { margin-top: 0; }
.note { color: #63748a; font-size: .88rem; }
</style>
""", unsafe_allow_html=True)

ROLES = pd.read_csv(DATA_PATH)

def db_init():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT, candidate_path TEXT, education TEXT,
            target_role TEXT, skills TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT, target_role TEXT, company TEXT,
            status TEXT, applied_on TEXT
        )""")

def save_profile(name, path, education, role, skills):
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            "INSERT INTO profiles(candidate_name,candidate_path,education,target_role,skills) VALUES(?,?,?,?,?)",
            (name, path, education, role, skills)
        )

def save_application(name, role, company, status):
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            "INSERT INTO applications(candidate_name,target_role,company,status,applied_on) VALUES(?,?,?,?,?)",
            (name, role, company, status, str(date.today()))
        )

def text_terms(text):
    stop = {"the","and","for","with","from","that","this","your","you","are","our","will","have","has","into","using","work","role","job","years","year","ability","experience","strong","good","skills","skill","team","business","including","their","they","what","how","can","should","must","required","preferred","about"}
    return {w for w in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", (text or "").lower()) if w not in stop}

def compare_resume_to_jd(resume, jd):
    if not resume.strip() or not jd.strip():
        return None
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([resume, jd])
    similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0, 0]) * 100
    resume_terms, jd_terms = text_terms(resume), text_terms(jd)
    overlap = sorted(resume_terms & jd_terms)
    missing = sorted(jd_terms - resume_terms)
    return round(similarity, 1), overlap, missing[:30]

db_init()

st.sidebar.title("🧭 CareerPath AI")
st.sidebar.caption("From job search to job readiness")
page = st.sidebar.radio("Choose a section", [
    "Home", "Freshers", "Career Gap", "Resume & Job Match",
    "IT Role Explorer", "Skill-Gap Planner", "Interview Coach", "Application Tracker"
])
st.sidebar.markdown("---")
st.sidebar.caption("Portfolio prototype • Illustrative role data")

st.markdown(
    '<div class="hero"><h1>CareerPath AI</h1><p>One website. Two candidate journeys. Clear steps toward IT career readiness.</p></div>',
    unsafe_allow_html=True
)

if page == "Home":
    st.subheader("Choose the journey that fits you")
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="tile"><h3>🎓 Freshers</h3><p>Understand recruiter expectations, compare your resume with job descriptions, identify skills to strengthen, plan applications and practise interviews.</p></div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="tile"><h3>🔄 Career-gap candidates</h3><p>Explain a career break honestly, refresh relevant skills, tailor your resume to IT roles, organise applications and practise return-to-work interviews.</p></div>', unsafe_allow_html=True)
    st.markdown("### Three stages in both journeys")
    a, b, c = st.columns(3)
    a.markdown("**1 · Recruiter expectations**\n\nUnderstand common requirements for your target role.")
    b.markdown("**2 · Resume and applications**\n\nReview a job description and identify relevant skills and resume improvements.")
    c.markdown("**3 · Interview preparation**\n\nPractise technical, project and HR questions.")
    st.info("CareerPath AI is a guidance prototype. It cannot guarantee shortlisting, selection or employment.")

elif page in ("Freshers", "Career Gap"):
    is_fresher = page == "Freshers"
    st.subheader("🎓 Freshers — Start your IT career" if is_fresher else "🔄 Career Gap — Restart your IT career")
    st.write("Create a simple profile to receive a role-focused preparation checklist.")
    with st.form("candidate_profile"):
        name = st.text_input("Name")
        education = st.text_input("Education", placeholder="B.Tech, M.S., M.Sc., MCA...")
        target_role = st.selectbox("Target IT role", ROLES["role"].tolist())
        skills = st.text_area("Skills you can demonstrate", placeholder="Python, SQL, statistics, Excel, Power BI...")
        gap_duration = None
        if not is_fresher:
            gap_duration = st.selectbox("Career-gap duration", ["Under 1 year", "1–2 years", "2–3 years", "3–5 years", "Over 5 years"])
        submitted = st.form_submit_button("Build my preparation checklist", type="primary")
    if submitted:
        save_profile(name or "Candidate", page, education, target_role, skills)
        st.success(f"Your {page.lower()} profile has been saved locally. Target role: {target_role}.")
        if is_fresher:
            actions = [
                "Read several entry-level job descriptions for this role.",
                "Show relevant coursework, projects and practical skills in your resume.",
                "Tailor your resume truthfully to each job description.",
                "Be ready to explain your own contribution to every project.",
                "Practise technical fundamentals and HR questions."
            ]
        else:
            actions = [
                f"Prepare a short, honest explanation of your {gap_duration.lower()} career gap.",
                "Refresh the tools and skills used in your target IT role.",
                "Add recent evidence of learning, practice or a portfolio project.",
                "Tailor your resume to the essential requirements of each vacancy.",
                "Practise career-gap questions alongside technical and HR questions."
            ]
        st.markdown("### Your next steps")
        for index, action in enumerate(actions, 1):
            st.write(f"{index}. {action}")

elif page == "Resume & Job Match":
    st.subheader("Resume and job-description review")
    st.write("Paste your resume text and a job description. The tool compares the text and highlights terms to review.")
    resume = st.text_area("Resume text", height=180, placeholder="Paste your resume text here...")
    selected_role = st.selectbox("Choose an illustrative IT role", ROLES["role"].tolist())
    role_row = ROLES.loc[ROLES["role"] == selected_role].iloc[0]
    jd = st.text_area("Job description", value=role_row["sample_job_description"], height=180)
    if st.button("Analyse resume and job description", type="primary"):
        if not resume.strip():
            st.warning("Please paste your resume text first.")
        else:
            result = compare_resume_to_jd(resume, jd)
            score, overlap, missing = result
            m1, m2, m3 = st.columns(3)
            m1.metric("Text similarity", f"{score}%")
            m2.metric("Overlapping terms", len(overlap))
            m3.metric("JD terms to review", len(missing))
            st.markdown("**Terms found in both texts**")
            st.write(", ".join(overlap) if overlap else "No clear overlap detected.")
            st.markdown("**Job-description terms not found in resume text**")
            st.write(", ".join(missing) if missing else "No unmatched terms detected by this simple comparison.")
            st.caption("Similarity is a text-comparison signal, not an ATS score or a prediction of recruiter decisions. Add only skills and experience that are accurate.")

elif page == "IT Role Explorer":
    st.subheader("Explore IT career paths")
    chosen = st.multiselect("Filter by role", ROLES["role"].tolist(), default=ROLES["role"].tolist())
    filtered = ROLES[ROLES["role"].isin(chosen)]
    st.dataframe(filtered[["role", "level", "core_skills", "career_path"]], use_container_width=True, hide_index=True)
    st.caption("The role catalogue is illustrative sample data, not live vacancies or verified Indian job-market statistics.")

elif page == "Skill-Gap Planner":
    st.subheader("Skill-gap planner")
    selected_role = st.selectbox("Choose your target role", ROLES["role"].tolist())
    row = ROLES.loc[ROLES["role"] == selected_role].iloc[0]
    required = {x.strip().lower() for x in row["core_skills"].split("|") if x.strip()}
    current_text = st.text_input("Enter your current skills, separated by commas", placeholder="Python, SQL, Excel")
    current = {x.strip().lower() for x in current_text.split(",") if x.strip()}
    present = sorted(current & required)
    missing = sorted(required - current)
    c1, c2 = st.columns(2)
    c1.metric("Required skills listed", len(required))
    c2.metric("Skills to review", len(missing))
    st.write("**Skills already listed:**", ", ".join(present) if present else "None detected yet.")
    st.write("**Skills to consider practising:**", ", ".join(missing) if missing else "You listed all skills in this sample role.")
    st.markdown("### A practical seven-day plan")
    plan = [
        "Day 1 — Read the role requirements and assess your current level.",
        "Day 2 — Practise one core technical skill.",
        "Day 3 — Complete a small hands-on exercise.",
        "Day 4 — Practise SQL or data handling relevant to the role.",
        "Day 5 — Build or improve one portfolio project.",
        "Day 6 — Practise explaining your project and document your work.",
        "Day 7 — Update your resume and apply to carefully selected roles."
    ]
    for item in plan:
        st.write("• " + item)

elif page == "Interview Coach":
    st.subheader("Interview practice")
    selected_role = st.selectbox("Choose a target role", ROLES["role"].tolist())
    question_bank = {
        "Data Analyst": ["How do you handle missing data?", "Explain SQL JOINs.", "When would you use mean versus median?", "How would you explain a dashboard insight?"],
        "Data Scientist": ["Explain overfitting and how to reduce it.", "What does a p-value tell you?", "How would you validate a classification model?", "When would you use logistic regression?"],
        "Machine Learning Engineer": ["Explain a model deployment workflow.", "What is feature engineering?", "How would you monitor model drift?", "How would you investigate slow model inference?"],
        "Python Developer": ["What is the difference between a list and a tuple?", "What are decorators?", "How do you handle exceptions?", "How would you test an API?"],
        "SQL Developer": ["Explain window functions.", "How do indexes help?", "What is a query execution plan?", "How would you find duplicate records?"],
        "Business Intelligence Analyst": ["What makes a useful KPI?", "Explain a star schema.", "How do you validate dashboard data?", "How would you resolve conflicting metric definitions?"]
    }
    questions = question_bank.get(selected_role, ["Walk me through a project you built.", "How do you solve a difficult problem?", "What skill are you currently improving?"])
    for index, question in enumerate(questions, 1):
        with st.expander(f"Question {index}: {question}"):
            st.write("Structure your answer: situation → approach → tools → result → what you learned.")
            st.text_area("Practise your answer", key=f"answer_{selected_role}_{index}", height=90)
    st.info("Career-gap candidates: be honest and concise. Explain the break briefly, then focus on recent learning, relevant skills and readiness.")

elif page == "Application Tracker":
    st.subheader("Track your job applications")
    with st.form("application_form"):
        candidate = st.text_input("Candidate name")
        role = st.selectbox("Role applied for", ROLES["role"].tolist())
        company = st.text_input("Company")
        status = st.selectbox("Application status", ["Saved", "Applied", "Assessment", "Interview", "Offer", "Rejected"])
        saved = st.form_submit_button("Save application")
    if saved:
        save_application(candidate or "Candidate", role, company or "Not entered", status)
        st.success("Application saved in the local SQLite database.")
    with sqlite3.connect(DB_PATH) as con:
        applications = pd.read_sql_query("SELECT candidate_name, target_role, company, status, applied_on FROM applications ORDER BY id DESC", con)
    if applications.empty:
        st.info("No applications recorded yet. Add your first application above.")
    else:
        st.dataframe(applications, use_container_width=True, hide_index=True)
        st.download_button("Download application tracker CSV", applications.to_csv(index=False), "careerpath_applications.csv", "text/csv")

st.markdown("---")
st.caption("CareerPath AI · Python · SQL/SQLite · Statistics concepts · NLP · Machine Learning · Streamlit")
