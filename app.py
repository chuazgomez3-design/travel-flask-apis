from __future__ import annotations

import os
from contextlib import contextmanager
from datetime import date

import psycopg2
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, url_for
from flask_cors import CORS
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationError

load_dotenv()

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/static",
)
CORS(app)

BOOK_TABLE = os.environ.get("BOOK_TABLE", "book_form")
BOOK_COLUMNS = (
    "name",
    "email",
    "phone",
    "address",
    "location",
    "guests",
    "arrivals",
    "leaving",
)


@app.context_processor
def inject_static_root():
    """Base URL para enlaces relativos css/, js/, images/ en plantillas."""
    root = url_for("static", filename="css/style.css").rsplit("/", 2)[0] + "/"
    return {"STATIC_ROOT": root}


def get_conn():
    return psycopg2.connect(
        host=os.environ.get("PGHOST", "localhost"),
        database=os.environ.get("PGDATABASE", "sistema_api"),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ.get("PGPASSWORD", ""),
        port=os.environ.get("PGPORT", "5432"),
    )


@contextmanager
def db_cursor(commit: bool = False):
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class BookingBase(BaseModel):
    name: str = Field(..., max_length=255)
    email: EmailStr
    phone: str = Field(..., max_length=20)
    address: str = Field(..., max_length=255)
    location: str = Field(..., max_length=255)
    guests: int = Field(..., ge=1)
    arrivals: date
    leaving: date


class BookingCreate(BookingBase):
    pass


class BookingRead(BookingBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class BookingUpdate(BaseModel):
    name: str | None = Field(None, max_length=255)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=20)
    address: str | None = Field(None, max_length=255)
    location: str | None = Field(None, max_length=255)
    guests: int | None = Field(None, ge=1)
    arrivals: date | None = None
    leaving: date | None = None


def _row_to_json(row: dict) -> dict:
    return BookingRead.model_validate(dict(row)).model_dump(mode="json")


@app.route("/")
def page_home():
    return render_template("home.html")


@app.route("/about")
def page_about():
    return render_template("about.html")


@app.route("/package")
def page_package():
    return render_template("package.html")


@app.route("/book")
def page_book():
    return render_template("book.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/v1/bookings")
def list_bookings():
    skip = request.args.get("skip", 0, type=int)
    limit = request.args.get("limit", 100, type=int)
    skip = max(skip, 0)
    limit = min(max(limit, 1), 500)
    sql = (
        f"SELECT id, name, email, phone, address, location, guests, arrivals, leaving "
        f'FROM "{BOOK_TABLE}" ORDER BY id DESC OFFSET %s LIMIT %s'
    )
    with db_cursor() as cur:
        cur.execute(sql, (skip, limit))
        rows = cur.fetchall()
    return jsonify([_row_to_json(dict(r)) for r in rows])


@app.post("/api/v1/bookings")
def create_booking():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(detail="Se esperaba un objeto JSON"), 400
    try:
        b = BookingCreate.model_validate(data)
    except ValidationError as e:
        return jsonify(detail=e.errors()), 422
    if b.leaving < b.arrivals:
        return jsonify(detail="La fecha de salida no puede ser anterior a la de llegada."), 422
    sql = (
        f'INSERT INTO "{BOOK_TABLE}" '
        f"(name, email, phone, address, location, guests, arrivals, leaving) "
        f"VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
        f"RETURNING id, name, email, phone, address, location, guests, arrivals, leaving"
    )
    params = (
        b.name,
        str(b.email),
        b.phone,
        b.address,
        b.location,
        b.guests,
        b.arrivals,
        b.leaving,
    )
    with db_cursor(commit=True) as cur:
        cur.execute(sql, params)
        row = cur.fetchone()
    return jsonify(_row_to_json(dict(row))), 201


@app.get("/api/v1/bookings/<int:booking_id>")
def get_booking(booking_id: int):
    sql = (
        f"SELECT id, name, email, phone, address, location, guests, arrivals, leaving "
        f'FROM "{BOOK_TABLE}" WHERE id = %s'
    )
    with db_cursor() as cur:
        cur.execute(sql, (booking_id,))
        row = cur.fetchone()
    if not row:
        return jsonify(detail="Reserva no encontrada"), 404
    return jsonify(_row_to_json(dict(row)))


@app.patch("/api/v1/bookings/<int:booking_id>")
def patch_booking(booking_id: int):
    sql_sel = (
        f"SELECT id, name, email, phone, address, location, guests, arrivals, leaving "
        f'FROM "{BOOK_TABLE}" WHERE id = %s'
    )
    with db_cursor() as cur:
        cur.execute(sql_sel, (booking_id,))
        row = cur.fetchone()
    if not row:
        return jsonify(detail="Reserva no encontrada"), 404
    current = dict(row)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(detail="Se esperaba un objeto JSON"), 400
    try:
        partial = BookingUpdate.model_validate(data)
    except ValidationError as e:
        return jsonify(detail=e.errors()), 422
    payload = {k: v for k, v in partial.model_dump(exclude_unset=True).items() if v is not None}
    if "email" in payload:
        payload["email"] = str(payload["email"])
    payload = {k: v for k, v in payload.items() if k in BOOK_COLUMNS}
    if not payload:
        return jsonify(_row_to_json(current))
    arr = payload.get("arrivals", current["arrivals"])
    lev = payload.get("leaving", current["leaving"])
    if lev < arr:
        return jsonify(detail="La fecha de salida no puede ser anterior a la de llegada."), 422
    keys = list(payload.keys())
    set_clause = ", ".join(f'"{k}" = %s' for k in keys)
    values = [payload[k] for k in keys]
    sql_up = (
        f'UPDATE "{BOOK_TABLE}" SET {set_clause} '
        f"WHERE id = %s "
        f"RETURNING id, name, email, phone, address, location, guests, arrivals, leaving"
    )
    with db_cursor(commit=True) as cur:
        cur.execute(sql_up, (*values, booking_id))
        updated = cur.fetchone()
    return jsonify(_row_to_json(dict(updated)))


@app.delete("/api/v1/bookings/<int:booking_id>")
def delete_booking(booking_id: int):
    sql = f'DELETE FROM "{BOOK_TABLE}" WHERE id = %s'
    with db_cursor(commit=True) as cur:
        cur.execute(sql, (booking_id,))
        if cur.rowcount == 0:
            return jsonify(detail="Reserva no encontrada"), 404
    return "", 204


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "1") not in ("0", "false", "False")
    app.run(debug=debug, host=host, port=port)
