# background_tasks.py
# created by Ilayda Zehra Yilmaz

from time import sleep
from sqlalchemy.orm import Session
from backend.app.db import SessionMaker
from backend.app.models import Note, NoteStatus


MAX_SIMPLE_SUM_LEN = 30
ASYNCH_DELAY_SEC = 15  # delay to simulate real asynch

#gives the first 30 words of the note
def simple_summarize(note_text: str):
     #gets words without white space
    sum_words = note_text.split()

    if len(sum_words) <= MAX_SIMPLE_SUM_LEN:
        return " ".join(sum_words)

    summary = " ".join(sum_words[:MAX_SIMPLE_SUM_LEN]) + " …"

    return summary

#asynch task func for note summaries
def async_summarizer(note_id: int):

    db: Session = SessionMaker()

    #gets the note, updates its status to processing, simulates delay, makes a summary, updates its status to done
    try:
        note = db.get(Note, note_id)
        
        #no note, return empty
        if not note: 
            return

        note.status = NoteStatus.PROCESSING

        db.commit()

        if ASYNCH_DELAY_SEC > 0:
            sleep(ASYNCH_DELAY_SEC) 

        note.summary = simple_summarize(note.raw_text)
        note.status = NoteStatus.DONE 

        db.commit()

    #in failure,  updates the status to failed
    except Exception:
        try:

            again = db.get(Note, note_id)

            if again:
                again.status = NoteStatus.FAILED

                db.commit()

        except Exception:
            pass

    finally:
        db.close()
