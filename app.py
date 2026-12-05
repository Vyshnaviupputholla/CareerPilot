
import streamlit as st
from pathlib import Path
from utils.live_jobs import search_live_jobs
from utils.auth import create_database, register_user, login_user
from utils.resume_parser import extract_resume_text
from utils.job_matcher import match_jobs
from utils.ai_analyzer import analyze_resume
from utils.skill_gap import analyze_skill_gap


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CareerPilot | AI Career Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).parent
JOBS_FILE = BASE_DIR / "data" / "jobs.csv"


# ==========================================
# JOB APPLICATION LINK FUNCTION
# ==========================================

def show_apply_button(job, key):

    apply_link = str(job.get("apply_link", "")).strip()

    if apply_link.startswith(("https://", "http://")):

        st.link_button(
            "Apply Now ↗",
            apply_link,
            key=key,
            use_container_width=True
        )

    else:
        st.warning(
            "Direct company application link is unavailable for this job."
        )

def calculate_live_match(resume_text, job):

    resume_words = set(resume_text.lower().split())

    job_text = (
        str(job.get("title", "")) + " " +
        str(job.get("description", ""))
    ).lower()

    job_words = set(job_text.split())

    if not job_words:
        return 0.0

    common_words = resume_words.intersection(job_words)

    score = (len(common_words) / len(job_words)) * 100

    return round(min(score, 100), 2)


def show_live_jobs():

    st.subheader("🌐 Live Job Search")

    st.write("Search current job advertisements using Adzuna.")

    role = st.text_input(
        "Enter your target job role",
        placeholder="Example: Python Developer",
        key="live_job_role"
    )

    location = st.text_input(
        "Preferred location",
        value="India",
        key="live_job_location"
    )

    if st.button(
        "🔍 Search Live Jobs",
        use_container_width=True,
        key="search_live_jobs_button"
    ):

        if not role.strip():
            st.warning("Please enter a job role.")

        elif not st.session_state.resume_text:
            st.warning("Please upload your resume first.")

        else:

            with st.spinner("Searching for live jobs..."):

                jobs, error = search_live_jobs(
                    role.strip(),
                    location.strip(),
                    limit=20
                )

            if error:
                st.error(error)

            elif jobs.empty:
                st.info("No matching jobs found.")

            else:

                jobs["match_score"] = jobs.apply(
                    lambda job: calculate_live_match(
                        st.session_state.resume_text,
                        job
                    ),
                    axis=1
                )

                jobs = jobs.sort_values(
                    by="match_score",
                    ascending=False
                ).reset_index(drop=True)

                st.session_state.live_results = jobs

                st.success(
                    f"Found {len(jobs)} job advertisements!"
                )

    if st.session_state.live_results is not None:

        live_results = st.session_state.live_results

        st.divider()
        st.subheader("⭐ Jobs Matched to Your Resume")

        for index, job in live_results.iterrows():

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.subheader(job["title"])
                    st.write(f"**Company:** {job['company']}")
                    st.write(f"**Location:** {job['location']}")

                with col2:
                    st.metric(
                        "Resume Match",
                        f"{job['match_score']:.1f}%"
                    )

                st.write("**Job Description**")
                st.write(job["description"])

                show_apply_button(
                    job,
                    f"live_apply_{index}"
                )

# ==========================================
# PROFESSIONAL DESIGN
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #080D1C,
        #111A35,
        #17152F
    );
    color: #E8EEFF;
    font-family: 'Segoe UI', sans-serif;
}

/* Main content */
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: transparent;
}

[data-testid="stMain"] .block-container {
    max-width: 1250px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

/* Background decoration */
[data-testid="stMain"]::before {
    content: "";
    position: fixed;
    top: 0;
    right: 0;
    width: 450px;
    height: 450px;
    background: radial-gradient(
        circle,
        rgba(99, 102, 241, 0.13),
        transparent 70%
    );
    pointer-events: none;
    z-index: 0;
}

/* Headings */
[data-testid="stMain"] h1 {
    color: #FFFFFF !important;
    font-size: 2.45rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4 {
    color: #F1F5FF !important;
    font-weight: 750 !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li {
    color: #B9C5DC !important;
    line-height: 1.7;
}

[data-testid="stMain"] strong {
    color: #FFFFFF !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #0B1022,
        #151936,
        #211B43
    );
    border-right: 1px solid rgba(148, 163, 184, 0.15);
}

[data-testid="stSidebar"] * {
    color: #E8EEFF !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

/* Sidebar navigation */
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 12px;
    margin: 5px 0;
    border-radius: 10px;
    transition: 0.2s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(99, 102, 241, 0.20);
}

/* Cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(20, 29, 55, 0.94);
    border: 1px solid rgba(148, 163, 184, 0.17);
    border-radius: 17px;
    padding: 17px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.20);
}

/* Metrics */
[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #172343,
        #1B2040
    );
    border: 1px solid rgba(99, 102, 241, 0.30);
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
    transition: 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: #45DCDC;
}

[data-testid="stMetricLabel"] {
    color: #AAB9D3 !important;
}

[data-testid="stMetricValue"] {
    color: #45E6E6 !important;
    font-weight: 800 !important;
}

/* Buttons */
.stButton > button,
[data-testid="stDownloadButton"] button,
[data-testid="stLinkButton"] a {
    background: linear-gradient(
        100deg,
        #5146D8,
        #7953D8
    );
    color: white !important;
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 11px;
    padding: 11px 20px;
    font-weight: 700;
    transition: 0.25s ease;
}

.stButton > button:hover,
[data-testid="stDownloadButton"] button:hover,
[data-testid="stLinkButton"] a:hover {
    background: linear-gradient(
        100deg,
        #4338CA,
        #6842C2
    );
    border-color: #45DCDC;
    transform: translateY(-2px);
    box-shadow: 0 7px 20px rgba(99, 102, 241, 0.25);
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background: #101A32 !important;
    color: #F4F7FF !important;
    border: 1px solid #344363 !important;
    border-radius: 10px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #45DCDC !important;
    box-shadow: 0 0 0 2px rgba(69, 220, 220, 0.12) !important;
}

.stTextInput input::placeholder {
    color: #8190AA !important;
}

/* Input labels */
[data-testid="stWidgetLabel"] p {
    color: #DCE7F8 !important;
}

/* Resume uploader */
[data-testid="stFileUploader"] section {
    background: #F8FAFC !important;
    border: 1px dashed #94A3B8 !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] section p,
[data-testid="stFileUploader"] section span,
[data-testid="stFileUploader"] section small,
[data-testid="stFileUploader"] section div {
    color: #172554 !important;
}

[data-testid="stFileUploader"] button {
    background: #E2E8F0 !important;
    color: #172554 !important;
    border: 1px solid #94A3B8 !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
}

[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] {
    background: #F8FAFC !important;
    color: #172554 !important;
}

[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] * {
    color: #172554 !important;
}

/* Select box */
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #F8FAFC !important;
    border: 1px solid #94A3B8 !important;
    border-radius: 10px !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stSelectbox"] [data-baseweb="select"] div {
    color: #172554 !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] svg {
    fill: #172554 !important;
    color: #172554 !important;
}

[data-baseweb="popover"] [role="listbox"] {
    background: #F8FAFC !important;
}

[data-baseweb="popover"] [role="option"] {
    background: #F8FAFC !important;
    color: #172554 !important;
}

[data-baseweb="popover"] [role="option"] * {
    color: #172554 !important;
}

[data-baseweb="popover"] [aria-selected="true"] {
    background: #DBEAFE !important;
    color: #172554 !important;
}

/* Progress bar */
.stProgress > div > div > div {
    background: linear-gradient(
        90deg,
        #5146D8,
        #45E6E6
    );
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    background: #17213D;
    border-radius: 9px 9px 0 0;
    padding: 11px 18px;
    color: #DCE7F8 !important;
}

.stTabs [aria-selected="true"] {
    background: #292B59 !important;
    border-bottom: 2px solid #45E6E6 !important;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 12px;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
    color: #172554 !important;
    font-weight: 600 !important;
}

/* Divider */
[data-testid="stMain"] hr {
    border-color: rgba(148, 163, 184, 0.20);
}

/* Footer */
[data-testid="stCaptionContainer"] {
    color: #8FA0BC !important;
}

/* Hero card */
.hero-card {
    background: linear-gradient(
        120deg,
        rgba(45, 48, 105, 0.95),
        rgba(25, 37, 76, 0.95)
    );
    border: 1px solid rgba(129, 140, 248, 0.35);
    border-radius: 22px;
    padding: 30px;
    margin-bottom: 24px;
    box-shadow: 0 15px 40px rgba(0,0,0,0.20);
}

.hero-card h2 {
    color: white;
    font-size: 27px;
    margin-bottom: 8px;
}

.hero-card p {
    color: #C5D1E8;
    font-size: 15px;
}

.accent {
    color: #45E6E6;
    font-weight: 800;
}

/* Login panel */
.login-heading {
    text-align: center;
    padding: 20px 10px;
}

.login-heading h1 {
    color: white;
    font-size: 38px;
}

.login-heading p {
    color: #AAB9D3;
}

/* Responsive */
@media (max-width: 768px) {
    [data-testid="stMain"] .block-container {
        padding: 1rem;
    }

    [data-testid="stMain"] h1 {
        font-size: 1.8rem !important;
    }

    .hero-card {
        padding: 20px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DATABASE
# ==========================================

create_database()


# ==========================================
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "results" not in st.session_state:
    st.session_state.results = None

if "career_analysis" not in st.session_state:
    st.session_state.career_analysis = ""

if "live_results" not in st.session_state:
    st.session_state.live_results = None
# ==========================================
# LOGIN AND SIGNUP
# ==========================================

if not st.session_state.logged_in:

    left_space, login_area, right_space = st.columns([1, 1.5, 1])

    with login_area:

        st.markdown("""
        <div class="login-heading">
            <h1>🚀 CareerPilot</h1>
            <p>Your next career opportunity starts here.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="hero-card">
            <h2>Build your future with AI</h2>
            <p>
                Discover matching careers, understand your skill gaps,
                and get intelligent resume insights with CareerPilot.
            </p>
            <p>
                <span class="accent">AI Resume Analysis</span>
                &nbsp; • &nbsp;
                <span class="accent">Career Matching</span>
                &nbsp; • &nbsp;
                <span class="accent">Skill Development</span>
            </p>
        </div>
        """, unsafe_allow_html=True)

        login_tab, signup_tab = st.tabs(
            ["🔐 Sign In", "✨ Create Account"]
        )

        # LOGIN
        with login_tab:

            st.subheader("Welcome Back")
            st.caption("Sign in to continue your career journey.")

            email = st.text_input(
                "Email Address",
                key="login_email",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_password",
                placeholder="Enter your password"
            )

            if st.button(
                "Sign In →",
                key="login_button",
                use_container_width=True
            ):

                if not email.strip() or not password:

                    st.warning("Please enter your email and password.")

                else:

                    success, name = login_user(
                        email.strip(),
                        password
                    )

                    if success:

                        st.session_state.logged_in = True
                        st.session_state.user_name = name
                        st.session_state.resume_text = ""
                        st.session_state.results = None
                        st.session_state.career_analysis = ""
                        st.session_state.live_results = None
                        st.rerun()

                    else:

                        st.error("Invalid email or password.")

        # SIGNUP
        with signup_tab:

            st.subheader("Create Your Account")
            st.caption("Join CareerPilot and take your next step.")

            name = st.text_input(
                "Full Name",
                key="signup_name",
                placeholder="Enter your full name"
            )

            new_email = st.text_input(
                "Email Address",
                key="signup_email",
                placeholder="Enter your email"
            )

            new_password = st.text_input(
                "Create Password",
                type="password",
                key="signup_password",
                placeholder="Minimum 8 characters"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="confirm_password",
                placeholder="Re-enter your password"
            )

            if st.button(
                "Create Account →",
                key="signup_button",
                use_container_width=True
            ):

                if (
                    not name.strip()
                    or not new_email.strip()
                    or not new_password
                    or not confirm_password
                ):

                    st.warning("Please fill in all the fields.")

                elif "@" not in new_email or "." not in new_email:

                    st.warning("Please enter a valid email address.")

                elif len(new_password) < 8:

                    st.warning(
                        "Password must contain at least 8 characters."
                    )

                elif new_password != confirm_password:

                    st.error("Passwords do not match.")

                else:

                    success, message = register_user(
                        name.strip(),
                        new_email.strip(),
                        new_password
                    )

                    if success:

                        st.success(message)

                        st.info(
                            "Your account is ready. "
                            "Please sign in using the Sign In tab."
                        )

                    else:

                        st.error(message)

        st.markdown(
            "<p style='text-align:center;color:#8290AA;"
            "font-size:12px;'>"
            "CareerPilot • Your AI-powered career companion"
            "</p>",
            unsafe_allow_html=True
        )


# ==========================================
# MAIN APPLICATION
# ==========================================

else:

    # SIDEBAR

    st.sidebar.markdown(
        "<h1 style='color:white;'>🚀 CareerPilot</h1>",
        unsafe_allow_html=True
    )

    st.sidebar.caption("AI-POWERED CAREER PLATFORM")
    st.sidebar.divider()

    st.sidebar.write(
        f"👋 Welcome, {st.session_state.user_name}"
    )

    page = st.sidebar.radio(
        "WORKSPACE",
        [
            "Dashboard",
            "Job Recommendations",
            "Skill Gap Analysis",
            "AI Career Analysis",
            "Career Report"
        ]
    )

    st.sidebar.divider()
    st.sidebar.caption("YOUR CAREER JOURNEY")

    st.sidebar.info(
        "Upload your resume and explore opportunities "
        "matched to your skills."
    )

    if st.sidebar.button(
        "🚪 Sign Out",
        use_container_width=True
    ):

        st.session_state.logged_in = False
        st.session_state.user_name = ""
        st.session_state.resume_text = ""
        st.session_state.results = None
        st.session_state.career_analysis = ""

        st.rerun()

    # PAGE HEADER

    st.markdown("""
    <div class="hero-card">
        <h2>Welcome to your Career Workspace 🚀</h2>
        <p>
            Your personal AI career assistant helps you discover
            opportunities, evaluate your skills, and plan your growth.
        </p>
    </div>
    """, unsafe_allow_html=True)


    # ==========================================
    # DASHBOARD
    # ==========================================

    if page == "Dashboard":

        st.title("Dashboard")

        st.write(
            "Start by uploading your resume. "
            "CareerPilot will analyze your skills and find matching roles."
        )

        st.subheader("📄 Resume Upload")

        with st.container(border=True):

            st.markdown("**Upload your latest resume**")

            st.caption(
                "Supported format: PDF. "
                "For best results, use a text-based PDF."
            )

            uploaded_file = st.file_uploader(
                "Choose your resume",
                type=["pdf"],
                key="resume_upload"
            )

            if uploaded_file is not None:

                try:

                    resume_text = extract_resume_text(uploaded_file)

                    if not resume_text.strip():

                        st.warning(
                            "No readable text found. "
                            "Please upload a text-based PDF."
                        )

                    else:

                        st.session_state.resume_text = resume_text

                        results = match_jobs(
                            resume_text,
                            JOBS_FILE
                        )

                        st.session_state.results = results
                        st.session_state.career_analysis = ""

                        st.success(
                            "Your resume has been analyzed successfully!"
                        )

                except Exception as error:

                    st.error(
                        f"Resume processing failed: {error}"
                    )

        # DASHBOARD RESULTS

        if (
            st.session_state.results is not None
            and not st.session_state.results.empty
        ):

            results = st.session_state.results

            st.divider()
            st.subheader("📊 Your Career Overview")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Jobs Analyzed", len(results))

            with col2:
                st.metric(
                    "Best Match",
                    f"{results.iloc[0]['match_score']:.2f}%"
                )

            with col3:
                st.metric(
                    "Top Job Role",
                    results.iloc[0]["title"]
                )

            st.divider()
            st.subheader("⭐ Your Top Job Matches")

            for index, job in results.head(3).iterrows():

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.subheader(job["title"])

                        st.write(f"**Company:** {job['company']}")
                        st.write(f"**Location:** {job['location']}")

                    with col2:

                        st.metric(
                            "Match Score",
                            f"{job['match_score']:.1f}%"
                        )

                    st.progress(
                        min(
                            max(float(job["match_score"]) / 100, 0.0),
                            1.0
                        )
                    )

                    show_apply_button(
                        job,
                        f"dashboard_apply_{index}"
                    )

            st.info(
                "Explore Job Recommendations, Skill Gap Analysis, "
                "and AI Career Analysis using the sidebar."
            )

        else:

            st.markdown("""
            <div class="hero-card">
                <h2>Let's discover your next opportunity</h2>
                <p>
                    Upload your resume to unlock job matching,
                    skill insights, and AI-powered career guidance.
                </p>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)

            with col1:

                with st.container(border=True):
                    st.subheader("💼 Job Matching")
                    st.write(
                        "Discover roles that align with your resume."
                    )

            with col2:

                with st.container(border=True):
                    st.subheader("🎯 Skill Insights")
                    st.write(
                        "Identify skills you have and skills to develop."
                    )

            with col3:

                with st.container(border=True):
                    st.subheader("🤖 AI Guidance")
                    st.write(
                        "Get AI-powered suggestions for career growth."
                    )


    # ==========================================
    # JOB RECOMMENDATIONS
    # ==========================================

    
    elif page == "Job Recommendations":

        st.title("💼 Job Recommendations")

        st.write(
            "Explore sample job matches and search live job opportunities."
        )

        if not st.session_state.resume_text:

            st.warning(
                "Upload your resume from the Dashboard first."
            )

        else:

            sample_tab, live_tab = st.tabs(
                ["📁 Sample Jobs", "🌐 Live Jobs"]
            )

            with sample_tab:

                st.subheader("📁 Sample Job Recommendations")

                if (
                    st.session_state.results is not None
                    and not st.session_state.results.empty
                ):

                    results = st.session_state.results

                    for index, job in results.head(5).iterrows():

                        with st.container(border=True):

                            col1, col2 = st.columns([3, 1])

                            with col1:
                                st.subheader(job["title"])
                                st.write(f"**Company:** {job['company']}")
                                st.write(f"**Location:** {job['location']}")
                                st.write(f"**Required Skills:** {job['skills']}")

                            with col2:
                                st.metric(
                                    "Match Score",
                                    f"{job['match_score']:.2f}%"
                                )

                            show_apply_button(
                                job,
                                f"sample_apply_{index}"
                            )

                else:
                    st.info("No sample jobs available.")

            with live_tab:
                show_live_jobs()


    # ==========================================
    # SKILL GAP ANALYSIS
    # ==========================================

    elif page == "Skill Gap Analysis":

        st.title("🎯 Skill Gap Analysis")

        st.write(
            "Understand your current skills and identify "
            "what you need to learn for your target role."
        )

        if (
            st.session_state.results is not None
            and not st.session_state.results.empty
        ):

            results = st.session_state.results

            selected_job = st.selectbox(
                "Select your target job role",
                results["title"].tolist()
            )

            job_details = results[
                results["title"] == selected_job
            ].iloc[0]

            matched_skills, missing_skills = analyze_skill_gap(
                st.session_state.resume_text,
                job_details["skills"]
            )

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                with st.container(border=True):

                    st.subheader("✅ Skills You Have")

                    if matched_skills:

                        for skill in matched_skills:
                            st.success(skill)

                    else:

                        st.info("No matching skills identified.")

            with col2:

                with st.container(border=True):

                    st.subheader("📚 Skills to Develop")

                    if missing_skills:

                        for skill in missing_skills:
                            st.warning(skill)

                    else:

                        st.success(
                            "You have all the listed skills!"
                        )

        else:

            st.warning(
                "Upload your resume from the Dashboard first."
            )


    # ==========================================
    # AI CAREER ANALYSIS
    # ==========================================

    elif page == "AI Career Analysis":

        st.title("🤖 AI Career Analysis")

        st.write(
            "Get intelligent feedback on your resume "
            "with Groq AI."
        )

        if st.session_state.resume_text:

            with st.container(border=True):

                st.subheader("AI Resume Review")

                st.write(
                    "Generate personalized feedback about your "
                    "resume, strengths, and improvement areas."
                )

                if st.button(
                    "✨ Analyze My Resume",
                    use_container_width=True
                ):

                    with st.spinner(
                        "AI is analyzing your resume..."
                    ):

                        try:

                            analysis = analyze_resume(
                                st.session_state.resume_text
                            )

                            st.session_state.career_analysis = analysis

                            st.success(
                                "Your AI analysis is ready!"
                            )

                        except Exception as error:

                            st.error(
                                f"AI analysis failed: {error}"
                            )

            if st.session_state.career_analysis:

                st.divider()
                st.subheader("📋 Your AI Insights")

                with st.container(border=True):

                    st.markdown(
                        st.session_state.career_analysis
                    )

        else:

            st.warning(
                "Upload your resume from the Dashboard first."
            )


    # ==========================================
    # CAREER REPORT
    # ==========================================

    elif page == "Career Report":

        st.title("📄 Career Analysis Report")

        st.write(
            "Your resume matching, job recommendations, "
            "skill gaps, and AI insights in one place."
        )

        if (
            st.session_state.results is not None
            and not st.session_state.results.empty
        ):

            results = st.session_state.results

            st.subheader("📊 Resume Overview")

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric("Jobs Analyzed", len(results))

            with col2:

                st.metric(
                    "Best Match",
                    f"{results.iloc[0]['match_score']:.2f}%"
                )

            with col3:

                st.metric(
                    "Top Job Role",
                    results.iloc[0]["title"]
                )

            st.divider()
            st.subheader("💼 Top Job Recommendations")

            top_jobs = results.head(5)

            for index, job in top_jobs.iterrows():

                with st.container(border=True):

                    st.subheader(
                        f"{index + 1}. {job['title']}"
                    )

                    st.write(f"**Company:** {job['company']}")
                    st.write(f"**Location:** {job['location']}")

                    st.write(
                        f"**Required Skills:** {job['skills']}"
                    )

                    st.metric(
                        "Match Score",
                        f"{job['match_score']:.2f}%"
                    )

                    show_apply_button(
                        job,
                        f"report_apply_{index}"
                    )

            st.divider()
            st.subheader("🎯 Skill Gap Analysis")

            selected_report_job = st.selectbox(
                "Select a job for your report",
                results["title"].tolist(),
                key="report_job"
            )

            report_job_details = results[
                results["title"] == selected_report_job
            ].iloc[0]

            report_matched, report_missing = analyze_skill_gap(
                st.session_state.resume_text,
                report_job_details["skills"]
            )

            col1, col2 = st.columns(2)

            with col1:

                st.write("**Skills Identified**")

                if report_matched:
                    st.success(", ".join(report_matched))
                else:
                    st.info("None identified")

            with col2:

                st.write("**Skills to Learn**")

                if report_missing:
                    st.warning(", ".join(report_missing))
                else:
                    st.success("No missing listed skills")

            st.divider()
            st.subheader("🤖 AI Career Analysis")

            if st.session_state.career_analysis:

                ai_report_text = st.session_state.career_analysis

                with st.container(border=True):
                    st.markdown(ai_report_text)

            else:

                ai_report_text = "AI analysis not generated yet."

                st.info(
                    "Visit AI Career Analysis to generate "
                    "your personalized AI feedback."
                )

            # BUILD REPORT

            report = f"""
CAREERPILOT
AI-POWERED CAREER ANALYSIS REPORT

Candidate: {st.session_state.user_name}

========================================

RESUME MATCHING OVERVIEW

Jobs Analyzed: {len(results)}
Best Match: {results.iloc[0]['match_score']:.2f}%
Top Job Role: {results.iloc[0]['title']}

========================================

TOP FIVE JOB RECOMMENDATIONS

"""

            for index, job in top_jobs.iterrows():

                apply_link = str(
                    job.get("apply_link", "")
                ).strip()

                report += f"""
{index + 1}. {job['title']}

Company: {job['company']}
Location: {job['location']}
Required Skills: {job['skills']}
Match Score: {job['match_score']:.2f}%
Application Link: {apply_link if apply_link.startswith(('https://', 'http://')) else 'Not available'}

----------------------------------------
"""

            report += f"""

SKILL GAP ANALYSIS

Selected Job: {selected_report_job}

Skills Identified:
{', '.join(report_matched) if report_matched else 'None identified'}

Skills to Learn:
{', '.join(report_missing) if report_missing else 'None identified'}

========================================

AI CAREER ANALYSIS

{ai_report_text}

========================================

Generated by CareerPilot

Note:
Job listings are sample dataset entries, not verified live vacancies.
Match scores represent text similarity, not hiring probability.
Skill matching uses basic text-based comparison.
AI analysis should be checked against the original resume.
Always verify job details on the employer's official website.
"""

            st.divider()
            st.subheader("📥 Download Your Report")

            st.download_button(
                label="⬇️ Download Career Report",
                data=report,
                file_name="CareerPilot_Career_Report.txt",
                mime="text/plain",
                use_container_width=True
            )

        else:

            st.warning(
                "Upload your resume from the Dashboard "
                "before generating your report."
            )


    # ==========================================
    # FOOTER
    # ==========================================

    st.divider()

    st.markdown(
        """
        <p style="text-align:center;color:#8190AA;font-size:13px;">
            🚀 CareerPilot | AI-Powered Career Recommendation Platform
            <br>
            Discover opportunities. Develop skills. Build your future.
        </p>
        """,
        unsafe_allow_html=True
    )
