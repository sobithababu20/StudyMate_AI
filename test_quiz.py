
from pdf_processor import extract_text_from_pdf, create_chunks
from rag_engine import generate_quiz

pdf_path = "sample_documents/sample.pdf"

pages = extract_text_from_pdf(pdf_path)

chunks = create_chunks(pages)

questions = generate_quiz(chunks, 5)

for i, q in enumerate(questions, start=1):

    print("\nQuestion", i)
    print(q["question"])

    for key, option in q["options"].items():
        print(key + ".", option)

    print("Correct Answer:", q["answer"])
    print("Explanation:", q["explanation"])
