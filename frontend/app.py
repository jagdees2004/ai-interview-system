import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Interview System")
st.title("🎤 AI Interview System")

# ---------------- SESSION STATE ---------------- #
if "session_id" not in st.session_state:
    st.session_state.session_id = None
    st.session_state.question = None
    st.session_state.qno = 0
    st.session_state.done = False
    st.session_state.result = None

# ---------------- START INTERVIEW ---------------- #
if st.session_state.session_id is None:
    field = st.text_input("Field")
    experience = st.selectbox(
        "Experience",
        ["Fresher", "1–3 years", "3–5 years", "5+ years"]
    )
    position = st.text_input("Position")

    if st.button("Start Interview"):
        r = requests.post(
            f"{BACKEND_URL}/interview/start",
            json={
                "field": field,
                "experience": experience,
                "position": position
            }
        )

        if r.status_code != 200:
            st.error("❌ Backend error while starting interview")
            st.code(r.text)
            st.stop()

        d = r.json()
        st.session_state.session_id = d["session_id"]
        st.session_state.qno = d["question_number"]
        st.session_state.question = d["question"]
        st.rerun()
# ---------------- QUESTIONS ---------------- #
elif not st.session_state.done:
    st.subheader(f"Question {st.session_state.qno}/5")
    st.info(st.session_state.question)

    video = st.file_uploader(
        "Upload your answer video (MP4)",
        type=["mp4"]
    )

    if st.button("Submit Answer"):
        if video is None:
            st.warning("Please upload a video file")
            st.stop()

        r = requests.post(
            f"{BACKEND_URL}/interview/answer/{st.session_state.session_id}",
            files={"video": video}
        )

        if r.status_code != 200:
            st.error("❌ Backend error while submitting answer")
            st.code(r.text)
            st.stop()

        d = r.json()

        if "evaluation" in d:
            st.session_state.done = True
            st.session_state.result = d["evaluation"]
        else:
            st.session_state.qno = d["question_number"]
            st.session_state.question = d["question"]

        st.rerun()
# ---------------- FINAL RESULT ---------------- #
else:
    st.success("✅ Interview Completed")

    st.subheader("📊 AI Evaluation")
    st.markdown(st.session_state.result)

    if st.button("Restart Interview"):
        st.session_state.clear()
        st.rerun()