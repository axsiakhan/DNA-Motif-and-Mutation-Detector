import tkinter as tk
from tkinter import ttk, font
import time

# ── Trie core (mirrors trie.py logic inline so this file is self-contained) ──

END = '$'

def _create(): return {}

def _insert(t, seq):
    seq = seq.upper()
    cur = t
    for ch in seq:
        if ch not in cur: cur[ch] = {}
        cur = cur[ch]
    cur[END] = True

def _search(t, seq):
    seq = seq.upper()
    cur = t
    for ch in seq:
        if ch not in cur: return False
        cur = cur[ch]
    return END in cur

def _delete(t, seq):
    seq = seq.upper()
    if not _search(t, seq): return False
    path = []
    cur = t
    for ch in seq:
        path.append((cur, ch))
        cur = cur[ch]
    del cur[END]
    for parent, ch in reversed(path):
        if not parent[ch]: del parent[ch]
        else: break
    return True

def _collect(node, prefix, out):
    if END in node: out.append(prefix)
    for ch, child in node.items():
        if ch != END: _collect(child, prefix + ch, out)

def _prefix_search(t, prefix):
    prefix = prefix.upper()
    cur = t
    for ch in prefix:
        if ch not in cur: return []
        cur = cur[ch]
    out = []
    _collect(cur, prefix, out)
    return out

def _mutations(t, seq):
    seq = seq.upper()
    results = []
    for i in range(len(seq)):
        for b in "ATGC":
            if b == seq[i]: continue
            mut = seq[:i] + b + seq[i+1:]
            if _search(t, mut): results.append(mut)
    return results

def _count_nodes(node):
    c = 0
    for k, v in node.items():
        if k != END: c += 1 + _count_nodes(v)
    return c

def _bf_search(lst, seq):   return seq.upper() in lst
def _bf_prefix(lst, p):     return [s for s in lst if s.startswith(p.upper())]
def _bf_mutations(lst, seq):
    seq = seq.upper()
    return [s for s in lst if len(s)==len(seq) and sum(a!=b for a,b in zip(s,seq))==1]

def _trie_to_text(node, indent="", is_root=True):
    lines = []
    if is_root: lines.append("root")
    keys = sorted(k for k in node if k != END)
    for i, k in enumerate(keys):
        last = (i == len(keys)-1)
        branch = "└── " if last else "├── "
        marker = " ●" if END in node[k] else ""
        lines.append(f"{indent}{branch}{k}{marker}")
        child_indent = indent + ("    " if last else "│   ")
        lines.extend(_trie_to_text(node[k], child_indent, False))
    return lines

# ─────────────────────────────── Colours & fonts ────────────────────────────
# Light, clinical bio-lab palette

BG       = "#f4f6f4"          # off-white with a faint green tint
SURFACE  = "#ffffff"          # pure white cards / sidebar
SURFACE2 = "#eef1ee"          # input fields, subtle inset areas
BORDER   = "#d0d9d0"          # soft sage border
ACC      = "#2e6b4f"          # deep forest green — primary action
ACC2     = "#3a8f65"          # medium green — success / stats
DANGER   = "#b03a3a"          # muted red
WARN     = "#a05c00"          # amber-brown
TEXT     = "#1a2b1a"          # near-black with green undertone
MUTED    = "#7a927a"          # sage grey
SIDEBAR  = "#1e2d1e"          # dark forest green sidebar
SIDEBAR2 = "#26392b"          # slightly lighter for hover
SB_TEXT  = "#c8dbc8"          # light text on dark sidebar
SB_MUTED = "#6a866a"          # muted text on dark sidebar

# A/T/C/G — four distinct, saturated but refined bio colours
BASE_A   = "#1a7a4a"          # deep green   (Adenine)
BASE_T   = "#b05c00"          # burnt amber  (Thymine)
BASE_C   = "#1a5fa0"          # oxford blue  (Cytosine)
BASE_G   = "#8b1a6b"          # deep magenta (Guanine)

BASE_COLORS = {"A": BASE_A, "T": BASE_T, "C": BASE_C, "G": BASE_G}

def base_color(ch): return BASE_COLORS.get(ch.upper(), TEXT)

# ──────────────────────────────── App class ──────────────────────────────────

class DNAApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DNA Motif & Mutation Detection System  —  TrieMasters")
        self.geometry("940x660")
        self.minsize(800, 560)
        self.configure(bg=BG)
        self.resizable(True, True)

        self.trie = _create()
        self.bf_list = []
        self.ops = 0

        self._setup_fonts()
        self._build_ui()
        self._refresh_stats()

    # ── fonts ────────────────────────────────────────────────────────────────
    def _setup_fonts(self):
        # Body / mono for sequences
        self.fn   = font.Font(family="Courier New", size=11)
        self.fn_b = font.Font(family="Courier New", size=11, weight="bold")
        # UI labels — use Segoe UI on Windows for a clean professional look
        self.fn_ui  = font.Font(family="Segoe UI", size=10)
        self.fn_uib = font.Font(family="Segoe UI", size=10, weight="bold")
        self.fn_h   = font.Font(family="Segoe UI", size=13, weight="bold")
        self.fn_s   = font.Font(family="Segoe UI", size=9)
        self.fn_xl  = font.Font(family="Segoe UI", size=18, weight="bold")

    # ── outer layout ─────────────────────────────────────────────────────────
    def _build_ui(self):
        # left sidebar
        self.sidebar = tk.Frame(self, bg=SIDEBAR, width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # main area
        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

        self._build_sidebar()
        self._build_pages()
        self._show_page("Insert")

    # ── sidebar ──────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        # branding block
        brand = tk.Frame(self.sidebar, bg=SIDEBAR, pady=0)
        brand.pack(fill="x")
        # top accent line
        tk.Frame(brand, bg=ACC2, height=3).pack(fill="x")
        tk.Label(brand, text="🧬", font=font.Font(size=22),
                 bg=SIDEBAR, fg=SB_TEXT, pady=8).pack()
        tk.Label(brand, text="DNA Trie", font=self.fn_h,
                 bg=SIDEBAR, fg=SB_TEXT).pack()
        tk.Label(brand, text="Motif & Mutation Detection",
                 font=self.fn_s, bg=SIDEBAR, fg=SB_MUTED, pady=4).pack()
        tk.Frame(brand, bg=SIDEBAR2, height=1).pack(fill="x", pady=(8,0))

        # nav buttons
        nav_items = [
            ("Insert",      "  +  Insert"),
            ("Search",      "  ⌕  Search"),
            ("Prefix",      "  ⇥  Prefix Search"),
            ("Mutations",   "  ⚡  Mutations"),
            ("Delete",      "  ✕  Delete"),
            ("Performance", "  ▶  Performance"),
            ("Trie View",   "  ⎇  Trie View"),
        ]
        self._nav_btns = {}
        for key, label in nav_items:
            btn = tk.Button(self.sidebar, text=label, font=self.fn_ui,
                            bg=SIDEBAR, fg=SB_MUTED, relief="flat",
                            activebackground=SIDEBAR2, activeforeground=SB_TEXT,
                            anchor="w", padx=12, pady=9,
                            command=lambda k=key: self._show_page(k))
            btn.pack(fill="x")
            self._nav_btns[key] = btn

        # spacer
        tk.Frame(self.sidebar, bg=SIDEBAR).pack(fill="both", expand=True)

        # stats panel at bottom
        tk.Frame(self.sidebar, bg=SIDEBAR2, height=1).pack(fill="x")
        stat_frame = tk.Frame(self.sidebar, bg=SIDEBAR, padx=16, pady=14)
        stat_frame.pack(fill="x", side="bottom")
        tk.Label(stat_frame, text="SESSION STATS", font=self.fn_s,
                 bg=SIDEBAR, fg=SB_MUTED).pack(anchor="w", pady=(0,6))

        self.lbl_seqs  = self._stat_row(stat_frame, "Sequences stored")
        self.lbl_nodes = self._stat_row(stat_frame, "Trie nodes")
        self.lbl_ops   = self._stat_row(stat_frame, "Operations run")

    def _stat_row(self, parent, label):
        row = tk.Frame(parent, bg=SIDEBAR)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, font=self.fn_s, bg=SIDEBAR, fg=SB_MUTED,
                 anchor="w").pack(side="left")
        lbl = tk.Label(row, text="0", font=self.fn_uib, bg=SIDEBAR,
                       fg=ACC2, anchor="e")
        lbl.pack(side="right")
        return lbl

    # ── pages ────────────────────────────────────────────────────────────────
    def _build_pages(self):
        self._pages = {}
        builders = {
            "Insert":      self._page_insert,
            "Search":      self._page_search,
            "Prefix":      self._page_prefix,
            "Mutations":   self._page_mutations,
            "Delete":      self._page_delete,
            "Performance": self._page_performance,
            "Trie View":   self._page_trie_view,
        }
        for name, builder in builders.items():
            frame = tk.Frame(self.main, bg=BG)
            # white header area bg
            frame.configure(bg=SURFACE)
            builder(frame)
            self._pages[name] = frame

    def _show_page(self, name):
        for k, f in self._pages.items():
            f.pack_forget()
        self._pages[name].pack(fill="both", expand=True)
        for k, btn in self._nav_btns.items():
            if k == name:
                btn.configure(bg=ACC, fg="#ffffff")
            else:
                btn.configure(bg=SIDEBAR, fg=SB_MUTED)
        if name == "Trie View":
            self._render_trie_view()

    # ── shared widgets ───────────────────────────────────────────────────────
    def _page_header(self, parent, title, subtitle):
        hdr = tk.Frame(parent, bg=SURFACE, pady=18, padx=28)
        hdr.pack(fill="x")
        tk.Label(hdr, text=title, font=self.fn_h, bg=SURFACE, fg=TEXT,
                 anchor="w").pack(anchor="w")
        tk.Label(hdr, text=subtitle, font=self.fn_s, bg=SURFACE, fg=MUTED,
                 anchor="w").pack(anchor="w", pady=(2,0))
        tk.Frame(parent, bg=ACC2, height=2).pack(fill="x")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x")

    def _card(self, parent, pady=0):
        outer = tk.Frame(parent, bg=BG, padx=28, pady=pady or 18)
        outer.pack(fill="x")
        card = tk.Frame(outer, bg=SURFACE, relief="flat",
                        highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x")
        # subtle top-left green accent bar
        tk.Frame(card, bg=ACC2, height=2).pack(fill="x")
        return card

    def _input_row(self, parent, label_text, var):
        row = tk.Frame(parent, bg=SURFACE, padx=16, pady=10)
        row.pack(fill="x")
        tk.Label(row, text=label_text, font=self.fn_s, bg=SURFACE,
                 fg=MUTED).pack(anchor="w")
        ent = tk.Entry(row, textvariable=var, font=self.fn_b,
                       bg=SURFACE2, fg=TEXT, insertbackground=ACC,
                       relief="flat", highlightbackground=BORDER,
                       highlightthickness=1)
        ent.pack(fill="x", pady=(4, 0), ipady=7)
        def validate(*_):
            val = var.get().upper()
            clean = "".join(c for c in val if c in "ATCG")
            if clean != var.get(): var.set(clean)
        var.trace_add("write", validate)
        return ent

    def _action_btn(self, parent, text, cmd, color=ACC):
        btn = tk.Button(parent, text=text, font=self.fn_uib, command=cmd,
                        bg=color, fg="#ffffff", relief="flat",
                        activebackground=SURFACE2, activeforeground=TEXT,
                        padx=22, pady=7, cursor="hand2")
        return btn

    def _result_area(self, parent):
        frame = tk.Frame(parent, bg=BG, padx=28, pady=0)
        frame.pack(fill="both", expand=True, pady=(0, 18))
        # label
        tk.Label(frame, text="OUTPUT", font=self.fn_s, bg=BG,
                 fg=MUTED).pack(anchor="w", pady=(0,4))
        txt = tk.Text(frame, font=self.fn, bg=SURFACE, fg=TEXT,
                      relief="flat", wrap="word", state="disabled",
                      height=8, padx=14, pady=10,
                      highlightbackground=BORDER, highlightthickness=1,
                      selectbackground=SURFACE2, cursor="arrow")
        txt.pack(fill="both", expand=True)
        txt.tag_config("ok",    foreground=ACC)
        txt.tag_config("err",   foreground=DANGER)
        txt.tag_config("info",  foreground=ACC)
        txt.tag_config("muted", foreground=MUTED)
        txt.tag_config("warn",  foreground=WARN)
        txt.tag_config("bold",  font=self.fn_b)
        for ch, col in BASE_COLORS.items():
            txt.tag_config(f"base_{ch}", foreground=col, font=self.fn_b)
        txt.tag_config("diff", foreground=DANGER, underline=True, font=self.fn_b)
        return txt

    def _write(self, txt, *parts):
        """parts = list of (text, tag) or just text strings"""
        txt.configure(state="normal")
        txt.delete("1.0", "end")
        for part in parts:
            if isinstance(part, tuple):
                txt.insert("end", part[0], part[1])
            else:
                txt.insert("end", part)
        txt.configure(state="disabled")

    def _write_seq(self, txt, seq):
        """Insert a coloured DNA sequence into txt widget."""
        for ch in seq:
            txt.insert("end", ch, f"base_{ch}")

    # ── Page: Insert ─────────────────────────────────────────────────────────
    def _page_insert(self, parent):
        self._page_header(parent, "Insert Sequence",
                          "Add a DNA sequence to the Trie.")
        card = self._card(parent)

        self._ins_var = tk.StringVar()
        ent = self._input_row(card, "DNA sequence  (A T C G only)", self._ins_var)
        ent.bind("<Return>", lambda e: self._do_insert())

        btn_row = tk.Frame(card, bg=SURFACE, padx=16, pady=4)
        btn_row.pack(fill="x")
        self._action_btn(btn_row, "  Insert  ", self._do_insert).pack(side="left")

        # stored sequences list
        tk.Frame(parent, bg=BG, height=12).pack()
        lbl_frame = tk.Frame(parent, bg=BG, padx=28)
        lbl_frame.pack(fill="x")
        tk.Label(lbl_frame, text="Stored sequences", font=self.fn_s,
                 bg=BG, fg=MUTED).pack(anchor="w")

        self._ins_result = self._result_area(parent)

    def _do_insert(self):
        seq = self._ins_var.get().upper()
        txt = self._ins_result
        if not seq:
            self._write(txt, ("No sequence entered.", "muted")); return
        if seq in self.bf_list:
            self._write(txt, ("Already exists: ", "warn"), (seq, "bold")); return
        _insert(self.trie, seq)
        self.bf_list.append(seq)
        self.ops += 1
        self._ins_var.set("")
        self._refresh_stats()
        self._refresh_stored_list()

    def _refresh_stored_list(self):
        txt = self._ins_result
        txt.configure(state="normal")
        txt.delete("1.0", "end")
        if not self.bf_list:
            txt.insert("end", "No sequences inserted yet.", "muted")
        else:
            for i, seq in enumerate(self.bf_list):
                if i > 0: txt.insert("end", "   ")
                self._write_seq(txt, seq)
        txt.configure(state="disabled")

    # ── Page: Search ─────────────────────────────────────────────────────────
    def _page_search(self, parent):
        self._page_header(parent, "Exact Search",
                          "Check whether a full sequence exists in the Trie.")
        card = self._card(parent)
        self._srch_var = tk.StringVar()
        ent = self._input_row(card, "DNA sequence", self._srch_var)
        ent.bind("<Return>", lambda e: self._do_search())
        btn_row = tk.Frame(card, bg=SURFACE, padx=16, pady=4)
        btn_row.pack(fill="x")
        self._action_btn(btn_row, "  Search  ", self._do_search).pack(side="left")
        self._srch_result = self._result_area(parent)

    def _do_search(self):
        seq = self._srch_var.get().upper()
        txt = self._srch_result
        if not seq:
            self._write(txt, ("No sequence entered.", "muted")); return
        found = _search(self.trie, seq)
        self.ops += 1
        self._refresh_stats()
        txt.configure(state="normal")
        txt.delete("1.0", "end")
        if found:
            txt.insert("end", "✓  FOUND:  ", "ok")
            self._write_seq(txt, seq)
        else:
            txt.insert("end", "✗  NOT FOUND:  ", "err")
            self._write_seq(txt, seq)
        txt.configure(state="disabled")

    # ── Page: Prefix ─────────────────────────────────────────────────────────
    def _page_prefix(self, parent):
        self._page_header(parent, "Prefix Search",
                          "Find all sequences that start with a given prefix.")
        card = self._card(parent)
        self._pfx_var = tk.StringVar()
        ent = self._input_row(card, "Prefix", self._pfx_var)
        ent.bind("<Return>", lambda e: self._do_prefix())
        btn_row = tk.Frame(card, bg=SURFACE, padx=16, pady=4)
        btn_row.pack(fill="x")
        self._action_btn(btn_row, "  Find  ", self._do_prefix).pack(side="left")
        self._pfx_result = self._result_area(parent)

    def _do_prefix(self):
        pfx = self._pfx_var.get().upper()
        txt = self._pfx_result
        if not pfx:
            self._write(txt, ("No prefix entered.", "muted")); return
        results = _prefix_search(self.trie, pfx)
        self.ops += 1
        self._refresh_stats()
        txt.configure(state="normal")
        txt.delete("1.0", "end")
        if not results:
            txt.insert("end", "✗  No matches for prefix  ", "err")
            self._write_seq(txt, pfx)
        else:
            txt.insert("end", f"✓  {len(results)} match(es) for prefix  ", "ok")
            self._write_seq(txt, pfx)
            txt.insert("end", "\n\n")
            for seq in results:
                txt.insert("end", "   ")
                self._write_seq(txt, seq)
                txt.insert("end", "\n")
        txt.configure(state="disabled")

    # ── Page: Mutations ───────────────────────────────────────────────────────
    def _page_mutations(self, parent):
        self._page_header(parent, "Mutation Detection",
                          "Find all stored sequences differing by exactly 1 base.")
        card = self._card(parent)
        self._mut_var = tk.StringVar()
        ent = self._input_row(card, "Query sequence", self._mut_var)
        ent.bind("<Return>", lambda e: self._do_mutations())
        btn_row = tk.Frame(card, bg=SURFACE, padx=16, pady=4)
        btn_row.pack(fill="x")
        self._action_btn(btn_row, "  Detect  ", self._do_mutations,
                         color="#7c5cbf").pack(side="left")
        self._mut_result = self._result_area(parent)

    def _do_mutations(self):
        seq = self._mut_var.get().upper()
        txt = self._mut_result
        if not seq:
            self._write(txt, ("No sequence entered.", "muted")); return
        results = _mutations(self.trie, seq)
        self.ops += 1
        self._refresh_stats()
        txt.configure(state="normal")
        txt.delete("1.0", "end")
        if not results:
            txt.insert("end", "✗  No 1-base mutations found for  ", "err")
            self._write_seq(txt, seq)
        else:
            txt.insert("end", f"⚡  {len(results)} mutation(s) of  ", "info")
            self._write_seq(txt, seq)
            txt.insert("end", "\n\n")
            txt.insert("end", "   (underlined = mutated base)\n\n", "muted")
            for mut in results:
                txt.insert("end", "   ")
                for i, (a, b) in enumerate(zip(seq, mut)):
                    if a != b:
                        txt.insert("end", b, ("diff",))
                    else:
                        txt.insert("end", b, f"base_{b}")
                txt.insert("end", "\n")
        txt.configure(state="disabled")

    # ── Page: Delete ─────────────────────────────────────────────────────────
    def _page_delete(self, parent):
        self._page_header(parent, "Delete Sequence",
                          "Remove a sequence and clean up empty Trie nodes.")
        card = self._card(parent)
        self._del_var = tk.StringVar()
        ent = self._input_row(card, "DNA sequence to delete", self._del_var)
        ent.bind("<Return>", lambda e: self._do_delete())
        btn_row = tk.Frame(card, bg=SURFACE, padx=16, pady=4)
        btn_row.pack(fill="x")
        self._action_btn(btn_row, "  Delete  ", self._do_delete,
                         color=DANGER).pack(side="left")
        self._del_result = self._result_area(parent)

    def _do_delete(self):
        seq = self._del_var.get().upper()
        txt = self._del_result
        if not seq:
            self._write(txt, ("No sequence entered.", "muted")); return
        if not _search(self.trie, seq):
            txt.configure(state="normal"); txt.delete("1.0","end")
            txt.insert("end", "✗  Not found:  ", "err")
            self._write_seq(txt, seq)
            txt.configure(state="disabled"); return
        _delete(self.trie, seq)
        self.bf_list.remove(seq)
        self.ops += 1
        self._del_var.set("")
        self._refresh_stats()
        txt.configure(state="normal"); txt.delete("1.0","end")
        txt.insert("end", "✓  Deleted:  ", "ok")
        self._write_seq(txt, seq)
        txt.insert("end", "   (empty nodes pruned)", "muted")
        txt.configure(state="disabled")

    # ── Page: Performance ─────────────────────────────────────────────────────
    def _page_performance(self, parent):
        self._page_header(parent, "Performance Comparison",
                          "Trie vs brute force — averaged over 5 000 repetitions.")
        card = self._card(parent)

        self._perf_var = tk.StringVar()
        ent = self._input_row(card, "Query sequence / prefix", self._perf_var)
        ent.bind("<Return>", lambda e: self._do_perf())

        # operation selector
        op_row = tk.Frame(card, bg=SURFACE, padx=16, pady=8)
        op_row.pack(fill="x")
        tk.Label(op_row, text="Operation", font=self.fn_s,
                 bg=SURFACE, fg=MUTED).pack(anchor="w")
        self._perf_op = tk.StringVar(value="search")
        for val, lbl in [("search","Exact search"),
                         ("prefix","Prefix search"),
                         ("mutate","Mutation detection")]:
            rb = tk.Radiobutton(op_row, text=lbl, variable=self._perf_op,
                                value=val, font=self.fn_s,
                                bg=SURFACE, fg=TEXT, selectcolor=SURFACE2,
                                activebackground=SURFACE, activeforeground=TEXT)
            rb.pack(side="left", padx=(0,14))

        btn_row = tk.Frame(card, bg=SURFACE, padx=16, pady=4)
        btn_row.pack(fill="x")
        self._action_btn(btn_row, "  Run comparison  ",
                         self._do_perf, color="#1d6fa4").pack(side="left")

        self._perf_result = self._result_area(parent)

    def _do_perf(self):
        seq = self._perf_var.get().upper()
        txt = self._perf_result
        op  = self._perf_op.get()
        if not seq:
            self._write(txt, ("No sequence entered.", "muted")); return
        if not self.bf_list:
            self._write(txt, ("Insert some sequences first.", "warn")); return

        REPS = 5000

        if   op == "search": fn_t, fn_b = lambda s: _search(self.trie,s),  lambda s: _bf_search(self.bf_list,s)
        elif op == "prefix":  fn_t, fn_b = lambda s: _prefix_search(self.trie,s), lambda s: _bf_prefix(self.bf_list,s)
        else:                 fn_t, fn_b = lambda s: _mutations(self.trie,s),     lambda s: _bf_mutations(self.bf_list,s)

        t0 = time.perf_counter()
        for _ in range(REPS): tr = fn_t(seq)
        t_trie = (time.perf_counter() - t0) / REPS * 1e6   # µs

        t0 = time.perf_counter()
        for _ in range(REPS): br = fn_b(seq)
        t_bf   = (time.perf_counter() - t0) / REPS * 1e6

        self.ops += 1
        self._refresh_stats()

        def fmt_res(r):
            if isinstance(r, bool): return "Found" if r else "Not found"
            return f"{len(r)} result(s)"

        ratio = t_bf / t_trie if t_trie > 0 else 0

        txt.configure(state="normal"); txt.delete("1.0","end")
        txt.insert("end", f"Trie          {t_trie:>10.3f} µs   →  ", "info")
        txt.insert("end", fmt_res(tr) + "\n", "ok")
        txt.insert("end", f"Brute force   {t_bf:>10.3f} µs   →  ", "muted")
        txt.insert("end", fmt_res(br) + "\n\n", "muted")
        if ratio > 1.05:
            txt.insert("end", f"⚡  Trie was {ratio:.1f}× faster\n", "ok")
        elif ratio < 0.95:
            txt.insert("end", f"  Brute force was {1/ratio:.1f}× faster "
                              f"(expected on tiny datasets)\n", "warn")
        else:
            txt.insert("end", "  Performance roughly equal at this dataset size.\n","muted")
        txt.insert("end",
                   f"\n(Averaged over {REPS:,} repetitions  ·  "
                   f"{len(self.bf_list)} sequence(s) stored)", "muted")
        txt.configure(state="disabled")

    # ── Page: Trie View ───────────────────────────────────────────────────────
    def _page_trie_view(self, parent):
        self._page_header(parent, "Trie Structure",
                          "Visual tree of all stored sequences.")

        frame = tk.Frame(parent, bg=BG, padx=28, pady=12)
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="OUTPUT", font=self.fn_s, bg=BG,
                 fg=MUTED).pack(anchor="w", pady=(0,4))

        self._trie_txt = tk.Text(frame, font=self.fn, bg=SURFACE, fg=TEXT,
                                 relief="flat", wrap="none", state="disabled",
                                 padx=14, pady=12,
                                 highlightbackground=BORDER,
                                 highlightthickness=1,
                                 selectbackground=SURFACE2)
        sb_y = tk.Scrollbar(frame, command=self._trie_txt.yview)
        sb_x = tk.Scrollbar(frame, orient="horizontal",
                            command=self._trie_txt.xview)
        self._trie_txt.configure(yscrollcommand=sb_y.set,
                                 xscrollcommand=sb_x.set)

        sb_y.pack(side="right", fill="y")
        sb_x.pack(side="bottom", fill="x")
        self._trie_txt.pack(fill="both", expand=True)

        for ch, col in BASE_COLORS.items():
            self._trie_txt.tag_config(f"b_{ch}", foreground=col, font=self.fn_b)
        self._trie_txt.tag_config("muted",      foreground=MUTED)
        self._trie_txt.tag_config("end_marker", foreground=ACC2)

    def _render_trie_view(self):
        txt = self._trie_txt
        txt.configure(state="normal"); txt.delete("1.0","end")
        if not self.trie:
            txt.insert("end", "Insert some sequences to see the Trie.", "muted")
            txt.configure(state="disabled"); return
        lines = _trie_to_text(self.trie)
        for line in lines:
            # colour each base letter in the line
            i = 0
            while i < len(line):
                ch = line[i]
                if ch in "ATCG":
                    txt.insert("end", ch, f"b_{ch}")
                elif ch == "●":
                    txt.insert("end", ch, "end_marker")
                else:
                    txt.insert("end", ch, "muted")
                i += 1
            txt.insert("end", "\n")
        txt.configure(state="disabled")

    # ── stats ────────────────────────────────────────────────────────────────
    def _refresh_stats(self):
        self.lbl_seqs.configure(text=str(len(self.bf_list)))
        self.lbl_nodes.configure(text=str(_count_nodes(self.trie)))
        self.lbl_ops.configure(text=str(self.ops))


if __name__ == "__main__":
    app = DNAApp()
    app.mainloop()
