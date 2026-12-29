"""Offline, fail-closed example: review saved ABDH run output before a separate release check.

This does NOT authenticate a run, contact Apify, start an Actor, publish a feed,
or authorize release. All inputs must come from the same independently verified run.
"""
import json
from pathlib import Path
import sys

MAX_BYTES=2_000_000
PRODUCT="ABDH Catalog Release Check"
VERSION="1.0.0"
RULESET="openai-discovery-us-2026-12-27-core"
SOURCE="https://developers.openai.com/commerce/specs/file-upload/products?fields=required&version=currently-stable&view=table"

class Invalid(ValueError):
    pass

def pairs(items):
    obj={}
    for key,value in items:
        if key in obj:
            raise Invalid("DUPLICATE_JSON_KEY")
        obj[key]=value
    return obj

def reject_constant(_):
    raise Invalid("NONFINITE_JSON")

def load(path):
    with Path(path).open("rb") as f:
        data=f.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES:
        raise Invalid("FILE_TOO_LARGE")
    return json.loads(data.decode("utf-8"),object_pairs_hook=pairs,parse_constant=reject_constant)

def hold(reason):
    return {"route":"HOLD","reason":reason,"releaseAuthorized":False}

def natural(value):
    return type(value) is int and value>=0

def evaluate(run_status,status,dataset):
    if run_status!="SUCCEEDED":
        return hold("RUN_NOT_SUCCEEDED")
    if not isinstance(status,dict) or status.get("status")!="COMPLETED":
        return hold("STATUS_NOT_COMPLETED")
    if not isinstance(dataset,list) or len(dataset)!=1 or not isinstance(dataset[0],dict):
        return hold("EXPECTED_ONE_REPORT")
    report=dataset[0]
    if (report.get("product"),report.get("version"),report.get("ruleset"),report.get("source"))!=(PRODUCT,VERSION,RULESET,SOURCE):
        return hold("UNRECOGNIZED_REPORT_CONTRACT")
    decision=report.get("status")
    if decision not in ("PASS","REVIEW","BLOCK") or decision!=status.get("releaseDecision"):
        return hold("DECISION_MISMATCH")
    summary=report.get("summary")
    if not isinstance(summary,dict):
        return hold("INVALID_SUMMARY")
    counts=[summary.get(k) for k in ("errors","warnings","omittedFindings")]
    if not all(natural(n) for n in counts):
        return hold("INVALID_COUNTS")
    errors,warnings,omitted=counts
    findings=report.get("findings")
    if not isinstance(findings,list) or not all(isinstance(x,dict) and x.get("severity") in ("error","warning") and isinstance(x.get("code"),str) and x["code"] for x in findings):
        return hold("INVALID_FINDINGS")
    by_code=summary.get("byCode")
    if not isinstance(by_code,dict) or not all(isinstance(k,str) and k and natural(v) for k,v in by_code.items()) or sum(by_code.values())!=errors+warnings:
        return hold("INVALID_CODE_COUNTS")
    if len(findings)+omitted!=errors+warnings or sum(x["severity"]=="error" for x in findings)>errors or sum(x["severity"]=="warning" for x in findings)>warnings:
        return hold("INCONSISTENT_FINDINGS")
    if decision!="PASS":
        return hold("AUDIT_"+decision)
    data=report.get("input")
    if not isinstance(data,dict) or not natural(data.get("rows")) or data["rows"]<1:
        return hold("NO_VALIDATED_ROWS")
    if errors or warnings or omitted or findings or by_code:
        return hold("PASS_WITH_FINDINGS")
    return {"route":"PASS_TO_NEXT_LOCAL_CHECK","reason":"BOUNDED_AUDIT_PASS_NOT_RELEASE_APPROVAL","releaseAuthorized":False}

def main(argv=None):
    args=sys.argv[1:] if argv is None else argv
    if len(args)!=3:
        print(json.dumps(hold("USAGE: check_report.py SUCCEEDED STATUS.json dataset.json")))
        return 2
    try:
        result=evaluate(args[0],load(args[1]),load(args[2]))
    except (OSError,ValueError,TypeError,RecursionError):
        result=hold("UNREADABLE_OR_INVALID_JSON")
    print(json.dumps(result))
    return 0 if result["route"]=="PASS_TO_NEXT_LOCAL_CHECK" else 2

if __name__=="__main__":
    raise SystemExit(main())
