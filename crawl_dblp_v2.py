#!/usr/bin/env python3
"""
Crawl federated learning papers from DBLP for CCF venues (2024-2026).
Robust version with longer delays, retries, and partial save.
"""
import requests
import json
import time
import re
import os
import sys
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DBLP_SEARCH = "https://dblp.org/search/publ/api"
OUTPUT_PATH = r"C:/Users/user/Desktop/FL-CCF-Explorer/dblp_papers.json"
DELAY = 6  # seconds between requests

# Create session with retries
session = requests.Session()
retry = Retry(total=3, backoff_factor=5, status_forcelist=[429, 500, 502, 503])
session.mount('https://', HTTPAdapter(max_retries=retry))

VENUES = [
    # A-class conferences
    ("nips", "NeurIPS", "neurips", True),
    ("icml", "ICML", "icml", True),
    ("iclr", "ICLR", "iclr", True),
    ("aaai", "AAAI", "aaai", True),
    ("ijcai", "IJCAI", "ijcai", True),
    ("cvpr", "CVPR", "cvpr", True),
    ("ccs", "CCS", "ccs", True),
    ("sp", "S&P", "sp", True),
    ("uss", "USENIX Security", "uss", True),
    ("ndss", "NDSS", "ndss", True),
    ("kdd", "SIGKDD", "kdd", True),
    ("infocom", "INFOCOM", "infocom", True),
    # A-class journals
    ("tpami", "TPAMI", "IEEE Trans. Pattern Anal. Mach. Intell.", False),
    ("jmlr", "JMLR", "J. Mach. Learn. Res.", False),
    ("tifs", "TIFS", "IEEE Trans. Inf. Forensics Secur.", False),
    ("tdsc", "TDSC", "IEEE Trans. Dependable Secur. Comput.", False),
    ("tkde", "TKDE", "IEEE Trans. Knowl. Data Eng.", False),
    ("tmc", "TMC", "IEEE Trans. Mob. Comput.", False),
    ("ton", "TON", "IEEE/ACM Trans. Netw.", False),
    ("jsac", "JSAC", "IEEE J. Sel. Areas Commun.", False),
    # B-class conferences
    ("esorics", "ESORICS", "esorics", True),
    ("icdm", "ICDM", "icdm", True),
    ("pkdd", "ECML-PKDD", "ecml/pkdd", True),
    ("socc", "SoCC", "socc", True),
    ("srds", "SRDS", "srds", True),
    ("dsn", "DSN", "dsn", True),
    ("icdcs", "ICDCS", "icdcs", True),
    # B-class journals
    ("tnnls", "TNNLS", "IEEE Trans. Neural Networks Learn. Syst.", False),
    ("cybernetics", "Cybernetics", "IEEE Trans. Cybern.", False),
    ("pr", "PR", "Pattern Recognit.", False),
    ("is", "Information Sciences", "Inf. Sci.", False),
    ("tcc", "TCC", "IEEE Trans. Cloud Comput.", False),
    ("tops", "TOPS", "ACM Trans. Priv. Secur.", False),
    ("jair", "JAIR", "J. Artif. Intell. Res.", False),
    ("nn", "Neural Networks", "Neural Networks", False),
    ("dcc", "DCC", "Des. Codes Cryptogr.", False),
    # C-class journals
    ("fgcs", "FGCS", "Future Gener. Comput. Syst.", False),
    ("iotj", "IoT", "IEEE Internet Things J.", False),
    ("nc", "Neurocomputing", "Neurocomputing", False),
    ("kbs", "KBS", "Knowl. Based Syst.", False),
    ("eswa", "ESWA", "Expert Syst. Appl.", False),
    ("jisa", "JISA", "J. Inf. Secur. Appl.", False),
    ("scn", "SCN", "Secur. Commun. Networks", False),
    ("tiot", "TIOT", "ACM Trans. Internet Things", False),
    ("tiis", "TIIS", "ACM Trans. Interact. Intell. Syst.", False),
]

YEARS = [2024, 2025, 2026]

def search_dblp(query, max_results=50):
    params = {"q": query, "format": "json", "h": max_results}
    resp = session.get(DBLP_SEARCH, params=params, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return data.get("result", {}).get("hits", {}).get("hit", [])

def is_fl_related(title):
    title_lower = title.lower()
    terms = ["federat", "fedavg", "fedprox", "fedbn", "fednova", "fedmix",
             "fedfree", "fedsca", "fedboost", "pfl ", "split federated",
             "cross-silo federated", "cross-device federated"]
    return any(t in title_lower for t in terms)

def extract_paper(hit):
    info = hit.get("info", {})
    title = info.get("title", "")
    if isinstance(title, list):
        title = title[0] if title else ""
    year = info.get("year", "")
    authors_info = info.get("authors", {}).get("author", [])
    if isinstance(authors_info, dict):
        authors_info = [authors_info]
    names = []
    for a in authors_info:
        name = a.get("text", "") if isinstance(a, dict) else str(a)
        names.append(name)
    authors = ", ".join(names[:3]) + (", et al." if len(names) > 3 else "")
    return {"title": title, "year": int(year) if year else 0, "authors": authors}

def crawl_venue(venue_name, search_prefix, is_conf):
    papers = []
    for year in YEARS:
        query = f"federated venue:{search_prefix} year:{year}"
        try:
            hits = search_dblp(query)
            for h in hits:
                p = extract_paper(h)
                if p["year"] == year and is_fl_related(p["title"]):
                    papers.append(p)
            sys.stdout.write(f" {year}:{len([h for h in hits if is_fl_related(extract_paper(h)['title']) and extract_paper(h)['year']==year])}")
        except Exception as e:
            sys.stdout.write(f" {year}:ERR")
            # Extra delay on error
            time.sleep(10)
        sys.stdout.flush()
        time.sleep(DELAY)
    
    # Dedup
    seen, unique = set(), []
    for p in papers:
        key = re.sub(r'[^a-z0-9]', '', p['title'].lower())
        if key and key not in seen:
            seen.add(key)
            unique.append(p)
    return unique

def main():
    # Load partial results if exist
    results = {}
    if os.path.exists(OUTPUT_PATH):
        with open(OUTPUT_PATH, 'r', encoding='utf-8') as f:
            results = json.load(f)
        print(f"Loaded {len(results)} venues from previous run")
    
    print(f"Crawling {len(VENUES)} venues, {DELAY}s delay between requests...")
    for i, (key, name, prefix, is_conf) in enumerate(VENUES):
        if name in results and len(results[name]) > 0:
            print(f"[{i+1}/{len(VENUES)}] {name}: SKIP ({len(results[name])} papers cached)")
            continue
        
        print(f"[{i+1}/{len(VENUES)}] {name}:", end="", flush=True)
        papers = crawl_venue(name, prefix, is_conf)
        results[name] = papers
        print(f" => {len(papers)} total")
        
        # Save after each venue
        with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
    
    total = sum(len(v) for v in results.values())
    print(f"\nDone! {total} papers from {len(results)} venues")
    print(f"Saved to: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
