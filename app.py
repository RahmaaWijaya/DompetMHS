# ============================================================
#  app.py  — Flask entry point
#  Pencatat Keuangan Mahasiswa
# ============================================================
from flask import Flask, render_template, request, jsonify
from datetime import datetime
from data_structures import TransactionArray, UndoStack, TransactionLinkedList, CategoryTree
from database import init_db, get_conn

app = Flask(__name__)
init_db()

# ── Inisialisasi struktur data (in-memory, reset saat restart) ──
tx_array   = TransactionArray()          # Array  : semua transaksi
undo_stack = UndoStack(max_size=20)      # Stack  : undo history
tx_history = TransactionLinkedList()     # Linked List: kronologi
cat_tree   = CategoryTree()              # Tree   : hierarki kategori

def _summary():
    income  = tx_array.total_income()
    expense = tx_array.total_expense()
    return {
        "income":  income,
        "expense": expense,
        "balance": income - expense,
        "count":   len(tx_array),
        "can_undo": not undo_stack.is_empty()
    }

# ── Seed data contoh ──
def _load_from_db():
    """Muat semua transaksi dari SQLite ke struktur data saat startup."""
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM transactions ORDER BY id ASC").fetchall()
    for row in rows:
        tx = dict(row)
        tx_array.append(tx)
        tx_history.prepend(tx)
    cat_tree.update_totals(tx_array.get_all())

_load_from_db()   # ← dipanggil sekali saat server start
# ══════════════════════════════════════════════
#  ROUTES
# ══════════════════════════════════════════════

@app.route("/")
def index():
    return render_template("index.html")

# ── GET semua transaksi ──
@app.route("/api/transactions", methods=["GET"])
def get_transactions():
    sort   = request.args.get("sort", "date_desc")
    filter_type = request.args.get("type", "all")

    txs = tx_array.sort_by_date(descending=(sort == "date_desc"))
    if filter_type != "all":
        txs = [t for t in txs if t["type"] == filter_type]

    return jsonify({
        "transactions": txs,
        "summary": _summary()
    })

# ── POST tambah transaksi ──
@app.route("/api/transactions", methods=["POST"])
def add_transaction():
    body = request.get_json()
    # ... validasi tetap sama ...

    # Simpan ke SQLite dulu, ambil id yang di-generate
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO transactions (type, category, subcategory, amount, note, date) VALUES (?,?,?,?,?,?)",
            (body["type"], body["category"], body.get("subcategory",""),
             float(body["amount"]), body.get("note",""), body["date"])
        )
        conn.commit()
        tx_id = cur.lastrowid   # ← id dari SQLite, bukan _id_counter

    tx = {
        "id":          tx_id,
        "type":        body["type"],
        "category":    body["category"],
        "subcategory": body.get("subcategory", ""),
        "amount":      float(body["amount"]),
        "note":        body.get("note", ""),
        "date":        body["date"],
    }

    # Masukkan juga ke struktur data in-memory
    tx_array.append(tx)
    tx_history.prepend(tx)
    undo_stack.push({"op": "add", "data": tx})
    cat_tree.update_totals(tx_array.get_all())

    return jsonify({"message": "Transaksi ditambahkan", "transaction": tx, "summary": _summary()})

# ── DELETE hapus transaksi ──
@app.route("/api/transactions/<int:tx_id>", methods=["DELETE"])
def delete_transaction(tx_id):
    all_tx = tx_array.get_all()
    tx_data = next((t for t in all_tx if t["id"] == tx_id), None)
    if not tx_data:
        return jsonify({"error": "Transaksi tidak ditemukan"}), 404

    # Hapus dari SQLite
    with get_conn() as conn:
        conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
        conn.commit()

    # Hapus dari struktur data in-memory
    tx_array.delete_by_id(tx_id)
    tx_history.remove_by_id(tx_id)
    undo_stack.push({"op": "delete", "data": tx_data})
    cat_tree.update_totals(tx_array.get_all())

    return jsonify({"message": "Transaksi dihapus", "summary": _summary()})

# ── POST undo aksi terakhir ──
@app.route("/api/undo", methods=["POST"])
def undo():
    action = undo_stack.pop()
    if not action:
        return jsonify({"error": "Tidak ada yang bisa di-undo"}), 400

    if action["op"] == "add":
        # Batalkan penambahan → hapus dari DB
        with get_conn() as conn:
            conn.execute("DELETE FROM transactions WHERE id = ?", (action["data"]["id"],))
            conn.commit()
        tx_array.delete_by_id(action["data"]["id"])
        tx_history.remove_by_id(action["data"]["id"])

    elif action["op"] == "delete":
        # Batalkan penghapusan → masukkan kembali ke DB
        d = action["data"]
        with get_conn() as conn:
            conn.execute(
                "INSERT INTO transactions (id, type, category, subcategory, amount, note, date) VALUES (?,?,?,?,?,?,?)",
                (d["id"], d["type"], d["category"], d["subcategory"], d["amount"], d["note"], d["date"])
            )
            conn.commit()
        tx_array.append(d)
        tx_history.prepend(d)

    cat_tree.update_totals(tx_array.get_all())
    return jsonify({"message": f"Undo: {action['op']} berhasil", "summary": _summary()})

# ── GET kategori dari Tree ──
@app.route("/api/categories/<tx_type>", methods=["GET"])
def get_categories(tx_type):
    cats = cat_tree.get_categories(tx_type)
    return jsonify({"categories": cats})

@app.route("/api/subcategories/<tx_type>/<category>", methods=["GET"])
def get_subcategories(tx_type, category):
    subs = cat_tree.get_subcategories(tx_type, category)
    return jsonify({"subcategories": subs})

# ── GET data tree untuk chart ──
@app.route("/api/tree/<tx_type>", methods=["GET"])
def get_tree(tx_type):
    cat_tree.update_totals(tx_array.get_all())
    return jsonify({"tree": cat_tree.to_dict(tx_type)})

# ── GET histori dari Linked List ──
@app.route("/api/history", methods=["GET"])
def get_history():
    return jsonify({"history": tx_history.to_list()})

if __name__ == "__main__":
    app.run(debug=True, port=5000)