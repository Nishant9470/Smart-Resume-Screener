"""initial schema

Revision ID: 0001_initial
Revises:
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def _uuid(): return postgresql.UUID(as_uuid=True).with_variant(sa.String(36), 'sqlite')
def _json(): return postgresql.JSONB().with_variant(sa.JSON(), 'sqlite')
def upgrade():
    op.create_table('jobs', sa.Column('id', _uuid(), primary_key=True), sa.Column('title', sa.String(200), nullable=False), sa.Column('description_text', sa.Text(), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=False), sa.Column('updated_at', sa.DateTime(), nullable=False))
    op.create_table('candidates', sa.Column('id', _uuid(), primary_key=True), sa.Column('display_name', sa.String(200), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=False))
    op.create_table('job_requirements', sa.Column('id', _uuid(), primary_key=True), sa.Column('job_id', _uuid(), sa.ForeignKey('jobs.id'), nullable=False), sa.Column('category', sa.String(40), nullable=False), sa.Column('requirement_text', sa.Text(), nullable=False), sa.Column('canonical_skill', sa.String(120)), sa.Column('importance', sa.String(30), nullable=False), sa.Column('weight', sa.Integer(), nullable=False), sa.Column('is_hard_requirement', sa.Boolean(), nullable=False), sa.Column('acceptable_equivalents', _json(), nullable=False), sa.Column('transferable_signals', _json(), nullable=False))
    op.create_table('resumes', sa.Column('id', _uuid(), primary_key=True), sa.Column('candidate_id', _uuid(), sa.ForeignKey('candidates.id'), nullable=False), sa.Column('job_id', _uuid(), sa.ForeignKey('jobs.id'), nullable=False), sa.Column('filename', sa.String(255), nullable=False), sa.Column('source_type', sa.String(10), nullable=False), sa.Column('extracted_text', sa.Text(), nullable=False), sa.Column('parse_status', sa.String(30), nullable=False), sa.Column('parse_error', sa.Text()), sa.Column('created_at', sa.DateTime(), nullable=False))
    op.create_table('candidate_profiles', sa.Column('id', _uuid(), primary_key=True), sa.Column('candidate_id', _uuid(), sa.ForeignKey('candidates.id'), nullable=False), sa.Column('resume_id', _uuid(), sa.ForeignKey('resumes.id'), nullable=False), sa.Column('profile_json', _json(), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=False))
    op.create_table('evaluations', sa.Column('id', _uuid(), primary_key=True), sa.Column('candidate_id', _uuid(), sa.ForeignKey('candidates.id'), nullable=False), sa.Column('job_id', _uuid(), sa.ForeignKey('jobs.id'), nullable=False), sa.Column('keyword_baseline_score', sa.Numeric(5,2), nullable=False), sa.Column('final_score', sa.Numeric(5,2), nullable=False), sa.Column('recovery_status', sa.String(30), nullable=False), sa.Column('stuffing_risk_level', sa.String(20), nullable=False), sa.Column('evaluation_status', sa.String(30), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=False))
    op.create_table('requirement_matches', sa.Column('id', _uuid(), primary_key=True), sa.Column('evaluation_id', _uuid(), sa.ForeignKey('evaluations.id'), nullable=False), sa.Column('requirement_id', _uuid(), sa.ForeignKey('job_requirements.id'), nullable=False), sa.Column('status', sa.String(40), nullable=False), sa.Column('confidence', sa.Numeric(3,2), nullable=False), sa.Column('points_awarded', sa.Numeric(5,2), nullable=False), sa.Column('explanation', sa.Text(), nullable=False))
    op.create_table('evidence_items', sa.Column('id', _uuid(), primary_key=True), sa.Column('requirement_match_id', _uuid(), sa.ForeignKey('requirement_matches.id'), nullable=False), sa.Column('source_section', sa.String(40), nullable=False), sa.Column('quote_text', sa.Text(), nullable=False), sa.Column('start_offset', sa.Integer()), sa.Column('end_offset', sa.Integer()), sa.Column('evidence_type', sa.String(30), nullable=False), sa.Column('validated', sa.Boolean(), nullable=False))
    op.create_table('reviews', sa.Column('id', _uuid(), primary_key=True), sa.Column('evaluation_id', _uuid(), sa.ForeignKey('evaluations.id'), nullable=False), sa.Column('decision', sa.String(30), nullable=False), sa.Column('note', sa.Text()), sa.Column('created_at', sa.DateTime(), nullable=False))
def downgrade():
    for table in ['reviews','evidence_items','requirement_matches','evaluations','candidate_profiles','resumes','job_requirements','candidates','jobs']: op.drop_table(table)
