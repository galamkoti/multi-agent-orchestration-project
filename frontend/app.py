
import streamlit as st
import json
from frontend.api_client import submit_query

def render_report_value(value):
    """Render report data in a readable Streamlit format."""

    if value is None:
        st.caption("No information available.")
        return

    # Convert JSON strings into Python objects when possible
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, (dict, list)):
                render_report_value(parsed)
                return
        except (json.JSONDecodeError, TypeError):
            pass

        st.markdown(value)
        return

    # Display lists of records as tables
    if isinstance(value, list):
        if not value:
            st.caption("No records available.")
        elif all(isinstance(item, dict) for item in value):
            st.dataframe(
                value,
                use_container_width=True,
                hide_index=True,
            )
        elif all(not isinstance(item, (dict, list)) for item in value):
            for item in value:
                st.markdown(f"- {item}")
        else:
            for index, item in enumerate(value, start=1):
                with st.expander(f"Item {index}"):
                    render_report_value(item)
        return

    # Display dictionaries as report sections
    if isinstance(value, dict):
        for key, item in value.items():
            heading = key.replace("_", " ").title()

            if isinstance(item, (dict, list)):
                with st.expander(heading, expanded=True):
                    render_report_value(item)
            else:
                st.markdown(f"**{heading}**")
                render_report_value(item)
        return

    # Display simple values
    st.write(value)


st.set_page_config(
    page_title="RMG Multi-Agent System",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -----------------------------
# Page Header
# -----------------------------

st.title("👥 Resource Management Group")
st.caption("AI-powered Multi-Agent Resource Management System")

st.markdown(
    """
    Find associates, analyze project staffing requirements,
    and generate resource allocation reports using natural language.
    """
)

st.divider()


# -----------------------------
# Sidebar
# -----------------------------

with st.sidebar:
    st.header("About the System")

    st.write(
        """
        This application uses a multi-agent architecture
        to understand resource queries, analyze associates
        and projects, match resources, and generate reports.
        """
    )

    st.markdown("**Powered by**")
    st.write("- Python")
    st.write("- LangGraph")
    st.write("- Groq LLM")
    st.write("- PostgreSQL")
    st.write("- FastAPI")


# -----------------------------
# Query Input
# -----------------------------

st.subheader("Resource Management Query")

user_query = st.text_area(
    "Enter your query",
    placeholder=(
        "Example: Find Python developers with 3+ years "
        "of experience available in Hyderabad."
    ),
    height=120,
    max_chars=2000,
)

submit_button = st.button(
    "Analyze Resources",
    type="primary",
    use_container_width=True,
)


# -----------------------------
# Query Execution
# -----------------------------

if submit_button:

    if not user_query.strip():
        st.warning("Please enter a query before submitting.")

    else:
        try:
            with st.spinner(
                "Analyzing your request. Please wait..."
            ):
                result = submit_query(user_query.strip())

            st.session_state["query_result"] = result
            st.session_state["submitted_query"] = user_query.strip()

        except RuntimeError as error:
            st.error(str(error))

        except Exception:
            st.error(
                "An unexpected error occurred. "
                "Please try again later."
            )


# -----------------------------
# Results
# -----------------------------

if "query_result" in st.session_state:

    result = st.session_state["query_result"]

    st.divider()
    st.header("Analysis Results")

    st.caption(
        f"Query: {st.session_state['submitted_query']}"
    )

    # Execution information
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Execution Status",
            result.get("execution_status") or result.get("status", "N/A"),
        )

    with col2:
        st.metric(
            "Detected Intent",
            result.get("intent") or "N/A",
        )

    # Associate results
    associates = result.get("associates", [])
    associate_count = result.get("associate_count")

    if associate_count is not None:
        st.metric("Associate Count", associate_count)

    if associates:
        with st.expander("Associate Analysis", expanded=True):
            st.dataframe(
                associates,
                use_container_width=True,
                hide_index=True,
            )

    # Project results
    project = result.get("project")

    if project:
        with st.expander("Project Analysis", expanded=True):
            st.json(project)

    project_requirements = result.get("project_requirements", [])

    if project_requirements:
        with st.expander("Project Requirements"):
            st.dataframe(
                project_requirements,
                use_container_width=True,
                hide_index=True,
            )

    # Resource matching
    candidates = result.get("matched_candidates", [])

    if candidates:
        with st.expander("Matched Resources", expanded=True):
            st.dataframe(
                candidates,
                use_container_width=True,
                hide_index=True,
            )

    # Allocation summary
    allocation = result.get("allocation_summary", [])

    if allocation:
        st.subheader("Resource Allocation")

        metric1, metric2, metric3 = st.columns(3)

        with metric1:
            st.metric(
                "Required",
                result.get("total_resources_required", 0),
            )

        with metric2:
            st.metric(
                "Allocated",
                result.get("total_resources_allocated", 0),
            )

        with metric3:
            st.metric(
                "Unfilled",
                result.get("total_unfilled", 0),
            )

        st.write(
            "Staffing Status:",
            result.get("staffing_status") or "N/A",
        )

        st.dataframe(
            allocation,
            use_container_width=True,
            hide_index=True,
        )

    # Final Report
    final_report = result.get("final_report")

    if final_report:
        st.divider()
        st.header("Final Resource Management Report")

        render_report_value(final_report)

    # Full response for troubleshooting
    with st.expander("Technical Response"):
        st.json(result)
