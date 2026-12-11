from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

from flask import Flask, jsonify, request, send_from_directory

from .db import Database, database_url
from .fees import calculate_fee

MIN_AMOUNT, MAX_AMOUNT = Decimal("10"), Decimal("1000")
STATUSES = ("PENDING", "PAID", "FAILED", "CANCELLED")


def _money(v):
    return float(Decimal(str(v)).quantize(Decimal("0.01")))


def _transfer(row):
    created = row["created_at"]
    if isinstance(created, datetime):
        created = created.isoformat()
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": _money(row["amount"]),
        "fee": _money(row["fee"]),
        "total": _money(row["total"]),
        "status": row["status"],
        "createdAt": created,
    }


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def create_app(db_url=None):
    app = Flask(__name__, static_folder="static", static_url_path="/static")
    db = Database(db_url or database_url())

    def error(message, code):
        return jsonify({"error": message}), code

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/health")
    def health():
        try:
            db.run("SELECT 1")
        except Exception:
            return jsonify({"status": "error", "detail": "database unreachable"}), 503
        return jsonify({"status": "ok"})

    @app.post("/transfers")
    def create_transfer():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return error("Request body must be a JSON object", 400)
        missing = [k for k in ("customerId", "recipientId", "amount") if k not in body]
        if missing:
            return error("Missing field(s): " + ", ".join(missing), 400)
        cid, rid, raw = body["customerId"], body["recipientId"], body["amount"]
        if not _is_int(cid) or not _is_int(rid):
            return error("customerId and recipientId must be integers", 400)
        if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
            return error("amount must be a number", 400)
        try:
            amount = Decimal(str(raw)).quantize(Decimal("0.01"))
            if Decimal(str(raw)) != amount or not amount.is_finite():
                raise InvalidOperation
        except InvalidOperation:
            return error("amount must be a number with at most 2 decimal places", 400)
        if not (MIN_AMOUNT <= amount <= MAX_AMOUNT):
            return error("amount must be between 10 and 1000", 400)

        if not db.run("SELECT id FROM customers WHERE id = ?", (cid,), "one"):
            return error(f"Customer {cid} does not exist", 400)
        if not db.run("SELECT id FROM recipients WHERE id = ? AND customer_id = ?",
                      (rid, cid), "one"):
            return error(f"Recipient {rid} does not belong to customer {cid}", 400)

        fee = calculate_fee(amount)
        row = db.run(
            "INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, 'PENDING', ?) RETURNING *",
            (cid, rid, str(amount), str(fee), str(amount + fee),
             datetime.now(timezone.utc).isoformat() if db.is_sqlite else datetime.now(timezone.utc)),
            "one",
        )
        return jsonify(_transfer(row)), 201

    @app.get("/transfers/<int:tid>")
    def get_transfer(tid):
        row = db.run("SELECT * FROM transfers WHERE id = ?", (tid,), "one")
        if not row:
            return error(f"Transfer {tid} not found", 404)
        return jsonify(_transfer(row))

    @app.patch("/transfers/<int:tid>/cancel")
    def cancel_transfer(tid):
        # Single atomic UPDATE: safe even if two cancels race.
        row = db.run(
            "UPDATE transfers SET status = 'CANCELLED' "
            "WHERE id = ? AND status = 'PENDING' RETURNING *", (tid,), "one")
        if row:
            return jsonify(_transfer(row))
        current = db.run("SELECT status FROM transfers WHERE id = ?", (tid,), "one")
        if not current:
            return error(f"Transfer {tid} not found", 404)
        return error(f"Only PENDING transfers can be cancelled (current status: {current['status']})", 409)

    @app.get("/customers/<int:cid>/transfers")
    def customer_transfers(cid):
        status = request.args.get("status")
        if status is not None:
            status = status.upper()
            if status not in STATUSES:
                return error("status must be one of " + ", ".join(STATUSES), 400)
        if not db.run("SELECT id FROM customers WHERE id = ?", (cid,), "one"):
            return error(f"Customer {cid} not found", 404)
        sql, params = "SELECT * FROM transfers WHERE customer_id = ?", [cid]
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY created_at DESC, id DESC"
        return jsonify([_transfer(r) for r in db.run(sql, params)])

    # --- helpers used by the web page ---
    @app.get("/customers")
    def customers():
        return jsonify([{"id": r["id"], "fullName": r["full_name"]}
                        for r in db.run("SELECT id, full_name FROM customers ORDER BY full_name")])

    @app.get("/customers/<int:cid>/recipients")
    def recipients(cid):
        rows = db.run("SELECT id, full_name, country FROM recipients WHERE customer_id = ? ORDER BY full_name", (cid,))
        return jsonify([{"id": r["id"], "fullName": r["full_name"], "country": r["country"]} for r in rows])

    return app
