from app.ingest import load_chunks
def test_all_docs_chunked():
    c = load_chunks()
    assert len({x["meta"]["source"] for x in c}) == 6 and all(x["meta"]["section"] for x in c)
