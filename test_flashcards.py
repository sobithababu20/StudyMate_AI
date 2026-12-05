
from pdf_processor import extract_text_from_pdf, create_chunks
from rag_engine import generate_flashcards

pdf_path = "sample_documents/sample.pdf"

pages = extract_text_from_pdf(pdf_path)
chunks = create_chunks(pages)

flashcards = generate_flashcards(chunks, 5)

for i, card in enumerate(flashcards, start=1):

    print("\nFlashcard", i)
    print("Question:", card["question"])
    print("Answer:", card["answer"])
