
import plotly.graph_objects as go
import streamlit as st
from support_evaluator import SupportEvaluator
from pdf_report import generate_pdf_report

# Page configuration
st.set_page_config(
    page_title="CX Quality AI",
    page_icon="🎧",
    layout="centered"
)

st.markdown("""


<style>
div.stButton > button[kind="primary"] {
    background-color: #15803D;
    color: white;
    border: none;
    font-size: 16px;
    font-weight: 600;
    padding: 12px;
    border-radius: 10px;
    transition: 0.2s ease;
}

div.stButton > button[kind="primary"]:hover {
    background-color: #166534;
    color: white;
    border: none;
    transform: translateY(-2px);
}

/* Download PDF button */
div[data-testid="stDownloadButton"] > button {
    background-color: #15803D;
    color: white;
    border: none;
    font-size: 15px;
    font-weight: 600;
    padding: 10px 18px;
    border-radius: 10px;
    transition: 0.2s ease;
}

div[data-testid="stDownloadButton"] > button:hover {
    background-color: #166534;
    color: white;
    border: none;
    transform: translateY(-2px);
}
</style>

""", unsafe_allow_html=True)

@st.cache_resource
def get_evaluator():
    return SupportEvaluator()


evaluator = get_evaluator()

# Application title
st.markdown("""
<div style="text-align: center; padding: 15px 0 25px 0;">
    <h1 style="color: #16A34A; font-size: 42px;">
        🎧 CX Quality AI
    </h1>
    <h3 style="color:#6B6B6B; font-weight: 500;">
        AI-Powered Customer Support Quality Evaluation
    </h3>
    <p style="color: #6B6B6B; font-size: 16px;">
        Evaluate agent performance, identify service gaps, and generate
        actionable quality insights using AI.
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()

# Conversation input
st.markdown("## 📝 Conversation Analysis")
st.write(
    "Paste the customer-agent conversation below."
)

st.markdown("**Customer-Agent Conversation**")

conversation = st.text_area(
    label="Conversation",
    height=250,
    placeholder="""For example:
Customer: I received the wrong product.
Agent: I'm sorry for the inconvenience. Could you please share your order ID?
Customer: My order ID is ORD12345.
Agent: Thank you. Please check the Returns section on our website for the available return process.""",
    label_visibility="collapsed"
)

st.caption("Tip: Clearly label each message as Customer and Agent for better evaluation.")

# Evaluation button
if st.button(" Evaluate Conversation", type="primary", width="stretch"):

    if not conversation.strip():
        st.warning("Please enter a conversation first.")

    else:
        with st.spinner("AI is evaluating the conversation..."):

            try:
                # Send conversation to AI backend
                result = evaluator.evaluate_conversation(conversation)

                # Calculate overall score using Python
                overall_score = evaluator.calculate_overall_score(result)

                st.success("Evaluation completed successfully!")

                # Store individual criteria
                criteria = {
                    "🤗Empathy": result.empathy,
                    "💼Professionalism": result.professionalism,
                    "💬Communication Clarity": result.communication_clarity,
                    "🔧Issue Resolution": result.issue_resolution,
                    "👂Active Listening": result.active_listening
                }

                # Quality classification
                if overall_score >= 85:
                    quality = "Excellent"
                elif overall_score >= 70:
                    quality = "Good"
                elif overall_score >= 50:
                    quality = "Needs Improvement"
                else:
                    quality = "Poor"

                # Overall score section
                st.subheader("📊Overall Quality Score")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        label="Customer Support Quality",
                        value=f"{overall_score}/100"
                    )

                with col2:
                    st.metric(
                        label="Quality Classification",
                        value=quality
                    )

                st.divider()

                # Radar chart
                st.subheader("Quality Performance Analysis")

                labels = list(criteria.keys())
                scores = [
                    evaluation.score
                    for evaluation in criteria.values()
                ]

                fig = go.Figure()

                fig.add_trace(go.Scatterpolar(
                    r=scores + [scores[0]],
                    theta=labels + [labels[0]],
                    fill="toself",
                    name="Agent Performance",
                    line=dict(color="#16A34A", width=3),
                    fillcolor="rgba(22, 163, 74, 0.18)"
                ))

                fig.update_layout(
                    polar=dict(
                        radialaxis=dict(
                            visible=True,
                            range=[0, 10],
                            tickvals=[2, 4, 6, 8, 10]
                        )
                    ),
                    showlegend=False,
                    height=450,
                    margin=dict(l=60, r=60, t=40, b=40)
                )

                st.plotly_chart(fig, width = "stretch")

                st.divider()

                # Individual score cards
                st.markdown("## Quality Performance Breakdown")
                metric_columns = st.columns(5)
                for column, (name, evaluation) in zip(metric_columns, criteria.items()):
                    with column:
                        st.metric(
                            label=name,
                            value=f"{evaluation.score}/10"
                        )

                # Evidence and suggestions
                st.subheader("Evaluation Details")

                for name, evaluation in criteria.items():

                    with st.expander(
                        f"{name}: {evaluation.score}/10"
                    ):
                        st.write("**Evidence:**")
                        st.write(evaluation.evidence)

                        st.write("**Explanation:**")
                        st.write(evaluation.explanation)

                        st.write("**Suggestion:**")
                        st.write(evaluation.suggestion)

                st.divider()

                # Overall feedback
                st.subheader("Overall Feedback")
                st.write(result.overall_feedback)

                # Weaknesses
                st.subheader("Areas for Improvement")

                for weakness in result.weaknesses:
                    st.write(f"- {weakness}")

                # Improved response
                st.subheader("Suggested Improved Agent Response")

                st.info(result.improved_response)
                st.divider()

                st.subheader("Download Evaluation Report")

                pdf_file = generate_pdf_report(
                    result,
                    overall_score,
                    quality,
                    conversation
                )

                st.download_button(
                    label="📄 Download PDF Report",
                    data=pdf_file,
                    file_name="CX_Quality_Evaluation_Report.pdf",
                    mime="application/pdf",
                    width="stretch",
                )
            except Exception as error:
                st.error("Evaluation failed. Please try again.")
                st.exception(error)

