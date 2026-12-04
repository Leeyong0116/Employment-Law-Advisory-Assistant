"""Sibling expansion rules for the READ-ONLY experiment (fixed 2026-12-05 before any generation run)."""
import collections
OK_TYPES = {"provision", "definition", "schedule_row"}
MAX_CHUNKS = 12  # production retrieval.max_chunks (retrieved + expansion)

def eligible(CH, x, y, allowed):
    a, b = CH[x], CH[y]
    if a["doc_id"] != b["doc_id"] or not a.get("section") or a["section"] != b["section"] or a["section"] == "2":
        return None
    if a["chunk_type"] == "amendment" or b["chunk_type"] not in OK_TYPES:
        return None
    if allowed is not None and b["jurisdiction"] not in allowed:
        return None
    if b["status"] == "in_force":
        return [y]
    if b["status"] == "superseded":  # never shown without its in-force amendment (forward rule order)
        amends = b.get("amended_by") or []
        if amends and all(m in CH and CH[m]["status"] == "in_force" and (allowed is None or CH[m]["jurisdiction"] in allowed) for m in amends):
            return [*amends, y]
    return None  # deleted, omitted, not_yet_in_force, or an amendment not in force

def by_section(CH):
    idx = collections.defaultdict(list)
    for cid, c in CH.items():  # document order
        idx[(c["doc_id"], c.get("section"))].append(cid)
    return idx

def expand(CH, IDX, top5, context, allowed, variant, pool_rank):
    """Sibling chunk ids to append after the production statute context (B: all, C: controlled)."""
    present, added = set(context), []
    statute_ctx = len(context)
    counts = collections.Counter((CH[c]["doc_id"], CH[c].get("section")) for c in top5)
    for key in dict.fromkeys((CH[c]["doc_id"], CH[c].get("section")) for c in top5):
        if variant == "C" and counts[key] < 2:
            continue
        trigger = next(c for c in top5 if (CH[c]["doc_id"], CH[c].get("section")) == key)
        sibs = IDX[key]
        if variant == "C":
            sibs = sorted(sibs, key=lambda y: (pool_rank.get(y, 99), sibs.index(y)))
        for y in sibs:
            if y in present:
                continue
            group = eligible(CH, trigger, y, allowed)
            if not group:
                continue
            group = [g for g in group if g not in present]
            if variant == "C" and statute_ctx + len(added) + len(group) > MAX_CHUNKS:
                continue
            added += group; present.update(group)
    return added

def _selftest():
    CH = {"X_s1_1": dict(doc_id="d", section="1", chunk_type="provision", status="in_force", jurisdiction="J"),
          "X_s1_2": dict(doc_id="d", section="1", chunk_type="provision", status="deleted", jurisdiction="J"),
          "X_s1_3": dict(doc_id="d", section="1", chunk_type="provision", status="superseded", jurisdiction="J", amended_by=["A_1"]),
          "X_s1_4": dict(doc_id="d", section="1", chunk_type="provision", status="not_yet_in_force", jurisdiction="J"),
          "X_s1_5": dict(doc_id="d", section="1", chunk_type="provision", status="in_force", jurisdiction="J"),
          "A_1": dict(doc_id="a", section="9", chunk_type="amendment", status="in_force", jurisdiction="J"),
          "X_s2_1": dict(doc_id="d", section="2", chunk_type="definition", status="in_force", jurisdiction="J")}
    IDX = by_section(CH)
    assert expand(CH, IDX, ["X_s1_1"], ["X_s1_1"], {"J"}, "B", {}) == ["A_1", "X_s1_3", "X_s1_5"]
    assert expand(CH, IDX, ["X_s1_1"], ["X_s1_1"], {"J"}, "C", {}) == []  # one chunk of s.1: no trigger
    assert expand(CH, IDX, ["X_s1_1", "X_s1_5"], ["X_s1_1", "X_s1_5"], {"J"}, "C", {}) == ["A_1", "X_s1_3"]
    assert expand(CH, IDX, ["X_s1_1"], ["X_s1_1"], {"K"}, "B", {}) == []  # region
    assert expand(CH, IDX, ["X_s2_1"], ["X_s2_1"], None, "B", {}) == []  # interpretation section
_selftest()
