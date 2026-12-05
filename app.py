
import streamlit as st

from pdf_processor import extract_text_from_pdf, create_chunks
from embeddings import generate_embeddings
from vector_store import create_vector_database, search_documents

from rag_engine import (
    generate_answer,
    generate_summary,
    generate_quiz,
    generate_flashcards
)


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="StudyMate AI",
    page_icon="📚",
    layout="wide"
)


# ---------------- SESSION STATE ----------------

defaults = {
    "processed": False,
    "messages": [],
    "quiz_questions": [],
    "quiz_answers": {},
    "quiz_submitted": False,
    "flashcards": [],
    "revealed_cards": [],
    "summary": ""
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ---------------- HEADER ----------------

st.title("📚 StudyMate AI")

st.subheader("Your Personal AI Learning Assistant")

st.write(
    "Upload your study materials, understand concepts, "
    "test your knowledge and revise smarter with AI."
)

st.divider()


# ---------------- PDF UPLOAD AND PROCESSING ----------------

st.header("📂 Upload Study Material")

uploaded_file = st.file_uploader(
    "Choose your PDF document",
    type=["pdf"]
)


if uploaded_file is not None:

    if st.button("⚙️ Process PDF"):

        # Prevent showing the previous document if processing fails
        st.session_state.processed = False

        try:

            with st.spinner("Processing your document..."):

                # Check PDF file format
                pdf_bytes = uploaded_file.getvalue()

                if not pdf_bytes.startswith(b"%PDF"):
                    raise ValueError(
                        "Invalid PDF file. Please upload a valid PDF."
                    )

                # Save uploaded PDF
                with open("uploaded_document.pdf", "wb") as file:
                    file.write(pdf_bytes)

                # Extract text from PDF
                pages = extract_text_from_pdf(
                    "uploaded_document.pdf"
                )

                # Check whether readable text exists
                if not pages:
                    raise ValueError(
                        "No readable text found in this PDF. "
                        "It may be a scanned document. "
                        "OCR support is required for scanned PDFs."
                    )

                # Create text chunks
                chunks = create_chunks(pages)

                if not chunks:
                    raise ValueError(
                        "Unable to create text chunks from this PDF."
                    )

                # Generate embeddings
                embeddings = generate_embeddings(chunks)

                # Create FAISS vector database
                index = create_vector_database(
                    chunks,
                    embeddings
                )

                # Save new document data
                st.session_state.chunks = chunks
                st.session_state.index = index
                st.session_state.processed = True

                # Reset previous document results
                st.session_state.messages = []

                st.session_state.quiz_questions = []
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False

                st.session_state.flashcards = []
                st.session_state.revealed_cards = []

                st.session_state.summary = ""

                # Clear previous quiz radio selections
                for i in range(10):
                    key = f"dashboard_quiz_{i}"

                    if key in st.session_state:
                        del st.session_state[key]

            st.success("PDF processed successfully!")

            col1, col2 = st.columns(2)

            col1.metric("Total Pages", len(pages))

            col2.metric("Text Chunks", len(chunks))

        except Exception as e:

            st.error(f"PDF processing failed: {e}")


# ---------------- MAIN LEARNING DASHBOARD ----------------

if st.session_state.processed:

    st.divider()

    st.header("🎓 Learning Dashboard")

    tab1, tab2, tab3, tab4 = st.tabs([
        "💬 Chat with PDF",
        "📝 Summary",
        "🧠 Practice Quiz",
        "🗂️ Flashcards"
    ])


    # ---------------- TAB 1: CHAT WITH PDF ----------------

    with tab1:

        st.subheader("Ask Questions About Your PDF")

        st.write(
            "Ask questions and get answers based on "
            "your uploaded study material."
        )

        # Display previous messages
        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Ask something about your study material..."
        )

        if question:

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            try:

                # Retrieve relevant document chunks
                results = search_documents(
                    question,
                    st.session_state.index,
                    st.session_state.chunks
                )

                with st.chat_message("assistant"):

                    with st.spinner("Finding the answer..."):

                        answer, source_pages = generate_answer(
                            question,
                            results
                        )

                    st.markdown(answer)

                    st.caption(
                        "Source pages: "
                        + ", ".join(map(str, source_pages))
                    )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(f"Unable to generate answer: {e}")


    # ---------------- TAB 2: PDF SUMMARY ----------------

    with tab2:

        st.subheader("📖 AI PDF Summary")

        st.write(
            "Generate an easy-to-understand summary "
            "of your uploaded study material."
        )

        if st.button("Generate Complete Summary"):

            with st.spinner("Preparing your summary..."):

                try:

                    summary = generate_summary(
                        st.session_state.chunks
                    )

                    st.session_state.summary = summary

                except Exception as e:

                    st.error(
                        f"Summary generation failed: {e}"
                    )

        if st.session_state.summary:

            st.divider()

            st.markdown("### 📚 Your Complete PDF Summary")

            st.markdown(st.session_state.summary)


    # ---------------- TAB 3: QUIZ GENERATOR ----------------

    with tab3:

        st.subheader("🧠 AI Quiz Generator")

        st.write(
            "Test your knowledge using AI-generated "
            "multiple-choice questions."
        )

        number_of_questions = st.selectbox(
            "Choose the number of questions",
            [5, 10],
            key="quiz_count"
        )

        if st.button("Generate Quiz"):

            with st.spinner("Generating questions..."):

                try:

                    questions = generate_quiz(
                        st.session_state.chunks,
                        number_of_questions
                    )

                    st.session_state.quiz_questions = questions

                    st.session_state.quiz_answers = {}

                    st.session_state.quiz_submitted = False

                    # Clear previous radio selections
                    for i in range(10):

                        key = f"dashboard_quiz_{i}"

                        if key in st.session_state:
                            del st.session_state[key]

                except Exception as e:

                    st.error(
                        f"Quiz generation failed: {e}"
                    )


        # Display quiz questions
        if st.session_state.quiz_questions:

            st.divider()

            st.markdown("### 📝 Your Practice Quiz")

            for i, question in enumerate(
                st.session_state.quiz_questions
            ):

                st.markdown(
                    f"**Question {i + 1}: "
                    f"{question['question']}**"
                )

                selected = st.radio(
                    "Choose your answer:",
                    ["A", "B", "C", "D"],
                    format_func=lambda x, q=question:
                        f"{x}. {q['options'][x]}",
                    key=f"dashboard_quiz_{i}",
                    index=None,
                    disabled=st.session_state.quiz_submitted
                )

                if selected is not None:

                    st.session_state.quiz_answers[i] = selected

                st.divider()


            # Submit quiz
            if not st.session_state.quiz_submitted:

                if st.button("Submit Quiz"):

                    st.session_state.quiz_submitted = True

                    st.rerun()


            # Display quiz results
            if st.session_state.quiz_submitted:

                score = 0

                for i, question in enumerate(
                    st.session_state.quiz_questions
                ):

                    user_answer = (
                        st.session_state.quiz_answers.get(i)
                    )

                    correct_answer = question["answer"]

                    if user_answer == correct_answer:
                        score += 1

                total = len(st.session_state.quiz_questions)

                st.divider()

                st.header("🏆 Your Quiz Results")

                st.metric(
                    "Your Score",
                    f"{score}/{total}"
                )

                st.progress(
                    score / total if total else 0
                )

                st.write(
                    f"You answered {score} questions correctly "
                    f"out of {total}."
                )

                # Show correct answers and explanations
                for i, question in enumerate(
                    st.session_state.quiz_questions
                ):

                    correct = question["answer"]

                    selected = (
                        st.session_state.quiz_answers.get(i)
                    )

                    if selected == correct:

                        st.success(
                            f"Question {i + 1}: Correct!"
                        )

                    else:

                        st.error(
                            f"Question {i + 1}: Incorrect. "
                            f"Correct answer: {correct}"
                        )

                    st.write(
                        question["options"][correct]
                    )

                    st.info(
                        f"Explanation: {question['explanation']}"
                    )


    # ---------------- TAB 4: FLASHCARD GENERATOR ----------------

    with tab4:

        st.subheader("🗂️ AI Flashcard Generator")

        st.write(
            "Revise important concepts using "
            "AI-generated study flashcards."
        )

        number_of_cards = st.selectbox(
            "Choose the number of flashcards",
            [5, 10],
            key="card_count"
        )

        if st.button("Generate Flashcards"):

            with st.spinner("Creating your flashcards..."):

                try:

                    flashcards = generate_flashcards(
                        st.session_state.chunks,
                        number_of_cards
                    )

                    st.session_state.flashcards = flashcards

                    st.session_state.revealed_cards = []

                except Exception as e:

                    st.error(
                        f"Flashcard generation failed: {e}"
                    )


        # Display flashcards
        if st.session_state.flashcards:

            st.divider()

            st.markdown("### 📚 Your Study Flashcards")

            for i, card in enumerate(
                st.session_state.flashcards
            ):

                with st.container(border=True):

                    st.markdown(f"### Card {i + 1}")

                    st.markdown(
                        f"**Question:** {card['question']}"
                    )

                    if st.button(
                        "Hide Answer"
                        if i in st.session_state.revealed_cards
                        else "Show Answer",
                        key=f"dashboard_card_{i}"
                    ):

                        if i in st.session_state.revealed_cards:

                            st.session_state.revealed_cards.remove(i)

                        else:

                            st.session_state.revealed_cards.append(i)

                    if i in st.session_state.revealed_cards:

                        st.success(
                            f"**Answer:** {card['answer']}"
                        )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "StudyMate AI | Learn Smarter. Study Better. "
    "Powered by AI."
)
