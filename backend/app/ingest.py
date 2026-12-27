"""PDF -> clean -> section-aware chunks with metadata."""
import re
from pathlib import Path
import fitz
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA = Path(__file__).parent.parent / "data"
CATEGORY = ["Fixed Deposits", "UPI Payments", "Credit Cards", "Savings Accounts", "Personal Loans", "KYC & Security"]
HEADING = re.compile(r"^(Section \d+(\.\d+)*\s*:.*|Q\d+\s*:.*|FAQ\s*\d+.*)$")

def clean(line):
    line = line.replace("■", "₹").replace("**", "")
    line = re.sub(r"(?<![A-Za-z0-9])I(?=\d)", "₹", line)  # rupee sign sometimes extracts as I
    return re.sub(r"[ \t]+", " ", line).strip()

def load_chunks():
    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
    chunks, seen = [], set()
    for i, category in enumerate(CATEGORY, 1):
        name, section, page_no, buf = f"sample_{i}.pdf", "Overview", 1, []
        def flush():
            for part in splitter.split_text("\n".join(buf)):
                if (name, section, part) not in seen and len(part) > 40:
                    seen.add((name, section, part))
                    chunks.append({"id": f"c{len(chunks)}", "text": f"{category} | {section}\n{part}",
                                   "meta": {"source": name, "page": page_no, "section": section, "category": category}})
            buf.clear()
        for n, page in enumerate(fitz.open(DATA / name), 1):
            for line in map(clean, page.get_text().splitlines()):
                if not line or "](#" in line:  # skip blanks and table of contents
                    continue
                if HEADING.match(line):
                    flush(); section, page_no = line[:120], n
                else:
                    if not buf: page_no = n
                    buf.append(line)
        flush()
    return chunks
