// ============================================================
//  app.js — Frontend logic untuk DompetMHS
// ============================================================

const $ = id => document.getElementById(id);
const fmt = n => "Rp " + Math.round(n).toLocaleString("id-ID");

let currentType = "expense";

// ── Toast notification ──
function toast(msg, type = "ok") {
  const el = $("toast");
  el.textContent = msg;
  el.className = `toast show ${type}`;
  setTimeout(() => { el.className = "toast"; }, 2500);
}

// ── Update summary cards ──
function updateSummary(s) {
  $("stat-balance").textContent = fmt(s.balance);
  $("stat-income").textContent  = fmt(s.income);
  $("stat-expense").textContent = fmt(s.expense);
  $("stat-count").textContent   = s.count;
  $("undo-badge").textContent   = s.can_undo ? "✓" : "0";
  $("btn-undo").style.opacity   = s.can_undo ? "1" : "0.4";
}

// ── Render satu transaksi ──
function renderTxItem(t, showDelete = true) {
  const sign   = t.type === "income" ? "+" : "−";
  const subcat = t.subcategory ? ` · ${t.subcategory}` : "";
  const note   = t.note ? ` — ${t.note}` : "";
  return `
    <div class="tx-item" id="tx-${t.id}">
      <span class="tx-dot ${t.type}"></span>
      <div class="tx-info">
        <div class="tx-cat">${t.category}${subcat}</div>
        <div class="tx-meta">${t.date}${note}</div>
      </div>
      <span class="tx-amount ${t.type}">${sign} ${fmt(t.amount)}</span>
      ${showDelete ? `<button class="tx-del" onclick="deleteTx(${t.id})" title="Hapus">×</button>` : ""}
    </div>`;
}

// ── Load dashboard ──
async function loadDashboard() {
  const res  = await fetch("/api/transactions?sort=date_desc");
  const data = await res.json();
  updateSummary(data.summary);
  const recent = data.transactions.slice(0, 5);
  $("recent-list").innerHTML = recent.length
    ? recent.map(t => renderTxItem(t)).join("")
    : `<p class="empty">Belum ada transaksi.</p>`;
}

// ── Load semua transaksi ──
async function loadTransactions() {
  const type = $("filter-type").value;
  const sort = $("filter-sort").value;
  const res  = await fetch(`/api/transactions?type=${type}&sort=${sort}`);
  const data = await res.json();
  updateSummary(data.summary);
  $("all-tx-list").innerHTML = data.transactions.length
    ? data.transactions.map(t => renderTxItem(t)).join("")
    : `<p class="empty">Tidak ada transaksi.</p>`;
}

// ── Load tree kategori ──
async function loadTree() {
  const [expRes, incRes] = await Promise.all([
    fetch("/api/tree/expense"),
    fetch("/api/tree/income")
  ]);
  const expData = await expRes.json();
  const incData = await incRes.json();

  const maxExp = Math.max(...expData.tree.map(c => c.total), 1);
  const maxInc = Math.max(...incData.tree.map(c => c.total), 1);

  function renderTree(categories, maxVal, barClass) {
    if (!categories.length) return `<p class="empty">Tidak ada data.</p>`;
    return categories.map(cat => {
      const pct = Math.round((cat.total / maxVal) * 100);
      const subs = cat.subcategories.filter(s => s.total > 0);
      return `
        <div class="tree-category">
          <div class="tree-cat-head">
            <span class="tree-cat-name">${cat.name}</span>
            <span class="tree-cat-amount">${fmt(cat.total)}</span>
          </div>
          <div class="tree-bar-wrap">
            <div class="tree-bar ${barClass}" style="width:${pct}%"></div>
          </div>
          ${subs.length ? `<div class="tree-subs">${subs.map(s =>
            `<div class="tree-sub"><span>${s.name}</span><span>${fmt(s.total)}</span></div>`
          ).join("")}</div>` : ""}
        </div>`;
    }).join("");
  }

  $("tree-expense").innerHTML = renderTree(expData.tree, maxExp, "");
  $("tree-income").innerHTML  = renderTree(incData.tree, maxInc, "income-bar");
}

// ── Load linked list history ──
async function loadHistory() {
  const res  = await fetch("/api/history");
  const data = await res.json();
  if (!data.history.length) {
    $("ll-list").innerHTML = `<p class="empty">Belum ada histori.</p>`;
    return;
  }
  $("ll-list").innerHTML = data.history.map((t, i) => {
    const sign = t.type === "income" ? "+" : "−";
    const sub  = t.subcategory ? ` › ${t.subcategory}` : "";
    return `
      <div class="ll-node">
        <div class="ll-connector">
          <div class="ll-dot-node"></div>
          <div class="ll-line"></div>
        </div>
        <div class="ll-content">
          <div class="ll-left">
            <span class="ll-cat">${t.category}${sub}</span>
            <span class="ll-meta">${t.date}${t.note ? " · " + t.note : ""} · #${t.id}</span>
          </div>
          <span class="ll-amt ${t.type}">${sign} ${fmt(t.amount)}</span>
        </div>
      </div>`;
  }).join("");
}

// ── Tambah transaksi ──
$("btn-add").addEventListener("click", async () => {
  const amount = parseFloat($("f-amount").value);
  const cat    = $("f-category").value;
  const date   = $("f-date").value;

  if (!cat || cat === "— pilih —") return toast("Pilih kategori dulu!", "err");
  if (!amount || amount <= 0)      return toast("Jumlah harus lebih dari 0", "err");
  if (!date)                        return toast("Tanggal wajib diisi", "err");

  const body = {
    type:        currentType,
    category:    cat,
    subcategory: $("f-sub").value === "— opsional —" ? "" : $("f-sub").value,
    amount,
    note:  $("f-note").value,
    date
  };

  const res  = await fetch("/api/transactions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
  const data = await res.json();
  if (!res.ok) return toast(data.error, "err");

  toast("Transaksi berhasil ditambahkan ✓");
  updateSummary(data.summary);

  $("f-amount").value = "";
  $("f-note").value   = "";

  // refresh view aktif
  const active = document.querySelector(".view.active").id;
  if (active === "view-dashboard")    loadDashboard();
  if (active === "view-transactions") loadTransactions();
  if (active === "view-categories")   loadTree();
  loadHistory();
});

// ── Hapus transaksi ──
async function deleteTx(id) {
  if (!confirm("Hapus transaksi ini?")) return;
  const res  = await fetch(`/api/transactions/${id}`, { method: "DELETE" });
  const data = await res.json();
  if (!res.ok) return toast(data.error, "err");
  toast("Transaksi dihapus", "ok");
  updateSummary(data.summary);
  loadDashboard();
  loadTransactions();
  loadTree();
  loadHistory();
}

// ── Undo ──
$("btn-undo").addEventListener("click", async () => {
  const res  = await fetch("/api/undo", { method: "POST" });
  const data = await res.json();
  if (!res.ok) return toast(data.error, "err");
  toast(data.message, "ok");
  updateSummary(data.summary);
  loadDashboard();
  loadTransactions();
  loadTree();
  loadHistory();
});

// ── Type toggle ──
document.querySelectorAll(".type-btn").forEach(btn => {
  btn.addEventListener("click", async () => {
    document.querySelectorAll(".type-btn").forEach(b => b.classList.remove("active", "income", "expense"));
    btn.classList.add("active", btn.dataset.type);
    currentType = btn.dataset.type;
    await loadCategories(currentType);
  });
});

// ── Load kategori dari tree ──
async function loadCategories(type) {
  const res  = await fetch(`/api/categories/${type}`);
  const data = await res.json();
  $("f-category").innerHTML = `<option>— pilih —</option>` +
    data.categories.map(c => `<option>${c}</option>`).join("");
  $("f-sub").innerHTML = `<option>— opsional —</option>`;
}

// ── Load sub-kategori ──
$("f-category").addEventListener("change", async () => {
  const cat  = $("f-category").value;
  if (cat === "— pilih —") return;
  const res  = await fetch(`/api/subcategories/${currentType}/${encodeURIComponent(cat)}`);
  const data = await res.json();
  $("f-sub").innerHTML = `<option>— opsional —</option>` +
    data.subcategories.map(s => `<option>${s}</option>`).join("");
});

// ── Filter change ──
$("filter-type").addEventListener("change", loadTransactions);
$("filter-sort").addEventListener("change", loadTransactions);

// ── Navigation ──
const views = {
  dashboard:    { el: $("view-dashboard"),    title: "Dashboard",    sub: "Ringkasan keuangan kamu",          load: loadDashboard },
  transactions: { el: $("view-transactions"), title: "Transaksi",    sub: "Semua transaksi (Array)",           load: loadTransactions },
  categories:   { el: $("view-categories"),   title: "Kategori",     sub: "Hierarki pengeluaran (Tree)",       load: loadTree },
  history:      { el: $("view-history"),       title: "Histori LL",   sub: "Linked List — node terbaru di atas", load: loadHistory },
};

document.querySelectorAll(".nav-item").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
    btn.classList.add("active");
    const key = btn.dataset.view;
    views[key].el.classList.add("active");
    $("page-title").textContent = views[key].title;
    $("page-sub").textContent   = views[key].sub;
    views[key].load();
  });
});

// ── Init ──
async function init() {
  // set default date ke hari ini
  $("f-date").valueAsDate = new Date();
  // set tombol expense aktif
  document.querySelector('[data-type="expense"]').classList.add("active", "expense");
  await loadCategories("expense");
  loadDashboard();
}

init();