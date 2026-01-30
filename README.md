HW1 – Problem 2
Toy Search Engine Using Python (Whoosh)

Student Name: Tuqa Yacoub
Course: CS6675 / CS4675
Assignment: Homework 1 – Programming (Problem 2)

---

## PROJECT OVERVIEW

This project implements a toy search engine using Python and the Whoosh search library. The system indexes a collection of 700 text documents and supports keyword-based search. The goal is to demonstrate document indexing, incremental updates, search functionality, and scalability as the document collection grows.

The project satisfies all requirements for Problem 2:
• Indexing an initial 100 documents
• Adding 1 document and verifying it is searchable
• Adding 100 documents and verifying all are searchable
• Measuring performance as document count increases
• Discussing observations and system limitations

---

## FILES INCLUDED

build_docs.py
Generates a collection of 700 text documents inside the /docs folder. Each document contains:
• A unique identifier
• A topic label
• A body of randomized keywords

toy_search.py
Implements:
• Index creation
• Document indexing
• Search functionality
• Index updates
• Verification of document retrieval
• Scalability experiments
• Latency measurement

docs/
Folder containing the generated text documents.

indexdir/
Automatically created folder where the Whoosh index is stored.

---

## INSTALLATION

Requirements:
• Python 3.x
• Whoosh library

Install Whoosh using:

pip install whoosh

---

## HOW TO RUN THE PROGRAM

Step 1 – Generate documents:
python build_docs.py

This creates 700 documents inside the /docs directory.

Step 2 – Run the search engine experiments:
python toy_search.py

The script will:

1. Index the first 100 documents
2. Display 5 example index terms
3. Perform sample searches
4. Add 1 new document and verify it is searchable
5. Add 100 more documents and verify all are searchable
6. Measure search latency as the document count increases

---

## FEATURES IMPLEMENTED

1. Indexing
   • Documents are indexed using Whoosh
   • Index supports incremental updates
   • Index reset ensures clean runs

2. Search
   • Keyword-based queries
   • Multi-term AND queries
   • Ranking based on relevance score

3. Verification
   • Confirms newly added documents appear in search results
   • Uses related multi-term queries (not just unique IDs)
   • Displays rank of the retrieved document

4. Scalability Measurement
   • Measures search latency for document sizes:
   100, 200, 300, 400, 500, 600, 700
   • Outputs average search time for plotting

---

## PERFORMANCE MEASUREMENT

The program measures average search latency (seconds) for different index sizes. Results are exported into Excel for plotting latency vs. number of documents.

Example table:

#Docs | Avg Search Time (seconds)
100   | ...
200   | ...
300   | ...
...   | ...

---

## EXAMPLE INDEX TERMS

Example terms extracted from the index include:
• ai
• embedding
• database
• therapy
• coach

---

## OBSERVATIONS

• Search latency increases as the number of documents grows
• Whoosh performs efficiently for small-to-medium datasets
• Multi-term queries improve retrieval accuracy
• Ranking ensures relevant documents appear first

---

## PROS AND CONS

Pros:
• Easy to implement
• Fast indexing and searching
• Supports incremental updates
• Good for small datasets

Cons:
• Not suitable for very large datasets
• No distributed indexing
• Limited ranking customization
• No advanced NLP processing

---

## POSSIBLE IMPROVEMENTS

• Add stemming and stop-word removal
• Support phrase queries
• Implement evaluation metrics
• Test with larger datasets
• Improve ranking algorithms

---

## LESSONS LEARNED

This project provided hands-on experience with:
• Inverted index structures
• Query parsing
• Ranking models
• Performance evaluation
• Incremental indexing

---

## END OF README

