"""Opt-in model proposals for trusted local specifications only."""
import json
import os
import httpx
from testforge.proposals import validate_proposal

def propose(oracle: dict, description: str, *, use_model=False, transport=None):
    # Never send oracle outputs or repository source to the provider.
    fallback=json.dumps({"inputs":list(dict.fromkeys(c["input"] for c in oracle["cases"]))[:32]})
    raw=fallback
    provider="deterministic"
    reason=None
    if use_model:
        key=os.environ.get("OPENAI_API_KEY")
        if not key:
            reason="missing_api_key"
        else:
            try:
                with httpx.Client(timeout=20,transport=transport,trust_env=False,follow_redirects=False) as client:
                    response=client.post("https://api.openai.com/v1/chat/completions",headers={"Authorization":"Bearer "+key},json={
                        "model":"gpt-4o-mini","messages":[{"role":"system","content":"Suggest up to 32 integer test inputs for a single integer function. Return JSON with only an inputs array. Do not supply expected outputs."},{"role":"user","content":description[:4000]}],
                        "response_format":{"type":"json_object"},"max_tokens":512})
                    response.raise_for_status()
                    raw=response.json()["choices"][0]["message"]["content"]
                    result=validate_proposal(raw,oracle)
                    return {**result,"provider":"openai","fallback_reason":None}
            except (httpx.HTTPError,ValueError,KeyError,IndexError,TypeError,AttributeError):
                reason="provider_or_validation_failure"
                raw=fallback
    return {**validate_proposal(raw,oracle),"provider":provider,"fallback_reason":reason}
