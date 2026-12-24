import os
from typing import Literal
from datetime import date
from fastapi import HTTPException, FastAPI
from pydantic import BaseModel
import sqlite3

app = FastAPI()

def init_db():
    cur, con = get_connection()
    with open("schema.sql", encoding="utf-8") as f:
        schema = f.read()
    try:
        cur.executescript(schema)
        con.commit()
    finally:
        con.close()

def get_connection():
    con = sqlite3.connect(os.environ.get("TRACKER_DB_PATH", "tracker.db"))
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("PRAGMA foreign_keys = ON")
    return cur, con

class CompanyIn(BaseModel):
    name: str
    website: str | None = None

class ApplicationIn(BaseModel):
    company: int
    role: str
    sent_in: date
    link: str | None = None
    notes: str | None = None
    state: Literal['sent', 'under_review', 'interview', 'offer', 'rejected'] = "sent"

class ApplicationEdit(BaseModel):
    state: Literal['sent', 'under_review', 'interview', 'offer', 'rejected']

class InterviewIn(BaseModel):
    date: date
    type: Literal['HR', 'tech']
    notes: str | None = None

init_db()

@app.post("/companies", status_code=201)
def create_company(company: CompanyIn):
    cur, con = get_connection()
    try:
        cur.execute("INSERT INTO Company(name, website) VALUES (?, ?)", (company.name, company.website))
        con.commit()
        return {"id": cur.lastrowid, "name": company.name, "website": company.website}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="There's already a company with this name.")
    finally:
        con.close()

@app.get("/companies")
def get_companies():
    cur, con = get_connection()
    try:
        cur.execute("SELECT * FROM Company")
        companies = cur.fetchall()
        return {"companies": [dict(row) for row in companies]}
    finally:
        con.close()

@app.get("/companies/{id}")
def get_company(id: int):
    cur, con = get_connection()
    try:
        cur.execute("SELECT * FROM Company WHERE id = ?", (id,))
        company = cur.fetchone()
        if company is None:
            raise HTTPException(status_code=404, detail="There is no company with this id.")
        return dict(company)
    finally:
        con.close()

@app.post("/applications", status_code=201)
def create_application(application: ApplicationIn):
    cur, con = get_connection()
    try:
        # check if company exists
        cur.execute("SELECT id FROM Company WHERE id = ?", (application.company,))
        company = cur.fetchone()
        if company is None:
            raise HTTPException(status_code=404, detail="There is no company with this id.")

        cur.execute("INSERT INTO Application(company, role, sent_in, link, notes, state) VALUES (?, ?, ?, ?, ?, ?)",
                    (application.company, application.role, application.sent_in.isoformat(), application.link, application.notes, application.state))
        con.commit()
        return {"id": cur.lastrowid, "company": application.company, "role": application.role,
                "sent_in": application.sent_in, "link": application.link, "notes": application.notes, "state": application.state}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="There's already an application with equal company, role and sent_in values.")
    finally:
        con.close()

@app.get("/applications")
def get_applications():
    cur, con = get_connection()
    try:
        cur.execute("SELECT * FROM Application")
        applications = cur.fetchall()
        return {"applications": [dict(row) for row in applications]}
    finally:
        con.close()

@app.get("/applications/{id}")
def get_application(id: int):
    cur, con = get_connection()
    try:
        cur.execute("SELECT * FROM Application WHERE id = ?", (id,))
        application = cur.fetchone()
        if application is None:
            raise HTTPException(status_code=404, detail="There is no application with this id.")
        return dict(application)
    finally:
        con.close()

@app.patch("/applications/{id}", status_code=200)
def edit_application(id: int, new_application: ApplicationEdit):
    cur, con = get_connection()
    try:
        cur.execute("SELECT * FROM Application WHERE id = ?", (id,))
        application = cur.fetchone()
        if application is None:
            raise HTTPException(status_code=404, detail="There is no application with this id.")
        cur.execute("UPDATE Application SET state = ? WHERE id = ?", (new_application.state, id))
        # read and return it
        cur.execute("SELECT * FROM Application WHERE id = ?", (id,))
        application = cur.fetchone()
        con.commit()
        return dict(application)
    finally:
        con.close()

@app.delete("/applications/{id}", status_code=204)
def delete_application(id: int):
    cur, con = get_connection()
    try:
        cur.execute("DELETE FROM Application WHERE id = ?", (id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="There is no application with this id.")
        con.commit()
    finally:
        con.close()

@app.post("/applications/{id}/interviews", status_code=201)
def create_application_interview(id: int, interview: InterviewIn):
    cur, con = get_connection()
    try:
        cur.execute("SELECT id, state, sent_in FROM Application WHERE id = ?", (id,))
        application = cur.fetchone()
        if application is None:
            raise HTTPException(status_code=404, detail="There is no application with this id.")
        if application["state"] == "rejected":
            raise HTTPException(status_code=409, detail="Cannot create an interview for a rejected application.")
        if date.fromisoformat(application["sent_in"]) > interview.date:
            raise HTTPException(status_code=422, detail="Application sent date cannot be greater than the interview date.")
        cur.execute("INSERT INTO Interview(application, i_date, type, notes) VALUES (?, ?, ?, ?)",
                    (id, interview.date.isoformat(), interview.type, interview.notes))
        con.commit()
        return {"id": cur.lastrowid, "application": application["id"], "i_date": interview.date,
                "type": interview.type, "notes": interview.notes}
    finally:
        con.close()

@app.get("/applications/{id}/interviews")
def get_application_interviews(id: int):
    cur, con = get_connection()
    try:
        cur.execute("SELECT * FROM Application WHERE id = ?", (id,))
        applications = cur.fetchone()
        if applications is None:
            raise HTTPException(status_code=404, detail="There is no application with this id.")
        cur.execute("SELECT * FROM Interview WHERE application = ?", (id,))
        interviews = cur.fetchall()
        return {"interviews": [dict(row) for row in interviews]}
    finally:
        con.close()

@app.get("/applications/{application_id}/interviews/{interview_id}")
def get_application_interview(application_id: int, interview_id: int):
    cur, con = get_connection()
    try:
        cur.execute("SELECT * FROM Interview WHERE application = ? AND id = ?", (application_id, interview_id))
        interview = cur.fetchone()
        if interview is None:
            raise HTTPException(status_code=404, detail="There is no application or interview with this id.")
        return dict(interview)
    finally:
        con.close()

@app.get("/statistics")
def get_statistics():
    cur, con = get_connection()
    try:
        # amount of applications per state
        cur.execute("SELECT state, COUNT(*) AS n FROM Application GROUP BY state")
        stats = cur.fetchall()

        # total number of applications
        cur.execute("SELECT COUNT(*) AS total FROM Application")
        total_row = cur.fetchone()
        total = total_row["total"]

        # applications with at least 1 registered interview
        cur.execute("SELECT COUNT(DISTINCT application) AS with_interview FROM Interview")
        interview_row = cur.fetchone()
        total_with_interview = interview_row["with_interview"]

        if total != 0:
            perc = total_with_interview / total * 100
        else:
            perc = 0

        per_state = {}
        for row in stats:
            per_state[row["state"]] = row["n"]

        statistics = {
            "per_state": per_state,
            "interview_percentage": perc
        }

        return statistics
    finally:
        con.close()