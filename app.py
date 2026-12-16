
import streamlit as st
import main as backend

import os
import json
import base64
from pathlib import Path
from datetime import datetime


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Certify | Certificate Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

CERTIFICATE_DIR = OUTPUT_DIR / "certificates"
REPORT_DIR = OUTPUT_DIR / "reports"
PROCESSED_DIR = OUTPUT_DIR / "processed_data"

TEMPLATE_PATH = BASE_DIR / "templates" / "certificate.pdf"

for folder in [
    INPUT_DIR,
    CERTIFICATE_DIR,
    REPORT_DIR,
    PROCESSED_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)


# ==========================================
# 3. SESSION STATE
# ==========================================

if "latest_summary" not in st.session_state:
    st.session_state.latest_summary = None

if "last_run_time" not in st.session_state:
    st.session_state.last_run_time = None


# ==========================================
# 4. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #080D19;
    color: #F1F5F9;
}

/* Main content */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background-color: #0D1526;
    border-right: 1px solid #1E293B;
}

section[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

/* Headings */

h1, h2, h3 {
    color: #F8FAFC !important;
    font-weight: 700 !important;
}

/* Paragraphs */

p, label {
    color: #CBD5E1;
}

/* Metric cards */

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #14264A,
        #101D36
    );
    border: 1px solid #263D67;
    padding: 22px;
    border-radius: 15px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.2);
}

div[data-testid="stMetricLabel"] {
    color: #A8B9D5 !important;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 700;
}

/* Buttons */

.stButton > button {
    background: linear-gradient(
        90deg,
        #2563EB,
        #1D4ED8
    );
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 22px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #3B82F6;
    color: white;
    border: none;
}

/* Download buttons */

.stDownloadButton > button {
    background-color: #172B4D;
    color: #BFDBFE;
    border: 1px solid #31558B;
    border-radius: 8px;
}

/* Inputs */

.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    background-color: #111C30 !important;
    color: white !important;
    border: 1px solid #263D67 !important;
}

/* File uploader */

[data-testid="stFileUploader"] {
    background-color: #101B2F;
    border: 1px dashed #3B82F6;
    border-radius: 14px;
    padding: 15px;
}

/* Expanders */

.streamlit-expanderHeader {
    background-color: #111C30;
    border-radius: 8px;
}

/* Divider */

hr {
    border-color: #24334D;
}

/* Hide Streamlit branding */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

/* Success messages */

div[data-testid="stAlert"] {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 5. HELPER FUNCTIONS
# ==========================================

def get_certificates():

    if not CERTIFICATE_DIR.exists():
        return []

    return sorted(
        CERTIFICATE_DIR.glob("*.pdf"),
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )


def get_reports():

    if not REPORT_DIR.exists():
        return []

    return sorted(
        [
            file for file in REPORT_DIR.iterdir()
            if file.is_file()
        ],
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )


def get_processed_records():

    processed_file = (
        PROCESSED_DIR / "processed_interns.json"
    )

    if not processed_file.exists():
        return []

    try:
        with open(
            processed_file,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (OSError, json.JSONDecodeError):
        return []


def display_pdf(file_path):

    try:
        with open(file_path, "rb") as file:
            pdf_data = base64.b64encode(
                file.read()
            ).decode("utf-8")

        pdf_html = f"""
        <iframe
            src="data:application/pdf;base64,{pdf_data}"
            width="100%"
            height="550"
            style="border:none; border-radius:12px;"
        ></iframe>
        """

        st.markdown(
            pdf_html,
            unsafe_allow_html=True
        )

    except OSError as error:
        st.error(f"Unable to preview PDF: {error}")


def display_summary(summary):

    if not summary:
        return

    st.markdown("### Execution Summary")

    columns = st.columns(4)

    metrics = [
        ("Total Interns", "Total Interns"),
        ("Valid Interns", "Valid Interns"),
        ("Eligible Interns", "Eligible Interns"),
        ("Generated Certificates", "Generated Certificates"),
        ("Already Generated", "Already Generated (Skipped)"),
        ("Failed Certificates", "Failed Certificates"),
        ("Validation Errors", "Validation Errors"),
        ("Skipped", "Skipped (Not Eligible)")
    ]

    for index, (label, key) in enumerate(metrics):

        with columns[index % 4]:
            st.metric(
                label,
                summary.get(key, 0)
            )

    st.markdown("")

    if summary.get("Failed Certificates", 0) == 0:
        st.success("Pipeline completed successfully.")

    else:
        st.warning("Some certificates could not be generated.")

    st.caption(
        f"Processed Data Saved: "
        f"{summary.get('Processed Data Saved', 'N/A')}"
    )

    st.caption(
        f"Error Report Saved: "
        f"{summary.get('Error Report Saved', 'N/A')}"
    )


# ==========================================
# 6. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding:10px 5px 25px 5px;">
            <div style="font-size:32px;">🎓</div>
            <h2 style="margin:0;color:white;">
                CERTIFY
            </h2>
            <p style="color:#64748B;font-size:12px;">
                CERTIFICATE MANAGEMENT SYSTEM
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Upload Data",
            "Intern Records",
            "Certificates",
            "Reports"
        ],
        label_visibility="visible"
    )

    st.markdown("---")

    st.markdown(
        """
        <div style="
            background:#14264A;
            padding:15px;
            border-radius:12px;
            margin-top:15px;
        ">
            <p style="font-size:12px;color:#93C5FD;">
                SYSTEM STATUS
            </p>
            <h4 style="margin:0;color:#4ADE80;">
                ● Online
            </h4>
            <p style="font-size:11px;color:#94A3B8;">
                Certificate generator is ready.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <p style="
            color:#64748B;
            font-size:11px;
            margin-top:40px;
            text-align:center;
        ">
            CERTIFY v1.0<br>
            Built with Python & Streamlit
        </p>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# 7. DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("Dashboard")

    st.markdown(
        "Welcome to your Certificate Management System."
    )

    st.markdown("")

    certificates = get_certificates()
    records = get_processed_records()
    reports = get_reports()

    summary = st.session_state.latest_summary

    if summary:

        total_interns = summary.get("Total Interns", 0)
        eligible = summary.get("Eligible Interns", 0)

    else:

        total_interns = len(records)
        eligible = sum(
            1 for record in records
            if record.get("certificate_id")
        )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Interns",
            total_interns,
            help="Total records in the latest run or saved data."
        )

    with col2:
        st.metric(
            "Certificates",
            len(certificates)
        )

    with col3:
        st.metric(
            "Eligible Interns",
            eligible
        )

    with col4:
        st.metric(
            "Reports Available",
            len(reports)
        )

    st.markdown("---")

    st.subheader("Quick Actions")

    action1, action2, action3 = st.columns(3)

    with action1:
        st.markdown("### 📤")
        st.markdown("**Upload Data**")
        st.caption("Import intern records.")

    with action2:
        st.markdown("### 📄")
        st.markdown("**Certificates**")
        st.caption("Preview and download PDFs.")

    with action3:
        st.markdown("### 📊")
        st.markdown("**Reports**")
        st.caption("View processing reports.")

    st.markdown("---")

    if summary:

        st.subheader("Latest Pipeline Run")

        if st.session_state.last_run_time:
            st.caption(
                f"Last executed: "
                f"{st.session_state.last_run_time}"
            )

        display_summary(summary)

    else:

        st.info(
            "No pipeline execution in this session yet. "
            "Upload an intern file to get started."
        )

    st.markdown("---")

    st.subheader("Recent Certificates")

    recent_certificates = certificates[:5]

    if recent_certificates:

        for certificate in recent_certificates:

            st.markdown(
                f"📄 **{certificate.name}**"
            )

    else:

        st.caption("No certificates generated yet.")


# ==========================================
# 8. UPLOAD DATA
# ==========================================

elif page == "Upload Data":

    st.title("Upload Intern Data")

    st.markdown(
        "Upload your CSV or JSON file to generate certificates."
    )

    st.markdown("")

    uploaded_file = st.file_uploader(
        "Choose your intern data file",
        type=["csv", "json"],
        help="Supported formats: CSV and JSON"
    )

    if uploaded_file:

        st.success(
            f"File selected: {uploaded_file.name}"
        )

        st.markdown("#### File Information")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "File Name",
                uploaded_file.name
            )

        with col2:
            st.metric(
                "File Size",
                f"{uploaded_file.size / 1024:.2f} KB"
            )

        st.markdown("---")

        if not TEMPLATE_PATH.exists():

            st.error(
                "Certificate template not found. "
                "Please check templates/certificate.pdf."
            )

        else:

            if st.button(
                "🚀 Run Certificate Generator",
                use_container_width=True
            ):

                file_path = INPUT_DIR / uploaded_file.name

                try:

                    with open(file_path, "wb") as file:
                        file.write(uploaded_file.getvalue())

                    with st.spinner(
                        "Processing records and generating certificates..."
                    ):

                        summary = backend.run_pipeline(
                            input_path=str(file_path),
                            output_dir=str(OUTPUT_DIR),
                            template_path=str(TEMPLATE_PATH),
                            dry_run=False
                        )

                    if summary is not None:

                        st.session_state.latest_summary = summary

                        st.session_state.last_run_time = (
                            datetime.now().strftime(
                                "%d %b %Y, %I:%M %p"
                            )
                        )

                        st.success(
                            "Processing completed successfully!"
                        )

                        display_summary(summary)

                    else:

                        st.error(
                            "Pipeline could not complete. "
                            "Check your input file and reports."
                        )

                except Exception as error:

                    st.error(
                        f"An unexpected error occurred: {error}"
                    )


# ==========================================
# 9. INTERN RECORDS
# ==========================================

elif page == "Intern Records":

    st.title("Intern Records")

    st.markdown(
        "View the latest saved processed intern records."
    )

    records = get_processed_records()

    if records:

        st.metric(
            "Processed Records",
            len(records)
        )

        st.dataframe(
            records,
            use_container_width=True,
            hide_index=True
        )

        json_data = json.dumps(
            records,
            indent=4
        )

        st.download_button(
            "⬇ Download Processed Records",
            data=json_data,
            file_name="processed_interns.json",
            mime="application/json"
        )

    else:

        st.info(
            "No processed intern records available yet."
        )


# ==========================================
# 10. CERTIFICATES
# ==========================================

elif page == "Certificates":

    st.title("Certificates")

    st.markdown(
        "View, preview and download generated certificates."
    )

    certificates = get_certificates()

    st.metric(
        "Total Certificates",
        len(certificates)
    )

    st.markdown("---")

    if certificates:

        search = st.text_input(
            "🔍 Search certificate by filename",
            placeholder="Enter certificate ID..."
        )

        filtered_certificates = [
            certificate
            for certificate in certificates
            if search.lower() in certificate.name.lower()
        ]

        if filtered_certificates:

            for index, certificate in enumerate(
                filtered_certificates
            ):

                with st.expander(
                    f"📄 {certificate.name}",
                    expanded=False
                ):

                    st.caption(
                        f"Last modified: "
                        f"{datetime.fromtimestamp(
                            certificate.stat().st_mtime
                        ).strftime('%d %b %Y, %I:%M %p')}"
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        with open(certificate, "rb") as file:

                            st.download_button(
                                "⬇ Download PDF",
                                data=file.read(),
                                file_name=certificate.name,
                                mime="application/pdf",
                                key=f"download_{index}"
                            )

                    with col2:

                        if st.button(
                            "👁 Preview PDF",
                            key=f"preview_{index}"
                        ):

                            st.session_state.preview_certificate = (
                                str(certificate)
                            )

                    if (
                        st.session_state.get(
                            "preview_certificate"
                        ) == str(certificate)
                    ):

                        display_pdf(certificate)

        else:

            st.warning("No matching certificate found.")

    else:

        st.info(
            "No certificates available. "
            "Upload intern data to generate certificates."
        )


# ==========================================
# 11. REPORTS
# ==========================================

elif page == "Reports":

    st.title("Reports & Logs")

    st.markdown(
        "Access processing reports and generated data files."
    )

    reports = get_reports()

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Available Reports",
            len(reports)
        )

    with col2:
        st.metric(
            "Processed Records",
            len(get_processed_records())
        )

    st.markdown("---")

    if reports:

        for index, report in enumerate(reports):

            with st.container(border=True):

                col1, col2 = st.columns(
                    [3, 1]
                )

                with col1:

                    st.markdown(
                        f"📋 **{report.name}**"
                    )

                    st.caption(
                        f"Size: {report.stat().st_size / 1024:.2f} KB"
                    )

                with col2:

                    with open(report, "rb") as file:

                        st.download_button(
                            "⬇ Download",
                            data=file.read(),
                            file_name=report.name,
                            key=f"report_{index}"
                        )

    else:

        st.info("No reports available yet.")

    st.markdown("---")

    st.subheader("Processed Data")

    processed_file = (
        PROCESSED_DIR / "processed_interns.json"
    )

    if processed_file.exists():

        with open(processed_file, "rb") as file:

            st.download_button(
                "⬇ Download Processed JSON",
                data=file.read(),
                file_name="processed_interns.json",
                mime="application/json"
            )

    else:

        st.caption("No processed data file found.")


# ==========================================
# 12. FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#64748B;
        font-size:12px;
        padding:15px;
    ">
        CERTIFY — Certificate Management System
        <br>
        Powered by Python & Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
