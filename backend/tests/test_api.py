import os
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app
from app.db.base import Base
from app.db.session import engine

client=TestClient(app)

def setup_module(): Base.metadata.drop_all(engine); Base.metadata.create_all(engine)

def test_create_upload_evaluate_recovery():
    description="We are hiring a Data Analyst to query SQL databases, clean data, create business dashboards, and present insights to stakeholders. Tableau and Excel are preferred."
    job=client.post('/api/jobs',json={'title':'Data Analyst','description_text':description}).json()
    resume=(Path(__file__).parents[2]/'sample-data/resumes/02_recovered_candidate.txt').read_bytes()
    uploaded=client.post(f"/api/jobs/{job['id']}/resumes",files=[('files',('ravi.txt',resume,'text/plain'))])
    assert uploaded.status_code == 201 and uploaded.json()[0]['status']=='parsed'
    result=client.post(f"/api/jobs/{job['id']}/evaluate")
    assert result.status_code == 200
    candidates=client.get(f"/api/jobs/{job['id']}/candidates").json()
    assert candidates[0]['recovery_status']=='recovered'
    assert all(e['validated'] for m in candidates[0]['matches'] for e in m['evidence_items'])

def test_requirement_update_rejects_non_100_weights():
    job=client.post('/api/jobs',json={'title':'Data Analyst','description_text':'Data Analyst role requiring SQL dashboards and data cleaning for stakeholders.'}).json()
    response=client.put(f"/api/jobs/{job['id']}/requirements",json=[{'requirement_text':'SQL','category':'skill','importance':'must_have','weight':99}])
    assert response.status_code == 422

def test_hallucinated_or_mismatched_evidence_cannot_score_or_display():
    description="Data Analyst role requiring SQL dashboards and data cleaning for stakeholders. Tableau and Excel are preferred."
    job=client.post('/api/jobs',json={'title':'Data Analyst','description_text':description}).json()
    resume=b"Name: Test\nExperience: Built Tableau dashboards."
    upload=client.post(f"/api/jobs/{job['id']}/resumes",files=[('files',('test.txt',resume,'text/plain'))]).json()[0]
    from app.schemas.domain import RequirementMatchInput, EvidenceInput
    def fabricated(requirement, text):
        return RequirementMatchInput(requirement_id='wrong-id', status='demonstrated', confidence=1, llm_interpretation='invented positive claim', evidence_items=[EvidenceInput(quote_text='Built Tableau dashboards.', source_section='experience', evidence_type='explicit')])
    with patch('app.services.evaluation.match_requirement', fabricated):
        assert client.post(f"/api/jobs/{job['id']}/evaluate").status_code == 200
    candidate=client.get(f"/api/jobs/{job['id']}/candidates").json()[0]
    assert candidate['final_score'] == 0
    assert all(match['status']=='unsupported_or_insufficient' for match in candidate['matches'])
    assert all(not match['evidence_items'] for match in candidate['matches'])
    assert all('invented positive claim' not in match['explanation'] for match in candidate['matches'])

def test_full_synthetic_demo_behaves_as_designed():
    job=client.post('/api/jobs',json={'title':'Data Analyst','description_text':(Path(__file__).parents[2]/'sample-data/jobs/data-analyst.txt').read_text()}).json()
    files=[('files',(path.name,path.read_bytes(),'text/plain')) for path in sorted((Path(__file__).parents[2]/'sample-data/resumes').glob('*.txt'))]
    assert all(item['status']=='parsed' for item in client.post(f"/api/jobs/{job['id']}/resumes",files=files).json())
    assert client.post(f"/api/jobs/{job['id']}/evaluate").status_code == 200
    records={record['candidate_name']: record for record in client.get(f"/api/jobs/{job['id']}/candidates").json()}
    assert records['Aisha Patel']['recovery_status'] == 'not_recovered'
    assert records['Jordan Lee']['stuffing_risk_level'] == 'high'
    ravi=records['Ravi Mehta']
    assert ravi['recovery_status'] == 'recovered'
    assert sum(len(match['evidence_items']) for match in ravi['matches']) >= 2

def test_bad_upload_is_reported():
    job=client.post('/api/jobs',json={'title':'Data Analyst','description_text':'Data Analyst role requiring SQL dashboards and data cleaning for stakeholders.'}).json()
    response=client.post(f"/api/jobs/{job['id']}/resumes",files=[('files',('broken.pdf',b'bad pdf','application/pdf'))])
    assert response.status_code == 201
    assert response.json()[0]['status']=='failed'
