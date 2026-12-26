# voter_search.py — GitHub-hosted voter JSON database search tool
# Usage:
#   python voter_search.py                      (interactive)
#   python voter_search.py --name "শাপলা" --father "হাছন" --mother "রোকিয়া"
#   python voter_search.py --file 3201.json --name "শাপলা"
import os, json, glob, argparse, sys, unicodedata

DATA_DIR = "data"

def normalize(s):
    """বাংলা/ইংরেজি মিশ্রণে সার্চের জন্য সামান্য নরমালাইজ"""
    if not s:
        return ""
    s = s.strip()
    # একাধিক স্পেস → এক
    s = " ".join(s.split())
    return s.lower()

def load_all_files(file_filter=None):
    pattern = os.path.join(DATA_DIR, file_filter if file_filter else "*.json")
    files = sorted(glob.glob(pattern))
    if not files:
        print(f"[!] {DATA_DIR}/-এ কোনো JSON ফাইল পাওয়া যায়নি")
        sys.exit(1)
    return files

def search_in_file(path, name=None, father=None, mother=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"[!] {path} পড়তে সমস্যা: {e}")
        return []

    if not isinstance(data, list):
        data = [data]

    hits = []
    n, fa, mo = normalize(name), normalize(father), normalize(mother)

    for rec in data:
        if not isinstance(rec, dict):
            continue
        rn = normalize(rec.get("name", ""))
        rf = normalize(rec.get("father", ""))
        rm = normalize(rec.get("mother", ""))

        # সব শর্ত দিলে সব মিলতে হবে (AND); যেটা দেওয়া হয়নি সেটা বাদ
        if n and n not in rn:
            continue
        if fa and fa not in rf:
            continue
        if mo and mo not in rm:
            continue
        hits.append(rec)
    return hits

def pretty_print(path, hits):
    print(f"\n📄 {os.path.basename(path)} — {len(hits)} ম্যাচ")
    print("=" * 70)
    for i, r in enumerate(hits, 1):
        print(f"[{i}] Serial: {r.get('serial','')}")
        print(f"    নাম:        {r.get('name','')}")
        print(f"    ভোটার নং:   {r.get('voter_no','')}")
        print(f"    পিতা:       {r.get('father','')}")
        print(f"    মাতা:       {r.get('mother','')}")
        print(f"    পেশা:       {r.get('profession','')}")
        print(f"    জন্মতারিখ:  {r.get('birth_date','')}")
        print(f"    ঠিকানা:     {r.get('address','')}")
        print(f"    পোস্ট কোড:  {r.get('post_code','')}")
        print("-" * 70)

def interactive():
    print("=== Voter Database Search ===")
    files = load_all_files()
    print(f"[+] মোট {len(files)} টা ফাইল পাওয়া গেছে:")
    for f in files:
        print(f"    • {f}")

    print("\nইনপুট দাও (ফাঁকা রাখলে সেই শর্ত বাদ যাবে):")
    name   = input("নাম:        ").strip() or None
    father = input("পিতার নাম:  ").strip() or None
    mother = input("মাতার নাম:  ").strip() or None

    if not any([name, father, mother]):
        print("[!] অন্তত একটা শর্ত দাও")
        return

    total = 0
    for path in files:
        hits = search_in_file(path, name, father, mother)
        if hits:
            pretty_print(path, hits)
            total += len(hits)

    print(f"\n✅ মোট {total} টা ম্যাচ পাওয়া গেছে {len(files)} টা ফাইলে")

def main():
    ap = argparse.ArgumentParser(description="Voter JSON search")
    ap.add_argument("--name", help="নাম")
    ap.add_argument("--father", help="পিতার নাম")
    ap.add_argument("--mother", help="মাতার নাম")
    ap.add_argument("--file", help="নির্দিষ্ট ফাইল (যেমন 3201.json)")
    args = ap.parse_args()

    if not any([args.name, args.father, args.mother]):
        interactive()
        return

    files = load_all_files(args.file)
    total = 0
    for path in files:
        hits = search_in_file(path, args.name, args.father, args.mother)
        if hits:
            pretty_print(path, hits)
            total += len(hits)
    print(f"\n✅ মোট {total} টা ম্যাচ")

if __name__ == "__main__":
    main()
