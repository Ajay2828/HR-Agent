import os
from flask import Flask, request, jsonify, abort
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from db import init_db, SessionLocal
from models import Candidate, Job, CandidateMatch, VerificationJob, Base
from utils import extract_text_from_pdf
from ollama_client import call_ollama_text
from prompts import get_resume_prompt, get_match_prompt
from worker import enqueue, start_worker
import json

load_dotenv()

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'tmp')

# Create folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# app.config['UPLOAD_FOLDER'] = '/tmp'
app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024  # 25MB

# initialize DB (create tables)
init_db()

# start background worker (runs in same process as Flask)
start_worker()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

@app.route('/upload_resume', methods=['POST'])
def upload_resume():
    if 'file' not in request.files:
        abort(400, 'file required')
    f = request.files['file']
    filename = secure_filename(f.filename)
    tmp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    f.save(tmp_path)

    text = extract_text_from_pdf(tmp_path)

    # parse resume via Ollama
    prompt = get_resume_prompt(text)

    parsed_text = call_ollama_text(prompt)
    try:
        parsed_json = json.loads(parsed_text)
    except Exception:
        parsed_json = {'error': 'LLM returned non-json', 'raw': parsed_text}

    # store in DB
    db = SessionLocal()
    cand = Candidate(name=parsed_json.get('name'), email=parsed_json.get('email'),
                     phone=parsed_json.get('phone'), resume_text=text, parsed=parsed_json)
    db.add(cand)
    db.commit()
    db.refresh(cand)

    # enqueue verification task
    enqueue({'type':'verify', 'candidate': parsed_json, 'candidate_db_id': cand.id})

    return jsonify({'candidate_id': cand.id, 'parsed': parsed_json})

@app.route('/upload_job', methods=['POST'])
def upload_job():
    if 'file' not in request.files:
        abort(400, 'file required')
    title = request.form.get('title', '')
    f = request.files['file']
    filename = secure_filename(f.filename)
    tmp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    f.save(tmp_path)

    text = extract_text_from_pdf(tmp_path)

    db = SessionLocal()
    job = Job(title=title, description=text)
    db.add(job)
    db.commit()
    db.refresh(job)
    return jsonify({'job_id': job.id})

@app.route('/match/<int:candidate_id>/<int:job_id>', methods=['POST'])
def match_candidate(candidate_id, job_id):
    db = SessionLocal()
    cand = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    job = db.query(Job).filter(Job.id == job_id).first()
    if not cand or not job:
        abort(404, 'candidate or job not found')

    parsed = cand.parsed
    jd = job.description

    prompt = get_match_prompt(json.dumps(parsed), jd)
    out = call_ollama_text(prompt)
    try:
        out_json = json.loads(out)
    except Exception:
        out_json = {'error': 'LLM non-json', 'raw': out}

    cm = CandidateMatch(candidate_id=candidate_id, job_id=job_id, score=out_json.get('score', 0), details=out_json)
    db.add(cm)
    db.commit()

    return jsonify(out_json)

if __name__ == '__main__':
    app.run(host=os.getenv('SERVER_HOST','0.0.0.0'), port=int(os.getenv('SERVER_PORT', 8000)))
