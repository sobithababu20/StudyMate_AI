
import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

# Load the API key from .env
load_dotenv()

try:
    api_key = st.secrets.get("GROQ_API_KEY")
except Exception:
    api_key = None

if not api_key:
    api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)


def generate_answer(question, retrieved_chunks):

    # Combine retrieved PDF sections
    context = ""

    for chunk in retrieved_chunks:
        context += (
            f"\nPage {chunk['page']}:\n"
            f"{chunk['text']}\n"
        )

    # Send the context and question to the AI
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",

        messages=[
            {
                "role": "system",
                "content": (
                    "You are StudyMate AI, a helpful study assistant. "
                    "Answer questions using only the provided document context. "
                    "If the answer is not available in the context, "
                    "say that the uploaded document does not contain the answer. "
                    "Explain concepts in simple language."
                )
            },
            {
                "role": "user",
                "content": f"""
                Document Context:
                {context}

                Student Question:
                {question}

                Give a clear and easy-to-understand answer.
                """
            }
        ],

        temperature=0.2,
        max_completion_tokens=1000
    )

    answer = response.choices[0].message.content

    # Collect source page numbers
    source_pages = sorted(
        set(chunk["page"] for chunk in retrieved_chunks)
    )

    return answer, source_pages

def generate_summary(chunks):

    # Combine all PDF chunks
    full_text = "\n\n".join(
        chunk["text"] for chunk in chunks
    )

    # Split long documents into manageable groups
    batch_size = 8
    summaries = []

    for i in range(0, len(chunks), batch_size):

        batch = chunks[i:i + batch_size]

        context = "\n\n".join(
            f"Page {chunk['page']}:\n{chunk['text']}"
            for chunk in batch
        )

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert study assistant. "
                        "Summarize the provided study material clearly. "
                        "Preserve important concepts, definitions, "
                        "examples and technical terms."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "Summarize this section of the document:\n\n"
                        + context
                    )
                }
            ],
            temperature=0.2,
            max_completion_tokens=1200
        )

        summaries.append(
            response.choices[0].message.content
        )

    # Combine section summaries
    combined_summary = "\n\n".join(summaries)

    # Create final overall summary
    final_response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Create a complete, well-organized study summary "
                    "from the section summaries. Include all major topics "
                    "and important concepts. Do not invent information."
                )
            },
            {
                "role": "user",
                "content": combined_summary
            }
        ],
        temperature=0.2,
        max_completion_tokens=2000
    )

    return final_response.choices[0].message.content

def generate_quiz(chunks, number_of_questions=5):

    import json

    # Select chunks from different parts of the PDF
    total = len(chunks)
    sample_count = min(5, total)

    selected_chunks = []

    if sample_count == 1:
        selected_chunks = [chunks[0]]
    else:
        for i in range(sample_count):
            index = round(i * (total - 1) / (sample_count - 1))
            selected_chunks.append(chunks[index])

    # Prepare document context
    context = "\n\n".join(
        f"Page {chunk['page']}:\n{chunk['text']}"
        for chunk in selected_chunks
    )

    # Ask Groq to generate questions
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": """
                You are an educational quiz generator.
                Generate multiple-choice questions using only
                the provided study material.

                Return valid JSON containing a questions list.
                Each question must have:
                question, options (A, B, C, D),
                answer, and explanation.
                """
            },
            {
                "role": "user",
                "content": (
                    f"Generate exactly {number_of_questions} MCQs "
                    f"from this material:\n\n{context}"
                )
            }
        ],
        temperature=0.2,
        max_completion_tokens=2000,
        response_format={"type": "json_object"}
    )

    # Read AI response
    result = response.choices[0].message.content

    if not result:
        raise ValueError("AI returned an empty response.")

    quiz = json.loads(result)

    # Handle both dictionary and list responses
    if isinstance(quiz, list):
        questions = quiz
    else:
        questions = quiz.get("questions", [])

    if not questions:
        raise ValueError("No questions were generated.")

    return questions

def generate_flashcards(chunks, number_of_cards=5):

    import json

    # Select chunks from different parts of the PDF
    total = len(chunks)
    sample_count = min(5, total)

    selected_chunks = []

    if sample_count == 1:
        selected_chunks = [chunks[0]]
    else:
        for i in range(sample_count):
            index = round(
                i * (total - 1) / (sample_count - 1)
            )
            selected_chunks.append(chunks[index])

    # Prepare context
    context = "\n\n".join(
        f"Page {chunk['page']}:\n{chunk['text']}"
        for chunk in selected_chunks
    )

    # Generate flashcards
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": """
                You are an educational flashcard generator.

                Create flashcards using only the provided study material.

                Return valid JSON with a flashcards list.
                Each flashcard must contain:
                question and answer.
                """
            },
            {
                "role": "user",
                "content": (
                    f"Generate exactly {number_of_cards} "
                    f"flashcards from this material:\n\n{context}"
                )
            }
        ],
        temperature=0.3,
        max_completion_tokens=2000,
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("AI returned an empty response.")

    data = json.loads(result)

    if isinstance(data, list):
        flashcards = data
    else:
        flashcards = data.get("flashcards", [])

    if not flashcards:
        raise ValueError("No flashcards were generated.")

    return flashcards








