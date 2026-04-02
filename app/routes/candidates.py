from fastapi import APIRouter, HTTPException, Request
from typing import Optional
import uuid

from app.models import Candidate, CandidateCreate, StatusUpdate, Status, doc_to_candidate
from app.db.store import get_inmemory_db

router = APIRouter(prefix="/candidates", tags=["candidates"])


@router.post("", response_model=Candidate, status_code=201)
async def create_candidate(request: Request, candidate: CandidateCreate):
    candidate_id = str(uuid.uuid4())

    if request.app.use_mongo:
        doc = {"_id": candidate_id, **candidate.model_dump()}
        try:
            await request.app.candidates.insert_one(doc)
        except Exception as e:
            if "duplicate key" in str(e).lower() or "E11000" in str(e):
                raise HTTPException(status_code=409, detail="A candidate with this email already exists")
            raise
        return doc_to_candidate(doc)
    else:
        db = get_inmemory_db()
        for existing in db.values():
            if existing["email"] == candidate.email:
                raise HTTPException(status_code=409, detail="A candidate with this email already exists")
        doc = {"_id": candidate_id, **candidate.model_dump()}
        db[candidate_id] = doc
        return doc_to_candidate(doc)


@router.get("", response_model=list[Candidate])
async def get_candidates(request: Request, status: Optional[Status] = None):
    if request.app.use_mongo:
        query = {"status": status.value} if status else {}
        cursor = request.app.candidates.find(query)
        return [doc_to_candidate(doc) async for doc in cursor]
    else:
        db = get_inmemory_db()
        results = list(db.values())
        if status:
            results = [r for r in results if r["status"] == status.value]
        return [doc_to_candidate(r) for r in results]


@router.put("/{id}/status", response_model=Candidate)
async def update_status(id: str, body: StatusUpdate, request: Request):
    if request.app.use_mongo:
        result = await request.app.candidates.find_one_and_update(
            {"_id": id},
            {"$set": {"status": body.status.value}},
            return_document=True,
        )
        if result is None:
            raise HTTPException(status_code=404, detail=f"Candidate with id '{id}' not found")
        return doc_to_candidate(result)
    else:
        db = get_inmemory_db()
        if id not in db:
            raise HTTPException(status_code=404, detail=f"Candidate with id '{id}' not found")
        db[id]["status"] = body.status.value
        return doc_to_candidate(db[id])
