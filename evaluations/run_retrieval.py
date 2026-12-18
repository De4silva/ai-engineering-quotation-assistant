import json
from pathlib import Path
from app.knowledge import GeminiEmbedder, KnowledgeStore, EMBEDDING_MODEL
from app.database import PostgresRepository
from app.catalog import load_demo_catalog
embedder = GeminiEmbedder()
store = KnowledgeStore(PostgresRepository.from_environment())
services = {s.code:s for s in load_demo_catalog().services}
rows = []
for case in json.loads(Path('evaluations/knowledge-cases.json').read_text()):
    scopes = [services[code].scope_key for code in case['service_codes']]
    hits = store.search(embedder.embed(case['question'],query=True),scopes)
    ids = [h['document_id'] for h in hits]
    row = {'id':case['id'],'answerable':case['answerable'],'expected_document':case['expected_document'],'retrieved':[{'document_id':h['document_id'],'version':h['version'],'section':h['section'],'chunk_id':h['chunk_id'],'similarity':h['similarity']} for h in hits], 'expected_document_in_top5':case['expected_document'] in ids if case['answerable'] else None}
    rows.append(row)
    print(case['id'],ids,flush=True)
positives = [r for r in rows if r['answerable']]
summary = {'embedding_model':EMBEDDING_MODEL,'cases':len(rows),'answerable_cases':len(positives),'expected_document_recalled':sum(r['expected_document_in_top5'] for r in positives),'recall_at_5':sum(r['expected_document_in_top5'] for r in positives)/len(positives),'unanswerable_cases_with_context':sum(bool(r['retrieved']) for r in rows if not r['answerable']),'answer_generation_evaluated':False,'min_similarity':0.55,'limit':5}
Path('evaluations/retrieval-results.json').write_text(json.dumps({'summary':summary,'cases':rows},indent=2))
print(json.dumps(summary),flush=True)
