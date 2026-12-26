"""Measure cleaned academic prose locally. Python 3.9+, standard library only."""

import argparse
import csv
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

TOKEN = re.compile(r"\d+(?:[.,]\d+)*|[^\W_]+(?:[-'’][^\W_]+)*")
END = re.compile(r"""[.!?]+[”"')\]]*(?=\s+|$)""")
ABBREV = re.compile(
    r"\b(?:(?i:figs?|eqs?|sec|refs?|dr|prof|mr|ms|mt|vs|cf|approx|e\.g|i\.e)|[A-Z])\.$"
)
BANDS = ("1-15", "16-30", "31+")


def band(n):
    return BANDS[(n > 15) + (n > 30)]


def sentences(text):
    """Conservative English fallback. Supply explicit boundaries for tricky prose."""
    text = " ".join(text.split())
    start = 0
    for mark in END.finditer(text):
        tail = text[mark.end():].lstrip()
        chunk = text[start:mark.end()].strip()
        if tail and (ABBREV.search(chunk) or tail[0].islower()
                     or (chunk.endswith("et al.") and tail.startswith("("))):
            continue
        yield chunk
        start = mark.end()
    if text[start:].strip():
        yield text[start:].strip()


def sequences(passage):
    """Count words and retain punctuation boundaries for phrase mining."""
    if isinstance(passage, str):
        passage = list(sentences(passage))
    if not isinstance(passage, list) or not passage:
        raise ValueError("Each passage needs text or a list of sentences")
    for sentence in passage:
        if not isinstance(sentence, str):
            raise ValueError("Each sentence must be text")
        line = unicodedata.normalize("NFKC", sentence).casefold().replace("’", "'")
        spans = list(TOKEN.finditer(line))
        if not spans:
            raise ValueError("Remove empty sentences or separate discontinuous passages")
        runs = [[]]
        end = 0
        for match in spans:
            if line[end:match.start()].strip():
                runs.append([])
            runs[-1].append(match.group())
            end = match.end()
        yield len(spans), runs


def distribution(passages, binned=False):
    """A passage's last sentence contributes to P(n) but has no successor."""
    counts = Counter()
    pairs = defaultdict(Counter)
    for lengths in passages:
        if binned:
            lengths = [band(n) for n in lengths]
        counts.update(lengths)
        for n, m in zip(lengths, lengths[1:]):
            pairs[n][m] += 1
    total = sum(counts.values())
    rows = {}
    for n in sorted(counts):
        successors = sum(pairs[n].values())
        rows[n] = {
            "count": counts[n], "p": counts[n] / total,
            "successors": successors,
            "next": {m: {"count": num, "p": num / successors}
                     for m, num in sorted(pairs[n].items())},
        }
    return rows


def summarize(papers):
    passages = [seq for paper in papers for seq in paper["lengths"]]
    lengths = [n for seq in passages for n in seq]
    return {
        "papers": len(papers), "sentences": len(lengths), "words": sum(lengths),
        "pairs": len(lengths) - len(passages),
        "mean": statistics.mean(lengths), "median": statistics.median(lengths),
        "exact": distribution(passages), "bands": distribution(passages, True),
    }


def analyze(records):
    papers = {}
    terms = defaultdict(Counter)
    for item in records:
        key, position = item["id"], item["position"]
        if (not isinstance(key, str) or not re.fullmatch(r"[\w][\w./:-]*", key)
                or key in papers):
            raise ValueError(f"Missing or repeated work ID: {key!r}")
        if type(position) is not int or position < 1:
            raise ValueError("Use one-based author positions")
        if not isinstance(item["passages"], list) or not item["passages"]:
            raise ValueError(f"No passages for {key}")
        lengths = []
        for passage in item["passages"]:
            seq = []
            for n, runs in sequences(passage):
                seq.append(n)
                for run in runs:
                    for i, word in enumerate(run):
                        if not word.isalpha():
                            continue
                        terms[word][key] += 1
                        for size in range(2, min(6, len(run) - i) + 1):
                            if not run[i + size - 1].isalpha():
                                break
                            terms[" ".join(run[i:i + size])][key] += 1
            lengths.append(seq)
        papers[key] = {"position": position, "lengths": lengths}
    if not papers:
        raise ValueError("No papers")
    by_position = {pos: summarize([p for p in papers.values() if p["position"] == pos])
                   for pos in sorted({p["position"] for p in papers.values()})}
    return {"papers": papers, "all": summarize(papers.values()),
            "by_position": by_position}, terms


def ranks(terms, papers, selected=None):
    """Rank by distinct lead papers, then total papers, hits and spelling."""
    rows = []
    for term in terms if selected is None else set(selected):
        if term not in terms:
            raise ValueError(f"Term absent from sample: {term!r}")
        counts = terms[term]
        lead = [key for key in counts if papers[key]["position"] == 1]
        rows.append((term, len(lead), len(counts), sum(counts.values()),
                     sum(counts[k] for k in lead), "|".join(sorted(counts))))
    return sorted(rows, key=lambda r: (-r[1], -r[2], -r[3], r[0]))


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["rank", "term", "first_papers", "papers", "hits", "first_hits", "source_ids"])
        for rank, row in enumerate(rows, 1):
            writer.writerow([rank, *row])


def check_valency(sample, discovery):
    """Check membership against saved Valency responses before processing any text."""
    def identity(reply, query):
        person = reply.get("person") or {}
        if (reply.get("query_type") != query or reply.get("status") != "resolved"
                or reply.get("degraded") or reply.get("resolved") is False
                or not person.get("author_id")):
            raise ValueError("Valency discovery requires a resolved, non-degraded response")
        return person["author_id"]

    def paper_id(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Missing Valency paper ID")
        return value

    author = identity(discovery.get("profile", {}), "author_profile")
    pages = discovery.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ValueError("Missing Valency author_papers response")
    confirmed = set()
    for page in pages:
        if identity(page, "author_papers") != author:
            raise ValueError("Different Valency author in discovery results")
        for row in page["papers"]:
            if row.get("identity_confirmed", True) is True:
                confirmed.add(paper_id(row.get("id") or row.get("paper_id")))
    for check in discovery.get("checks", []):
        reply = check["response"]
        if (identity(reply, "author_profile") != author
                or reply.get("byline_confirmed") is not True):
            raise ValueError("Unconfirmed Valency byline")
        confirmed.add(paper_id(check.get("paper_id")))
    for work in sample:
        if work["id"] not in confirmed:
            raise ValueError(f"Paper outside confirmed Valency results: {work['id']!r}")


def profile_directory(person, family=None, given=None, orcid=None):
    """Build a portable directory name. Keep the full identity to detect collisions."""
    def part(value):
        return "".join(c for c in unicodedata.normalize("NFKD", value.casefold()) if c.isalnum())

    name = person.get("display_name") or ""
    if not (family and given):
        if "," in name:
            surname, first = name.split(",", 1)
        else:
            first, _, surname = name.strip().rpartition(" ")
        family, given = family or surname, given or first
    family, initial = part(family), part(given)[:1]
    if not family or not initial:
        raise ValueError("Supply --family-name and --given-name for this author")

    def normalize(value):
        if not value:
            return None
        value = re.sub(r"^https?://orcid\.org/", "", value.strip().lower()).rstrip("/")
        if not re.fullmatch(r"(?:[0-9]{4}-){3}[0-9]{3}[0-9x]|[0-9]{15}[0-9x]", value):
            raise ValueError("Expected a full ORCID")
        digits = value.replace("-", "")
        return "-".join(digits[i:i+4] for i in range(0, 16, 4)).upper()

    verified, supplied = normalize(person.get("orcid")), normalize(orcid)
    if verified and supplied and verified != supplied:
        raise ValueError("ORCID conflicts with the resolved Valency profile")
    full = verified or supplied
    author = person.get("author_id")
    suffix = full[-4:].lower() if full else part(author or "noorcid")
    output = Path("voices") / f"{family}_{initial}_{suffix}"
    identity = {"author_id": author, "orcid": full, "display_name": name or f"{given} {family}"}
    marker = output / "author.json"
    if output.is_symlink() or marker.is_symlink():
        raise ValueError("Choose an explicit output for a linked profile")
    if output.exists() and any(output.iterdir()):
        saved = json.loads(marker.read_text(encoding="utf-8")) if marker.is_file() else {}
        if not (full and saved.get("orcid") == full or
                not full and author and saved.get("author_id") == author and not saved.get("orcid")):
            raise ValueError("Profile already exists without matching identity. Choose an explicit output")
    return output, identity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Cleaned sample, or rhythm.json with --after")
    parser.add_argument("output", type=Path, nargs="?", help="Directory for analysis files")
    parser.add_argument("--review", type=Path, help="Approved idioms and uncommon_words as JSON lists")
    parser.add_argument("--valency", type=Path, help="Validate work IDs against saved Valency discovery responses")
    parser.add_argument("--family-name", help="Family name for automatic profile naming")
    parser.add_argument("--given-name", help="Given name or initial for automatic profile naming")
    parser.add_argument("--orcid", help="Full ORCID for automatic profile naming")
    parser.add_argument("--after", type=int, help="Look up successors of this sentence length in words")
    parser.add_argument("--position", type=int, help="Restrict lookup to this one-based byline position")
    args = parser.parse_args()
    if args.after is not None:
        if args.after < 1 or args.output or args.review or args.valency or args.family_name or args.given_name or args.orcid:
            parser.error("Use rhythm.json --after N with positive N and no output or review")
        report = json.loads(args.input.read_text(encoding="utf-8"))
        if args.position is not None and str(args.position) not in report["by_position"]:
            parser.error("No works at that byline position")
        group = report["all"] if args.position is None else report["by_position"][str(args.position)]
        n = args.after
        print(json.dumps({
            "position": args.position, "sentences": group["sentences"], "median": group["median"],
            "words": n, "exact": group["exact"].get(str(n)),
            "band": band(n), "binned": group["bands"].get(band(n)),
        }))
        return
    if args.position is not None:
        parser.error("Use --position with --after")
    if args.output and (args.family_name or args.given_name or args.orcid):
        parser.error("Omit the output directory to use automatic profile naming")
    sample = json.loads(args.input.read_text(encoding="utf-8"))
    person = {}
    if args.valency:
        discovery = json.loads(args.valency.read_text(encoding="utf-8"))
        check_valency(sample, discovery)
        person = discovery["profile"]["person"]
    output = args.output
    if output is None:
        output, identity = profile_directory(person, args.family_name, args.given_name, args.orcid)
    report, terms = analyze(sample)
    files = {}
    if args.review:
        review = json.loads(args.review.read_text(encoding="utf-8"))
        for category, phrase in [("idioms", True), ("uncommon_words", False)]:
            entries = review[category]
            if not isinstance(entries, list) or any((" " in t) != phrase for t in entries):
                raise ValueError(f"Invalid {category} selection")
            files[category] = ranks(terms, report["papers"], entries)[:100]
    else:
        candidates = [t for t, c in terms.items() if
                      (" " in t and sum(c.values()) >= 2) or (" " not in t and len(t) >= 4)]
        files["candidates"] = ranks(terms, report["papers"], candidates)
    output.mkdir(parents=True, exist_ok=True)
    if args.output is None:
        (output / "author.json").write_text(json.dumps(identity, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(output)
    (output / "rhythm.json").write_text(json.dumps(report, ensure_ascii=False) + "\n", encoding="utf-8")
    for name, rows in files.items():
        write_rows(output / f"{name}.csv", rows)


if __name__ == "__main__":
    main()
