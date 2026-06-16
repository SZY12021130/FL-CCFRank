#!/usr/bin/env python3
"""
Crawl federated learning papers from DBLP for CCF venues (2024-2026).
"""
import requests
import json
import time
import re
import sys

# DBLP API endpoint
DBLP_SEARCH = "https://dblp.org/search/publ/api"

# Venue configs: (venue_key, display_name, search_prefix)
# For conferences: search_prefix = "venue_key year"
# For journals: search_prefix = "journal_abbrev year"
VENUES = [
    # A-class conferences
    ("nips", "NeurIPS", "neurips"),
    ("icml", "ICML", "icml"),
    ("iclr", "ICLR", "iclr"),
    ("aaai", "AAAI", "aaai"),
    ("ijcai", "IJCAI", "ijcai"),
    ("cvpr", "CVPR", "cvpr"),
    ("ccs", "CCS", "ccs"),
    ("sp", "S&P", "sp"),
    ("uss", "USENIX Security", "uss"),
    ("ndss", "NDSS", "ndss"),
    ("kdd", "SIGKDD", "kdd"),
    ("infocom", "INFOCOM", "infocom"),
    # A-class journals
    ("tpami", "TPAMI", "IEEE Trans. Pattern Anal. Mach. Intell."),
    ("jmlr", "JMLR", "J. Mach. Learn. Res."),
    ("tifs", "TIFS", "IEEE Trans. Inf. Forensics Secur."),
    ("tdsc", "TDSC", "IEEE Trans. Dependable Secur. Comput."),
    ("tkde", "TKDE", "IEEE Trans. Knowl. Data Eng."),
    ("tmc", "TMC", "IEEE Trans. Mob. Comput."),
    ("ton", "TON", "IEEE/ACM Trans. Netw."),
    ("jsac", "JSAC", "IEEE J. Sel. Areas Commun."),
    # B-class conferences
    ("esorics", "ESORICS", "esorics"),
    ("icdm", "ICDM", "icdm"),
    ("pkdd", "ECML-PKDD", "ecml/pkdd"),
    ("socc", "SoCC", "socc"),
    ("srds", "SRDS", "srds"),
    ("dsn", "DSN", "dsn"),
    ("icdcs", "ICDCS", "icdcs"),
    # B-class journals
    ("tnnls", "TNNLS", "IEEE Trans. Neural Networks Learn. Syst."),
    ("cybernetics", "Cybernetics", "IEEE Trans. Cybern."),
    ("pr", "PR", "Pattern Recognit."),
    ("is", "Information Sciences", "Inf. Sci."),
    ("tcc", "TCC", "IEEE Trans. Cloud Comput."),
    ("tops", "TOPS", "ACM Trans. Priv. Secur."),
    ("jair", "JAIR", "J. Artif. Intell. Res."),
    ("nn", "Neural Networks", "Neural Networks"),
    ("dcc", "DCC", "Des. Codes Cryptogr."),
    # C-class journals
    ("fgcs", "FGCS", "Future Gener. Comput. Syst."),
    ("iotj", "IoT", "IEEE Internet Things J."),
    ("nc", "Neurocomputing", "Neurocomputing"),
    ("kbs", "KBS", "Knowl. Based Syst."),
    ("eswa", "ESWA", "Expert Syst. Appl."),
    ("jisa", "JISA", "J. Inf. Secur. Appl."),
    ("scn", "SCN", "Secur. Commun. Networks"),
    ("tiot", "TIOT", "ACM Trans. Internet Things"),
    ("tiis", "TIIS", "ACM Trans. Interact. Intell. Syst."),
]

YEARS = [2024, 2025, 2026]
FL_KEYWORDS = ["federated learning", "federated", "federated training", 
               "federated optimization", "federated model", "federated system",
               "federated inference", "federated recommendation",
               "federated graph", "federated reinforcement"]

def search_dblp(query, max_results=100):
    """Search DBLP and return paper list."""
    params = {
        "q": query,
        "format": "json",
        "h": max_results
    }
    try:
        resp = requests.get(DBLP_SEARCH, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        hits = data.get("result", {}).get("hits", {}).get("hit", [])
        return hits
    except Exception as e:
        print(f"  [ERROR] {e}")
        return []

def is_fl_related(title):
    """Check if a paper title is related to federated learning."""
    title_lower = title.lower()
    fl_terms = ["federated", "federat", "fl ", " fl,", " fl.", " fl ", 
                "fedavg", "fedprox", "fedbn", "fedsca", "fednova",
                "fedboost", "fedmix", "fedfree"]
    return any(term in title_lower for term in fl_terms)

def extract_paper_info(hit):
    """Extract paper info from a DBLP hit."""
    info = hit.get("info", {})
    title = info.get("title", "")
    if isinstance(title, list):
        title = title[0] if title else ""
    
    year = info.get("year", "")
    venue = info.get("venue", "")
    
    # Extract authors
    authors_info = info.get("authors", {}).get("author", [])
    if isinstance(authors_info, dict):
        authors_info = [authors_info]
    author_names = []
    for a in authors_info:
        if isinstance(a, dict):
            name = a.get("text", "")
        else:
            name = str(a)
        author_names.append(name)
    
    if len(author_names) > 3:
        authors_str = ", ".join(author_names[:3]) + ", et al."
    else:
        authors_str = ", ".join(author_names)
    
    return {
        "title": title,
        "year": int(year) if year else 0,
        "authors": authors_str,
        "venue_dblp": venue if isinstance(venue, str) else str(venue),
    }

def crawl_venue(venue_key, venue_name, search_prefix, is_conf=True):
    """Crawl papers for a specific venue and years."""
    all_papers = []
    
    for year in YEARS:
        if is_conf:
            query = f"federated venue:{search_prefix} year:{year}"
        else:
            query = f"federated venue:{search_prefix} year:{year}"
        
        print(f"  Querying {venue_name} {year}... ", end="", flush=True)
        hits = search_dblp(query)
        
        fl_papers = []
        for hit in hits:
            paper = extract_paper_info(hit)
            if paper["year"] == year and is_fl_related(paper["title"]):
                fl_papers.append(paper)
        
        print(f"found {len(fl_papers)} FL papers")
        all_papers.extend(fl_papers)
        time.sleep(1.2)  # Rate limiting
    
    # Deduplicate by title (normalized)
    seen = set()
    unique = []
    for p in all_papers:
        key = re.sub(r'[^a-z0-9]', '', p['title'].lower())
        if key and key not in seen:
            seen.add(key)
            unique.append(p)
    
    return unique

def main():
    print("=" * 60)
    print("DBLP Federated Learning Paper Crawler")
    print("=" * 60)
    
    all_results = {}
    
    for i, (key, name, prefix) in enumerate(VENUES):
        is_conf = i < 12 or (12 <= i < 20 and i < 12 + 8)
        # Determine if conference or journal based on position
        is_conf = key in ["nips", "icml", "iclr", "aaai", "ijcai", "cvpr", 
                          "ccs", "sp", "uss", "ndss", "kdd", "infocom",
                          "esorics", "icdm", "pkdd", "socc", "srds", "dsn", "icdcs"]
        
        print(f"\n[{i+1}/{len(VENUES)}] Crawling {name} ({'conference' if is_conf else 'journal'})...")
        papers = crawl_venue(key, name, prefix, is_conf)
        if papers:
            all_results[name] = papers
            for p in papers:
                print(f"    - [{p['year']}] {p['title'][:70]}")
    
    # Save results
    output_path = r"C:\Users\user\Desktop\FL-CCF-Explorer\dblp_papers.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    total = sum(len(v) for v in all_results.values())
    print(f"\n{'=' * 60}")
    print(f"Total: {total} papers from {len(all_results)} venues")
    print(f"Saved to: {output_path}")
    print(f"{'=' * 60}")

if __name__ == "__main__":
    main()
