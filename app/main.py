# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.models import Evaluation
from app.services.llm_client import call_chat_completion
from datetime import datetime
from sqlalchemy import insert, update
from opentelemetry import trace
from opentelemetry.trace import SpanKind

app = FastAPI()
tracer = trace.get_tracer(__name__)

class EvalRequest(BaseModel):
    prompt: str
    suite_id: str | None = None
    test_case_id: str | None = None
    model: str = "gpt-4o-mini"

@app.post("/v1/eval", status_code=201)
async def run_eval(req: EvalRequest, db: AsyncSession = Depends(get_db)):
    eval_row = Evaluation(
        suite_id=req.suite_id,
        test_case_id=req.test_case_id,
        model=req.model,
        status="running",
        start_ts=datetime.utcnow()
    )
    db.add(eval_row)
    await db.commit()
    await db.refresh(eval_row)

    # Telemetry: create top-level span
    with tracer.start_as_current_span("evaluation.run", kind=SpanKind.SERVER) as span:
        span.set_attribute("evaluation.id", str(eval_row.id))
        span.set_attribute("model", req.model)
        try:
            resp = await call_chat_completion(req.prompt, model=req.model)
            eval_row.result = {"text": resp["raw"]["choices"][0]["message"]["content"]}
            eval_row.duration_ms = resp["duration_ms"]
            eval_row.tokens_prompt = resp["tokens_prompt"]
            eval_row.tokens_completion = resp["tokens_completion"]
            eval_row.status = "success"
        except Exception as e:
            eval_row.status = "failed"
            eval_row.error = str(e)
        finally:
            eval_row.end_ts = datetime.utcnow()
            await db.commit()
            await db.refresh(eval_row)

    return {"evaluation_id": eval_row.id, "status": eval_row.status}
