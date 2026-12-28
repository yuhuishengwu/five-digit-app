import os, re, tkinter as tk
from tkinter import filedialog, messagebox

POS_NAMES = ["万位", "千位", "百位", "十位", "个位"]

def extract_latest_five_digits(path):
    latest = None
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line: continue
            parts = re.split(r"\s+", line)
            if len(parts) < 2: continue
            num = parts[-1]
            if not num.isdigit(): continue
            latest = num
            break  # 取最上面一行
    if latest is None: return None
    return latest[-5:].rjust(5, "0")

def find_max_position(five_digits):
    digits = [int(c) for c in five_digits]
    max_val = max(digits)
    for i, d in enumerate(digits):
        if d == max_val: return i, max_val
    return 0, digits[0]

class App:
    def __init__(self, root):
        self.root = root
        root.title("五位数最大位识别器")
        root.geometry("780x640")
        self.file_path = tk.StringVar(value="")
        self.latest_var = tk.StringVar(value="尚未读取")
        self.pos_var = tk.StringVar(value="-")
        self.num_var = tk.StringVar(value="-")
        self.auto_var = tk.BooleanVar(value=False)
        self.interval_var = tk.IntVar(value=1000)
        self._last_five = None
        self._after_id = None
        self._build_ui()
        self._schedule()

    def _build_ui(self):
        pad = {"padx": 8, "pady": 4}
        frm = tk.LabelFrame(self.root, text="文档")
        frm.pack(fill="x", **pad)
        tk.Entry(frm, textvariable=self.file_path, width=70).pack(side="left", padx=6, pady=6)
        tk.Button(frm, text="选择文件", command=self.choose_file).pack(side="left", padx=4)
        tk.Button(frm, text="立即刷新", command=self.refresh).pack(side="left", padx=4)

        st = tk.LabelFrame(self.root, text="状态")
        st.pack(fill="x", **pad)
        tk.Label(st, text="最新五位数：").grid(row=0, column=0, sticky="e")
        tk.Label(st, textvariable=self.latest_var, fg="blue").grid(row=0, column=1, sticky="w")
        tk.Label(st, text="最大位：").grid(row=0, column=2, sticky="e")
        tk.Label(st, textvariable=self.pos_var, fg="red").grid(row=0, column=3, sticky="w")
        tk.Label(st, text="最大数字：").grid(row=0, column=4, sticky="e")
        tk.Label(st, textvariable=self.num_var, fg="red").grid(row=0, column=5, sticky="w")

        au = tk.Frame(self.root); au.pack(fill="x", **pad)
        tk.Checkbutton(au, text="自动监控文件变化", variable=self.auto_var).pack(side="left")
        tk.Label(au, text="间隔(ms)：").pack(side="left", padx=(12, 0))
        tk.Entry(au, textvariable=self.interval_var, width=8).pack(side="left")

        ed = tk.LabelFrame(self.root, text="五个位置的预设文本与显示内容")
        ed.pack(fill="both", expand=True, **pad)
        self.editors, self.displays = [], []
        for i, name in enumerate(POS_NAMES):
            row = tk.Frame(ed); row.pack(fill="x", padx=6, pady=4)
            tk.Label(row, text=name, width=6, anchor="e").pack(side="left")
            txt = tk.Text(row, height=2, width=38); txt.pack(side="left", padx=6)
            tk.Label(row, text="→", width=2).pack(side="left")
            disp = tk.Text(row, height=2, width=38, bg="#fffbe6")
            disp.pack(side="left", padx=6)
            disp.config(state="disabled")
            self.editors.append(txt); self.displays.append(disp)

    def choose_file(self):
        p = filedialog.askopenfilename(title="选择文档", filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")])
        if p:
            self.file_path.set(p); self.refresh()

    def refresh(self):
        path = self.file_path.get().strip()
        if not path or not os.path.isfile(path):
            self.latest_var.set("文件不存在"); return
        try:
            five = extract_latest_five_digits(path)
        except Exception as e:
            messagebox.showerror("读取失败", str(e)); return
        if five is None:
            self.latest_var.set("未找到有效五位数"); return
        self.latest_var.set(five)
        if five == self._last_five: return
        self._last_five = five
        idx, max_val = find_max_position(five)
        self.pos_var.set(POS_NAMES[idx]); self.num_var.set(str(max_val))
        for i, d in enumerate(self.displays):
            d.config(state="normal"); d.delete("1.0", "end")
            if i == idx:
                content = self.editors[i].get("1.0", "end").strip()
                d.insert("1.0", content or "（该位置未填预设文本）")
                d.config(bg="#e8f7e8")
            else:
                d.insert("1.0", "-"); d.config(bg="#fffbe6")
            d.config(state="disabled")

    def _schedule(self):
        if self.auto_var.get():
            try: interval = max(200, int(self.interval_var.get()))
            except Exception: interval = 1000
            self.refresh()
            self._after_id = self.root.after(interval, self._schedule)
        else:
            if self._after_id is not None:
                self.root.after_cancel(self._after_id); self._after_id = None
            self.root.after(300, self._schedule)

if __name__ == "__main__":
    root = tk.Tk(); app = App(root); root.mainloop()