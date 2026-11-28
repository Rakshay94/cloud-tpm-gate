from __future__ import annotations

import os
import sqlite3
import time
from datetime import UTC, datetime
from typing import Literal

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Cloud TPM Gate — AI & Cloud Release Readiness", version="0.1.0")


class GateReq(BaseModel):
    program_id: str = Field(..., min_length=1, max_length=64)
    open_p0_bugs: int = Field(..., ge=0)
    eval_pass_pct: float = Field(..., ge=0.0, le=100.0)
    security_signed_off: bool = True
    repo: str | None = None


class GateResp(BaseModel):
    program_id: str
    github_status: str
    decision: Literal["GO_LAUNCH", "HOLD_P0_BLOCKER", "HOLD_EVAL_OR_SEC"]
    latency_ms: float


def check_gh(repo: str | None) -> str:
    if not repo or "/" not in repo:
        return "local_check"
    try:
        with httpx.Client(timeout=1.5) as c:
            r = c.get(f"https://api.github.com/repos/{repo}")
            r.raise_for_status()
            return f"github_ok:{repo}"
    except Exception:
        return "circuit_breaker_fallback"


def eval_gate(req: GateReq) -> GateResp:
    t0 = time.perf_counter()
    gh = check_gh(req.repo)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE rel (pid TEXT, p0 INTEGER, ev REAL)")
    conn.execute("INSERT INTO rel VALUES (?, ?, ?)", (req.program_id, req.open_p0_bugs, req.eval_pass_pct))
    conn.close()
    if req.open_p0_bugs > 0:
        dec: Literal["GO_LAUNCH", "HOLD_P0_BLOCKER", "HOLD_EVAL_OR_SEC"] = "HOLD_P0_BLOCKER"
    elif req.eval_pass_pct < 95.0 or not req.security_signed_off:
        dec = "HOLD_EVAL_OR_SEC"
    else:
        dec = "GO_LAUNCH"
    return GateResp(program_id=req.program_id, github_status=gh, decision=dec, latency_ms=round((time.perf_counter() - t0) * 1000.0, 2))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": os.getenv("SERVICE_NAME", "cloud-tpm-gate"), "ts": datetime.now(UTC).isoformat()}


@app.post("/readiness", response_model=GateResp)
def readiness(req: GateReq, x_role: str = Header(default="tpm_lead")) -> GateResp:
    if x_role not in {"tpm_lead", "release_mgr", "admin"}:
        raise HTTPException(status_code=403, detail="Insufficient RBAC scope.")
    return eval_gate(req)


@app.get("/sample")
def sample() -> GateResp:
    return eval_gate(GateReq(program_id="VERTEX-ROLLOUT", open_p0_bugs=0, eval_pass_pct=98.5, security_signed_off=True))
