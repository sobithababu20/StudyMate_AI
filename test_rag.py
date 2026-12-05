
from pdf_processor import extract_text_from_pdf, create_chunks
from embeddings import generate_embeddings
from vector_store import create_vector_database, search_documents
from rag_engine import generate_answer

# Read PDF
pdf_path = "sample_documents/sample.pdf"

pages = extract_text_from_pdf(pdf_path)
chunks = create_chunks(pages)

# Generate embeddings
embeddings = generate_embeddings(chunks)

# Create vector database
index = create_vector_database(chunks, embeddings)

# Ask a question
question = "What is the Collections Framework in Java?"

# Retrieve relevant content
results = search_documents(question, index, chunks)

# Generate AI answer
answer, source_pages = generate_answer(question, results)

print("\nSTUDYMATE AI ANSWER")
print("-------------------")
print(answer)

print("\nSOURCE PAGES:", source_pages)
