# ============================================================
#  data_structures.py
#  Implementasi manual: Array, Stack, Linked List, Tree
#  Dipakai oleh aplikasi Pencatat Keuangan Mahasiswa
# ============================================================


# ─────────────────────────────────────────────
#  1. ARRAY  — menyimpan semua transaksi
#     Operasi: tambah, hapus by index, cari, urutkan
# ─────────────────────────────────────────────
class TransactionArray:
    """
    Array dinamis untuk menyimpan seluruh daftar transaksi.
    Mendukung insert, delete, search, dan sort manual.
    """
    def __init__(self):
        self._data = []

    def append(self, item: dict):
        self._data.append(item)

    def delete_by_id(self, tx_id: int) -> bool:
        for i, item in enumerate(self._data):
            if item["id"] == tx_id:
                self._data.pop(i)
                return True
        return False

    def get_all(self) -> list:
        return list(self._data)

    def filter_by_type(self, tx_type: str) -> list:
        """tx_type: 'income' atau 'expense'"""
        return [t for t in self._data if t["type"] == tx_type]

    def sort_by_date(self, descending=True) -> list:
        """Bubble sort manual berdasarkan tanggal."""
        arr = list(self._data)
        n = len(arr)
        for i in range(n):
            for j in range(0, n - i - 1):
                cmp_a = arr[j]["date"]
                cmp_b = arr[j + 1]["date"]
                if (descending and cmp_a < cmp_b) or (not descending and cmp_a > cmp_b):
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr

    def total_income(self) -> float:
        return sum(t["amount"] for t in self._data if t["type"] == "income")

    def total_expense(self) -> float:
        return sum(t["amount"] for t in self._data if t["type"] == "expense")

    def __len__(self):
        return len(self._data)


# ─────────────────────────────────────────────
#  2. STACK  — undo transaksi terakhir
#     LIFO: transaksi terakhir ditambah, pertama di-undo
# ─────────────────────────────────────────────
class UndoStack:
    """
    Stack (LIFO) untuk menyimpan riwayat aksi agar bisa di-undo.
    Setiap kali transaksi ditambah/dihapus, aksi disimpan di sini.
    """
    def __init__(self, max_size: int = 20):
        self._stack = []
        self._max = max_size

    def push(self, action: dict):
        """
        action = {
            "op":   "add" | "delete",
            "data": <dict transaksi>
        }
        """
        if len(self._stack) >= self._max:
            self._stack.pop(0)          # buang aksi terlama jika penuh
        self._stack.append(action)

    def pop(self) -> dict | None:
        if self._stack:
            return self._stack.pop()
        return None

    def peek(self) -> dict | None:
        return self._stack[-1] if self._stack else None

    def is_empty(self) -> bool:
        return len(self._stack) == 0

    def size(self) -> int:
        return len(self._stack)


# ─────────────────────────────────────────────
#  3. LINKED LIST  — histori transaksi kronologis
#     Setiap node = satu transaksi, terhubung ke berikutnya
# ─────────────────────────────────────────────
class TxNode:
    """Satu node dalam Linked List transaksi."""
    def __init__(self, data: dict):
        self.data = data
        self.next: "TxNode | None" = None


class TransactionLinkedList:
    """
    Singly Linked List untuk histori kronologis transaksi.
    Node baru selalu ditambah di HEAD (terbaru di depan).
    """
    def __init__(self):
        self.head: TxNode | None = None
        self._size = 0

    def prepend(self, data: dict):
        """Tambah transaksi baru di depan (O(1))."""
        node = TxNode(data)
        node.next = self.head
        self.head = node
        self._size += 1

    def remove_by_id(self, tx_id: int) -> bool:
        """Hapus node berdasarkan id transaksi."""
        prev, curr = None, self.head
        while curr:
            if curr.data["id"] == tx_id:
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                self._size -= 1
                return True
            prev, curr = curr, curr.next
        return False

    def to_list(self) -> list:
        """Konversi ke list Python biasa (untuk JSON response)."""
        result, curr = [], self.head
        while curr:
            result.append(curr.data)
            curr = curr.next
        return result

    def __len__(self):
        return self._size


# ─────────────────────────────────────────────
#  4. TREE  — hierarki kategori pengeluaran/pemasukan
#     Root → Tipe (income/expense) → Kategori → Sub-kategori
# ─────────────────────────────────────────────
class CategoryNode:
    """Node dalam pohon kategori."""
    def __init__(self, name: str, cat_type: str = ""):
        self.name = name
        self.cat_type = cat_type          # "income" | "expense" | ""
        self.children: list["CategoryNode"] = []
        self.total: float = 0.0           # akumulasi nominal di node ini

    def add_child(self, node: "CategoryNode") -> "CategoryNode":
        self.children.append(node)
        return node

    def find_child(self, name: str) -> "CategoryNode | None":
        for c in self.children:
            if c.name.lower() == name.lower():
                return c
        return None


class CategoryTree:
    """
    Tree dua level di bawah root:
      root
      ├── income
      │   ├── Kiriman Ortu
      │   ├── Beasiswa
      │   └── Freelance
      │       └── Desain
      └── expense
          ├── Makanan
          │   ├── Sarapan
          │   └── Makan Siang
          ├── Transportasi
          ├── Pendidikan
          └── Hiburan
    """
    def __init__(self):
        self.root = CategoryNode("root")
        self._income_node = self.root.add_child(CategoryNode("income", "income"))
        self._expense_node = self.root.add_child(CategoryNode("expense", "expense"))
        self._build_default()

    def _build_default(self):
        inc = self._income_node
        inc.add_child(CategoryNode("Kiriman Ortu", "income"))
        inc.add_child(CategoryNode("Beasiswa", "income"))
        freelance = inc.add_child(CategoryNode("Freelance", "income"))
        freelance.add_child(CategoryNode("Desain", "income"))
        freelance.add_child(CategoryNode("Coding", "income"))

        exp = self._expense_node
        food = exp.add_child(CategoryNode("Makanan", "expense"))
        food.add_child(CategoryNode("Sarapan", "expense"))
        food.add_child(CategoryNode("Makan Siang", "expense"))
        food.add_child(CategoryNode("Makan Malam", "expense"))
        exp.add_child(CategoryNode("Transportasi", "expense"))
        edu = exp.add_child(CategoryNode("Pendidikan", "expense"))
        edu.add_child(CategoryNode("Buku", "expense"))
        edu.add_child(CategoryNode("Kursus", "expense"))
        exp.add_child(CategoryNode("Hiburan", "expense"))
        exp.add_child(CategoryNode("Kesehatan", "expense"))
        exp.add_child(CategoryNode("Kos & Utilitas", "expense"))

    def get_categories(self, tx_type: str) -> list[str]:
        """Kembalikan nama kategori level-1 sesuai tipe."""
        parent = self._income_node if tx_type == "income" else self._expense_node
        return [c.name for c in parent.children]

    def get_subcategories(self, tx_type: str, category: str) -> list[str]:
        parent = self._income_node if tx_type == "income" else self._expense_node
        node = parent.find_child(category)
        if node:
            return [c.name for c in node.children]
        return []

    def update_totals(self, transactions: list):
        """Hitung ulang total nominal di setiap node dari list transaksi."""
        self._reset_totals(self.root)
        for t in transactions:
            parent = self._income_node if t["type"] == "income" else self._expense_node
            cat_node = parent.find_child(t.get("category", ""))
            if cat_node:
                cat_node.total += t["amount"]
                sub_node = cat_node.find_child(t.get("subcategory", ""))
                if sub_node:
                    sub_node.total += t["amount"]

    def _reset_totals(self, node: CategoryNode):
        node.total = 0.0
        for c in node.children:
            self._reset_totals(c)

    def to_dict(self, tx_type: str) -> list:
        """Serialisasi subtree ke list of dict untuk JSON."""
        parent = self._income_node if tx_type == "income" else self._expense_node
        return [
            {
                "name": c.name,
                "total": c.total,
                "subcategories": [
                    {"name": s.name, "total": s.total}
                    for s in c.children
                ]
            }
            for c in parent.children
        ]