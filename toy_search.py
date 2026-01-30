import os
import time
from pathlib import Path

from whoosh import index
from whoosh.fields import Schema, TEXT, ID
from whoosh.qparser import QueryParser

INDEX_DIR = "indexdir"
DOCS_DIR = "docs"

schema = Schema(

    path=ID(stored=True, unique=True),
    content=TEXT(stored=True)

)

def ensure_index():

    if not os.path.exists(INDEX_DIR):
        os.mkdir(INDEX_DIR)

    if not index.exists_in(INDEX_DIR):
        ix = index.create_in(INDEX_DIR, schema)
    else:
        ix = index.open_dir(INDEX_DIR)

    return ix

def reset_index_dir():

    if os.path.exists(INDEX_DIR):
        for f in Path(INDEX_DIR).glob("*"):
            f.unlink()

    if not os.path.exists(INDEX_DIR):
        os.mkdir(INDEX_DIR)

def add_docs(ix, doc_paths):

    writer = ix.writer()

    for p in doc_paths:
        text = Path(p).read_text(encoding="utf-8")
        writer.update_document(path=str(p), content=text)

    writer.commit()

def search(ix, query_text, limit=10):

    with ix.searcher() as searcher:
        parser = QueryParser("content", ix.schema)
        query = parser.parse(query_text)
        results = searcher.search(query, limit=limit)

        output = []
        for r in results:
            output.append((r["path"], r.score))

        return output

def show_5_terms(ix):

    with ix.searcher() as searcher:
        terms = []

        for t in searcher.lexicon("content"):
            if isinstance(t, bytes):
                term_str = t.decode("utf-8")
            else:
                term_str = str(t)

            terms.append(term_str)

            if len(terms) >= 5:
                break

        return terms

def unique_tag_for(doc_path):

    lines = Path(doc_path).read_text(encoding="utf-8").splitlines()

    if len(lines) == 0:
        return ""

    return lines[0].strip()

def parse_topic_for(doc_path):

    lines = Path(doc_path).read_text(encoding="utf-8").splitlines()

    for line in lines:
        cleaned = line.strip().lower()

        if cleaned.startswith("topic:"):
            parts = cleaned.split(":", 1)

            if len(parts) == 2:
                return parts[1].strip()

    return ""

def pick_two_terms_from_doc(doc_path, topic_term):

    """
    Pick TWO real terms from the doc that are:
      - not the unique tag
      - not 'topic:' or the topic term itself
      - length >= 4
      - distinct from each other
    """

    text = Path(doc_path).read_text(encoding="utf-8")
    tokens = text.split()

    chosen = []

    for tok in tokens:

        cleaned = tok.strip().lower()

        if cleaned.startswith("uniquetag"):
            continue

        if cleaned.startswith("topic:"):
            continue

        if cleaned == topic_term:
            continue

        if len(cleaned) < 4:
            continue

        already = False
        for t in chosen:
            if t == cleaned:
                already = True

        if already:
            continue

        chosen.append(cleaned)

        if len(chosen) == 2:
            return chosen[0], chosen[1]

    if len(chosen) == 1:
        return chosen[0], "model"

    return "model", "training"

def find_doc_rank(results, doc_path):

    rank = 1

    for (p, score) in results:
        if p == doc_path:
            return rank
        rank += 1

    return -1

def print_results_until_doc(results, doc_path):

    """
    Prints result lines up to and including the target doc if it appears.
    """

    rank = 1

    for (p, score) in results:
        print(rank, p, score)

        if p == doc_path:
            print("^^^ Target document found here ^^^")
            return

        rank += 1

    print("Document not found in results.")

def doc_in_results(doc_path, results):

    for (p, _) in results:
        if p == doc_path:
            return True
        
    return False

def measure_search_latency(ix, queries, repeats=30, limit=10):

    total = 0.0
    count = 0

    for qtext in queries:
        for _ in range(repeats):
            start = time.time()
            _ = search(ix, qtext, limit=limit)
            total += (time.time() - start)
            count += 1

    if count == 0:
        return 0.0

    return total / count

def scalability_experiment(all_docs, Ks, queries):

    print("\nSCALABILITY TEST: latency (seconds) vs number of documents")
    print("Queries used:", queries)
    print("Format: K_docs, avg_search_seconds\n")

    rows = []

    for k in Ks:

        reset_index_dir()
        ix = index.create_in(INDEX_DIR, schema)

        subset = all_docs[:k]
        add_docs(ix, subset)

        avg = measure_search_latency(ix, queries, repeats=30, limit=10)
        rows.append((k, avg))

        print(k, avg)

    return rows

def build_three_term_query(doc_path):

    topic_term = parse_topic_for(doc_path)

    if topic_term == "":
        topic_term = "model"

    term1, term2 = pick_two_terms_from_doc(doc_path, topic_term)
    query_text = topic_term + " AND " + term1 + " AND " + term2

    return query_text, topic_term, term1, term2

def verify_100_added_docs_are_searchable(ix, newly_added_docs):

    """
    For each newly added doc, build a 3-term related query from its own content:
      topic AND term1 AND term2
    Then confirm the doc appears in the results (with a generous limit).
    """

    print("\nVERIFYING 100 ADDED DOCS ARE SEARCHABLE (USING 3-TERM RELATED QUERIES)")

    found_count = 0
    missing = []

    for doc_path in newly_added_docs:
        
        query_text, topic_term, term1, term2 = build_three_term_query(doc_path)

        results = search(ix, query_text, limit=500)
        rank = find_doc_rank(results, doc_path)

        if rank != -1:
            found_count += 1
        else:
            missing.append(doc_path)

    print("Documents found:", found_count, "/ 100")

    if len(missing) == 0:
        print("SUCCESS: All 100 added documents are indexed and searchable using 3-term related queries.")

    else:
        print("ERROR: Missing documents (showing up to 10):")
        shown = 0
        for d in missing:
            print(d)
            shown += 1
            if shown >= 10:
                break

def main():

    all_docs = []

    for p in Path(DOCS_DIR).glob("*.txt"):
        all_docs.append(str(p))

    all_docs.sort()

    if len(all_docs) < 201:
        raise SystemExit("Need at least 201 docs in ./docs (100 + 1 + 100).")

    reset_index_dir()
    ix = index.create_in(INDEX_DIR, schema)

    # STEP1: Index initial 100 docs
    initial_100 = all_docs[:100]
    add_docs(ix, initial_100)
    print("STEP1: Indexed initial 100 docs.")

    # STEP2: Show 5 example index terms
    terms = show_5_terms(ix)
    print("STEP2: Five example index terms:", terms)

    # STEP2: Meaningful searches on initial 100 docs (TA-friendly)
    meaningful_queries = ["training", "embedding", "coach", "therapy", "database"]
    print("\nSTEP2: Meaningful searches on initial 100 docs:")

    for q in meaningful_queries:
        results = search(ix, q, limit=5)
        print("Query:", q, "->", results)

    # STEP3: Add 1 doc
    added_doc = all_docs[100]
    add_docs(ix, [added_doc])
    print("\nSTEP3: Added 1 doc:", added_doc)

    # STEP3: Backup proof: unique tag (simple)
    tag = unique_tag_for(added_doc)
    tag_results = search(ix, tag, limit=5)
    print("STEP3: Unique tag backup proof:", tag, "->", tag_results)

    # STEP3: Main proof: 3-term related query from the added doc + print until rank
    query_text, topic_term, term1, term2 = build_three_term_query(added_doc)
    print("STEP3: Added doc topic term:", topic_term)
    print("STEP3: Added doc term1:", term1)
    print("STEP3: Added doc term2:", term2)
    print("STEP3: 3-term query:", query_text)

    results3 = search(ix, query_text, limit=500)
    rank3 = find_doc_rank(results3, added_doc)

    print("STEP3: Added doc rank in 3-term query results:", rank3)
    print("STEP3: Added doc found by 3-term query?", rank3 != -1)
    print("STEP3: Printing results up to the added document:")
    print_results_until_doc(results3, added_doc)

    # STEP4: Add 100 docs
    next_100 = all_docs[101:201]
    add_docs(ix, next_100)
    print("\nSTEP4: Added 100 more docs (total should now be 201).")

    print("\nSTEP4: Meaningful searches after adding 100 docs:")
    for q in meaningful_queries:
        results = search(ix, q, limit=5)
        print("Query:", q, "->", results)

    # STEP4: Prove ALL 100 newly added docs are searchable with related 3-term queries
    verify_100_added_docs_are_searchable(ix, next_100)

    # STEP5: Scalability measurement (search latency vs #documents)
    Ks = [100, 200, 300, 400, 500, 600, 700]
    scalability_experiment(all_docs, Ks, meaningful_queries)

if __name__ == "__main__":
    main()
