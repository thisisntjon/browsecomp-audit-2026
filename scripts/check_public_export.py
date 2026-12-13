"""Check the metadata-only public BrowseComp export. No benchmark payloads."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARIES = {
    "contradictory_false_constraint": "A constraint was classified as contradictory or false.",
    "brittle_exact_match_grader": "The answer-matching rule was classified as brittle.",
    "unverifiable_dead_source": "The supporting source could not be verified.",
    "non_unique_multiple_valid": "The constraints were classified as admitting multiple valid answers.",
    "temporal_drift": "The answer was classified as dependent on a changing fact.",
}
NOTICE = "Benchmark wording, paraphrases, answers, entities and source clues are withheld. This record carries classification metadata and hashes only."
TOP = {"erratum_id","audit_id","domain","target_id","target_uri","locator","severity","category","action","summary","evidence","canary_policy","license","verified_date","metadata"}
META = {"row_index","stratum","answer_sha256","substantive_defect"}
EV = {"observed","expected_or_rule","source_sha256","verifier_cmd"}


def check(root=ROOT):
    rows=[json.loads(line) for line in (root/"errata_rows.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows)==57,"Expected the frozen57 classification records"
    assert len({r["target_id"] for r in rows})==57,"Duplicate item identifier"
    assert len({r["metadata"]["row_index"] for r in rows})==57,"Duplicate row index"
    expected_overlay=[]
    for r in rows:
        assert set(r)==TOP,"Unexpected row field"
        m,e=r["metadata"],r["evidence"]
        assert set(m)==META and set(e)==EV,"Unexpected nested field"
        assert re.fullmatch(r"BC-[0-9]{4}",r["target_id"]),"Invalid item identifier"
        assert r["erratum_id"]=="SSR-2026-"+r["target_id"]
        assert r["audit_id"]=="browsecomp-audit-2026" and r["domain"]=="ai_benchmark"
        assert r["target_uri"]=="https://github.com/openai/simple-evals"
        assert isinstance(m["row_index"],int) and not isinstance(m["row_index"],bool) and m["row_index"]>=0
        assert r["locator"]==f"row:{m['row_index']}"
        assert m["stratum"] in {"A_probability","B_targeted"}
        assert isinstance(m["substantive_defect"],bool)
        assert r["severity"]==("T1_CRITICAL" if m["substantive_defect"] else "T3_MINOR")
        assert r["category"] in SUMMARIES
        assert r["action"]==("patch_harness" if r["category"]=="brittle_exact_match_grader" else "exclude")
        assert r["summary"]==SUMMARIES[r["category"]],"Free-form summary refused"
        assert e["expected_or_rule"]==NOTICE,"Free-form rule/paraphrase refused"
        assert e["observed"]==f"Audit classification: {r['category'].upper()}; substantive_defect={str(m['substantive_defect']).lower()}."
        assert e["verifier_cmd"]=="ssr-verify check browsecomp-audit-2026-v1.0.1"
        assert r["canary_policy"]=="hash_keyed_no_verbatim" and r["license"]=="CC-BY-4.0"
        assert r["verified_date"]=="2026-12-10"
        for h in (e["source_sha256"],m["answer_sha256"]):
            assert re.fullmatch(r"[0-9a-f]{64}",h) and len(set(h))>1,"Invalid hash"
        expected_overlay.append({"item_id":str(m["row_index"]),"erratum_id":r["erratum_id"],"problem_sha256":e["source_sha256"],"answer_sha256":m["answer_sha256"],"action":r["action"],"category":r["category"],"severity":r["severity"]})
    overlay=[json.loads(line) for line in (root/"overlay_browsecomp.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert overlay==expected_overlay,"Overlay diverges from classification metadata"
    assert sum(r["metadata"]["substantive_defect"] for r in rows)==54
    summary=json.loads((root/"summary.json").read_text(encoding="utf-8"))
    assert summary["release_version"]=="1.0.1" and summary["defective_rows_exported"]==57
    assert summary["contains_prompt_paraphrases"] is False
    assert summary == {'audit_id': 'browsecomp-audit-2026', 'release_version': '1.0.1', 'verified_date': '2026-12-10', 'canary_compliant': True, 'contains_verbatim_prompts': False, 'contains_plaintext_answers': False, 'population_N': 1266, 'sample_N': 100, 'stratum_a_probability_n': 60, 'stratum_b_targeted_n': 40, 'defective_rows_exported': 57, 'pop_any_defect_pct': 51.9, 'pop_any_defect_ci95_pct': [39.1, 64.7], 'pop_substantive_defect_pct': 50.2, 'pop_substantive_defect_ci95_pct': [37.4, 62.9], 'contains_prompt_paraphrases': False}, "Aggregate metadata changed"
    for key,value in summary.items():
        if isinstance(value,str): assert key in {"audit_id","release_version","verified_date"},"Unexpected free-form summary field"
        else: assert isinstance(value,(int,float,bool,list)),"Unexpected summary object"
    print("PASS:57 metadata-only rows,54 substantive; overlay parity; fixed prose and strict field boundary")


if __name__=="__main__":
    check()
