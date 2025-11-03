# models.py
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.ext.declarative import declarative_base
import uuid
from datetime import datetime

Base = declarative_base()

def gen_uuid():
    return str(uuid.uuid4())

class Evaluation(Base):
    __tablename__ = "evaluations"
    id = sa.Column(UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()"))
    suite_id = sa.Column(UUID(as_uuid=True), nullable=False, index=True)
    test_case_id = sa.Column(UUID(as_uuid=True), nullable=True, index=True)
    run_id = sa.Column(UUID(as_uuid=True), nullable=False, index=True)
    status = sa.Column(sa.Text, nullable=False)
    start_ts = sa.Column(sa.TIMESTAMP(timezone=True))
    end_ts = sa.Column(sa.TIMESTAMP(timezone=True))
    duration_ms = sa.Column(sa.BigInteger)
    model = sa.Column(sa.Text, nullable=False, index=True)
    model_params = sa.Column(JSONB)
    cost_usd = sa.Column(sa.Numeric(12,6), default=0)
    tokens_prompt = sa.Column(sa.Integer, default=0)
    tokens_completion = sa.Column(sa.Integer, default=0)
    error = sa.Column(sa.Text)
    created_at = sa.Column(sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now())

class Trace(Base):
    __tablename__ = "traces"
    id = sa.Column(UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()"))
    evaluation_id = sa.Column(UUID(as_uuid=True), sa.ForeignKey("evaluations.id", ondelete="CASCADE"), nullable=False, index=True)
    span_id = sa.Column(sa.Text, nullable=False, index=True)
    parent_span_id = sa.Column(sa.Text)
    name = sa.Column(sa.Text, nullable=False)
    kind = sa.Column(sa.Text)
    start_ts = sa.Column(sa.TIMESTAMP(timezone=True), nullable=False)
    end_ts = sa.Column(sa.TIMESTAMP(timezone=True))
    duration_ms = sa.Column(sa.BigInteger)
    tokens_used = sa.Column(sa.Integer, default=0)
    tool_called = sa.Column(sa.Text)
    step_output = sa.Column(JSONB)
    status = sa.Column(sa.Text)
    created_at = sa.Column(sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now())

class Benchmark(Base):
    __tablename__ = "benchmarks"
    id = sa.Column(UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()"))
    suite_id = sa.Column(UUID(as_uuid=True), nullable=False, index=True)
    metrics = sa.Column(JSONB, nullable=False)
    created_by = sa.Column(UUID(as_uuid=True))
    created_at = sa.Column(sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now())
    run_version = sa.Column(sa.Text)

class Artifact(Base):
    __tablename__ = "artifacts"
    id = sa.Column(UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()"))
    evaluation_id = sa.Column(UUID(as_uuid=True), sa.ForeignKey("evaluations.id", ondelete="CASCADE"), index=True)
    artifact_type = sa.Column(sa.Text, nullable=False)
    storage_url = sa.Column(sa.Text, nullable=False)
    created_at = sa.Column(sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now())
