# notes.py
# created by Ilayda Zehra Yilmaz

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from backend.app.db import SessionMaker
from backend.app.models import Note, NoteStatus, User, UserRole

from backend.app.schemas import CreateNote, NoteResponse
from backend.app.auth import get_current_user, get_db
from backend.app.background_tasks import async_summarizer

router = APIRouter(prefix="/notes", tags=["notes"])

#create note: POST /notes
@router.post("/", response_model = NoteResponse, status_code=201)
def create_note( note_body: CreateNote, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    #we don't accept empty raw_text in this app
    if not note_body.raw_text.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Note's raw_text cannot be empty")

    #flag it as queued while adding to db
    note = Note(user_id=current_user.id, raw_text=note_body.raw_text, status=NoteStatus.QUEUED)

    db.add(note)
    db.commit()
    db.refresh(note)

    background_tasks.add_task(async_summarizer, note.id) #adding note summary to the background tasks

    return note

#get note by id: GET /notes/{note_id}
@router.get("/{note_id}", response_model = NoteResponse)
def get_note( note_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    note = db.query(Note).get(note_id)

    #not found
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")

    #only user that created it or the admin can access the note
    if note.user_id != current_user.id and current_user.user_role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access not allowed")

    return note
