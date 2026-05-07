import tkinter as tk
from tkinter import messagebox, ttk
import pandas as pd
import joblib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from PIL import Image, ImageTk, ImageEnhance
import os, csv, math

# ─────────────────────────────────────────
#  LOAD MODEL & DATA
# ─────────────────────────────────────────
model = joblib.load("model.pkl")
data  = pd.read_csv("battery_data.csv")
REPLACEMENT_THRESHOLD = 60

# ─────────────────────────────────────────
#  HISTORY FILE
# ─────────────────────────────────────────
history_file = "prediction_history.csv"
if not os.path.exists(history_file):
    with open(history_file, "w", newline="") as f:
        csv.writer(f).writerow(
            ["Cycle","Voltage","Current","Temperature","Capacity","SOH","Condition","RUL"]
        )

# ─────────────────────────────────────────
#  SINGLE THEME  –  white / light-green / dark-green
# ─────────────────────────────────────────
C = {
    "bg"          : "#ffffff",       # pure white
    "panel"       : "#f0faf0",       # near-white with green tint
    "panel2"      : "#e8f5e9",       # slightly deeper for contrast
    "border"      : "#81c784",       # light green border
    "accent"      : "#2e7d32",       # dark green  – primary text/icons
    "accent_lt"   : "#43a047",       # mid green
    "subtext"     : "#66bb6a",       # light green – secondary text
    "entry_bg"    : "#ffffff",
    "entry_fg"    : "#1b5e20",       # dark green text in entries
    "entry_hl"    : "#43a047",
    "good"        : "#2e7d32",       # dark green  – Excellent/Good
    "warn"        : "#e65100",       # orange      – Weak
    "bad"         : "#b71c1c",       # red         – Replace
    "btn_bg"      : "#2e7d32",       # dark green button
    "btn_fg"      : "#ffffff",       # white text on button
    "btn_sec_bg"  : "#c8e6c9",       # light green secondary button
    "btn_sec_fg"  : "#1b5e20",
    "btn_clr_bg"  : "#ffebee",       # soft red tint for clear
    "btn_clr_fg"  : "#b71c1c",
    "gauge_track" : "#c8e6c9",       # light green arc track
    "rul_track"   : "#c8e6c9",
    "needle"      : "#1b5e20",
    "chart_bg"    : "#f9fff9",
    "chart_line"  : "#2e7d32",
    "chart_dot"   : "#e65100",
}

# ═══════════════════════════════════════════
#  SPLASH SCREEN
# ═══════════════════════════════════════════
splash = tk.Tk()
splash.title("VOLT")
splash.overrideredirect(True)
splash.configure(bg="#ffffff")

SW, SH = splash.winfo_screenwidth(), splash.winfo_screenheight()
W, H   = 540, 340
splash.geometry(f"{W}x{H}+{(SW-W)//2}+{(SH-H)//2}")

sc = tk.Canvas(splash, width=W, height=H, bg="#ffffff", highlightthickness=0)
sc.pack(fill="both", expand=True)

# subtle grid
for i in range(0, W, 36):
    sc.create_line(i, 0, i, H, fill="#e8f5e9", width=1)
for j in range(0, H, 36):
    sc.create_line(0, j, W, j, fill="#e8f5e9", width=1)

# border
sc.create_rectangle(3, 3, W-3, H-3, outline="#81c784", width=2)
sc.create_rectangle(7, 7, W-7, H-7, outline="#c8e6c9", width=1)

# logo – animates dark-green → light-green
LOGO_STEPS = [
    "#e8f5e9","#c8e6c9","#a5d6a7","#81c784",
    "#66bb6a","#4caf50","#43a047","#388e3c","#2e7d32","#1b5e20",
]
logo_id = sc.create_text(W//2, 100, text="⚡  V O L T",
                         font=("Courier New", 40, "bold"),
                         fill=LOGO_STEPS[0], anchor="center")
sub_id  = sc.create_text(W//2, 155,
                         text="Voltage Observation & Life-cycle Tracker",
                         font=("Courier New", 10),
                         fill="#ffffff", anchor="center")
ver_id  = sc.create_text(W//2, 176, text="v3.0  •  Battery Health Predictor",
                         font=("Courier New", 8),
                         fill="#ffffff", anchor="center")

# progress bar
sc.create_rectangle(70, 218, W-70, 242, fill="#e8f5e9", outline="#81c784", width=1)
bar_id  = sc.create_rectangle(70, 218, 70, 242, fill="#2e7d32", outline="")
pct_id  = sc.create_text(W//2, 230, text="0 %",
                         font=("Courier New", 9, "bold"),
                         fill="#1b5e20", anchor="center")
msg_id  = sc.create_text(W//2, 263, text="Initialising…",
                         font=("Courier New", 9), fill="#66bb6a", anchor="center")

STEPS = [
    (12,  "Loading ML model…"),
    (28,  "Reading battery dataset…"),
    (48,  "Preparing interface…"),
    (65,  "Building charts…"),
    (82,  "Applying theme…"),
    (95,  "Almost ready…"),
    (100, "Launching VOLT  ⚡"),
]

def _animate_logo(i=0):
    if i < len(LOGO_STEPS):
        sc.itemconfig(logo_id, fill=LOGO_STEPS[i])
        if i > 3:
            sc.itemconfig(sub_id,  fill=LOGO_STEPS[max(0, i-3)])
        if i > 5:
            sc.itemconfig(ver_id,  fill=LOGO_STEPS[max(0, i-5)])
        splash.after(55, _animate_logo, i+1)

def _animate_bar(i=0):
    if i >= len(STEPS):
        splash.after(280, _open_main)
        return
    pct, msg = STEPS[i]
    bx = 70 + int((W-140) * pct / 100)
    sc.coords(bar_id, 70, 218, bx, 242)
    sc.itemconfig(pct_id, text=f"{pct} %")
    sc.itemconfig(msg_id, text=msg)
    splash.after(310, _animate_bar, i+1)

_animate_logo()
splash.after(80, _animate_bar)

# ═══════════════════════════════════════════
#  TOOLTIP
# ═══════════════════════════════════════════
class Tooltip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text   = text
        self.tip    = None
        widget.bind("<Enter>",    self._show)
        widget.bind("<Leave>",    self._hide)
        widget.bind("<FocusOut>", self._hide)

    def _show(self, event=None):
        if self.tip:
            return
        x = self.widget.winfo_rootx() + 10
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        self.tip.configure(bg=C["border"])
        tk.Label(self.tip,
                 text=self.text,
                 font=("Courier New", 9),
                 bg=C["panel2"],
                 fg=C["accent"],
                 relief="solid", bd=1,
                 padx=10, pady=6,
                 wraplength=280,
                 justify="left").pack()

    def _hide(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None

TOOLTIPS = {
    "cycle"   : "Cycle Count\n\nNumber of full charge–discharge cycles\nthe battery has completed.\n✦ Healthy: 0 – 500\n✦ High wear: > 800",
    "voltage" : "Voltage (V)\n\nTerminal voltage during measurement.\n✦ Full charge ≈ 4.2 V\n✦ Cutoff ≈ 2.5 V\n✦ Valid range: 0.1 – 5.0 V",
    "current" : "Current (A)\n\nDischarge / charge current at measurement.\n✦ Typical: 0.5 – 3.0 A\n✦ Must be ≥ 0",
    "temp"    : "Temperature (°C)\n\nBattery cell temperature.\n✦ Optimal: 20 – 35 °C\n✦ High heat accelerates ageing\n✦ Valid: 0 – 100 °C",
    "capacity": "Capacity (Ah)\n\nRemaining energy the battery can store.\n✦ New battery ≈ 2.5 Ah\n✦ Must be > 0",
}

# ═══════════════════════════════════════════
#  GLOBALS & VIEW MANAGER
# ═══════════════════════════════════════════
root = None
entry_widgets   = []
_tooltips       = []
entry_cycle     = entry_voltage = entry_current = None
entry_temp      = entry_capacity = None
predict_btn     = history_btn = clear_btn = None
status_var      = detail_var = None
status_lbl      = detail_lbl = None
gauge_canvas    = rul_canvas = None
fig = ax = chart_canvas = None

INPUT_WIDGETS = []
OUTPUT_WIDGETS = []

def show_inputs():
    """Hides output charts/gauges and reveals the input fields."""
    for w, pos in OUTPUT_WIDGETS:
        w.place_forget()
    for w, pos in INPUT_WIDGETS:
        w.place(**pos)
    if entry_cycle:
        entry_cycle.focus()

def show_outputs():
    """Hides input fields and reveals the gauges, charts, and history."""
    for w, pos in INPUT_WIDGETS:
        w.place_forget()
    for w, pos in OUTPUT_WIDGETS:
        w.place(**pos)

# ═══════════════════════════════════════════
#  LAUNCH MAIN
# ═══════════════════════════════════════════
def _open_main():
    splash.destroy()
    _build_main()

def _build_main():
    global root, entry_widgets, _tooltips
    global entry_cycle, entry_voltage, entry_current, entry_temp, entry_capacity
    global predict_btn, history_btn, clear_btn
    global status_var, status_lbl, detail_var, detail_lbl
    global gauge_canvas, rul_canvas, fig, ax, chart_canvas

    _tooltips = []
    INPUT_WIDGETS.clear()
    OUTPUT_WIDGETS.clear()

    root = tk.Tk()
    root.title("⚡ VOLT – Battery Health Predictor")
    root.geometry("1100x680")
    root.resizable(False, False)
    root.configure(bg=C["bg"])

    # background image (very faint so white theme stays clean)
    try:
        bimg = Image.open("battery_bg.png").resize((1100, 680))
        bimg = ImageEnhance.Brightness(bimg).enhance(0.06)
        bph  = ImageTk.PhotoImage(bimg)
        blbl = tk.Label(root, image=bph, bd=0)
        blbl.image = bph
        blbl.place(x=0, y=0, relwidth=1, relheight=1)
    except Exception:
        pass

    # ── helper: rounded panel ────────────────
    def panel(x, y, w, h, r=14, fill=None, border=None):
        fill   = fill   or C["panel"]
        border = border or C["border"]
        cv = tk.Canvas(root, width=w, height=h,
                       bg=C["bg"], highlightthickness=0)
        # Note: Intentionally omitting cv.place() here so we can manage it dynamically.
        pts = [r,0, w-r,0, w,0, w,r, w,h-r, w,h,
               w-r,h, r,h, 0,h, 0,h-r, 0,r, 0,0]
        cv.create_polygon(pts, smooth=True,
                          fill=fill, outline=border, width=1)
        return cv

    # ── HEADER (Always Visible) ──────────────
    hdr = panel(20, 10, 1060, 70, fill=C["panel2"], border=C["border"])
    hdr.place(x=20, y=10)
    hdr.create_text(530, 16, text="⚡  V O L T",
                    font=("Courier New", 20, "bold"),
                    fill=C["accent"], anchor="n")
    hdr.create_text(530, 48, text="Voltage Observation & Life-cycle Tracker",
                    font=("Courier New", 10),
                    fill=C["subtext"], anchor="n")

    # ═══════════════════════════════════════════
    #  SCREEN 1: INPUTS (Centered)
    # ═══════════════════════════════════════════
    left = panel(350, 94, 400, 572)
    INPUT_WIDGETS.append((left, {"x": 350, "y": 94}))
    left.create_text(200, 22, text="BATTERY PARAMETERS",
                     font=("Courier New", 11, "bold"),
                     fill=C["accent"], anchor="n")

    FIELDS = [
        ("Cycle Count",      "cycles", "0 – 5000",  "cycle"),
        ("Voltage (V)",      "V",      "0.1 – 5.0", "voltage"),
        ("Current (A)",      "A",      "≥ 0",       "current"),
        ("Temperature (°C)", "°C",     "0 – 100",   "temp"),
        ("Capacity (Ah)",    "Ah",     "≥ 0",       "capacity"),
    ]
    entry_widgets = []
    for i, (lbl, unit, hint, tip_key) in enumerate(FIELDS):
        yb = 52 + i * 94
        left.create_text(18, yb, text=lbl,
                         font=("Courier New", 10, "bold"),
                         fill=C["accent"], anchor="w")
        left.create_text(382, yb, text=unit,
                         font=("Courier New", 9),
                         fill=C["subtext"], anchor="e")
        left.create_text(18, yb+17, text=hint,
                         font=("Courier New", 8),
                         fill=C["subtext"], anchor="w")

        e = tk.Entry(root,
                     font=("Courier New", 13),
                     bg=C["entry_bg"], fg=C["entry_fg"],
                     insertbackground=C["accent"],
                     relief="flat", bd=0,
                     highlightthickness=1,
                     highlightbackground=C["border"],
                     highlightcolor=C["entry_hl"])
        
        INPUT_WIDGETS.append((e, {"x": 366, "y": 94+yb+30, "width": 368, "height": 36}))
        entry_widgets.append(e)
        _tooltips.append(Tooltip(e, TOOLTIPS[tip_key]))

    (entry_cycle, entry_voltage, entry_current, entry_temp, entry_capacity) = entry_widgets

    predict_btn = tk.Button(root, text="⚡  PREDICT",
                            command=_predict,
                            bg=C["btn_bg"], fg=C["btn_fg"],
                            font=("Courier New", 13, "bold"),
                            relief="flat", cursor="hand2",
                            activebackground=C["accent_lt"],
                            activeforeground=C["btn_fg"])
    INPUT_WIDGETS.append((predict_btn, {"x": 410, "y": 600, "width": 280, "height": 44}))


    # ═══════════════════════════════════════════
    #  SCREEN 2: OUTPUTS (Centered Side-By-Side)
    # ═══════════════════════════════════════════
    
    # ── MIDDLE (Health Gauge) ──────────────────
    mid_panel_cv = panel(217, 94, 310, 572)
    OUTPUT_WIDGETS.append((mid_panel_cv, {"x": 217, "y": 94}))

    mid_lbl = tk.Canvas(root, width=310, height=20, bg=C["panel"], highlightthickness=0)
    OUTPUT_WIDGETS.append((mid_lbl, {"x": 217, "y": 106}))
    mid_lbl.create_text(155, 10, text="HEALTH GAUGE",
                        font=("Courier New", 11, "bold"),
                        fill=C["accent"], anchor="center")

    gauge_canvas = tk.Canvas(root, width=250, height=220, bg=C["panel"], highlightthickness=0)
    OUTPUT_WIDGETS.append((gauge_canvas, {"x": 247, "y": 130}))
    _draw_gauge()

    status_var = tk.StringVar(value="Awaiting input…")
    status_lbl = tk.Label(root, textvariable=status_var,
                          font=("Courier New", 13, "bold"),
                          fg=C["subtext"], bg=C["panel"],
                          wraplength=270, justify="center")
    OUTPUT_WIDGETS.append((status_lbl, {"x": 232, "y": 362, "width": 280}))

    detail_var = tk.StringVar(value="")
    detail_lbl = tk.Label(root, textvariable=detail_var,
                          font=("Courier New", 10),
                          fg=C["subtext"], bg=C["panel"],
                          justify="center")
    OUTPUT_WIDGETS.append((detail_lbl, {"x": 232, "y": 402, "width": 280}))

    rul_canvas = tk.Canvas(root, width=270, height=28, bg=C["panel"], highlightthickness=0)
    OUTPUT_WIDGETS.append((rul_canvas, {"x": 232, "y": 442}))
    _draw_rul()

    new_pred_btn = tk.Button(root, text="⬅  NEW PREDICTION",
                             command=show_inputs,
                             bg=C["btn_bg"], fg=C["btn_fg"],
                             font=("Courier New", 13, "bold"),
                             relief="flat", cursor="hand2",
                             activebackground=C["accent_lt"],
                             activeforeground=C["btn_fg"])
    OUTPUT_WIDGETS.append((new_pred_btn, {"x": 232, "y": 508, "width": 280, "height": 44}))

    history_btn = tk.Button(root, text="📊  History",
                            command=_show_history,
                            bg=C["btn_sec_bg"], fg=C["btn_sec_fg"],
                            font=("Courier New", 10, "bold"),
                            relief="flat", cursor="hand2")
    OUTPUT_WIDGETS.append((history_btn, {"x": 232, "y": 560, "width": 134, "height": 34}))

    clear_btn = tk.Button(root, text="🗑  Clear",
                          command=_clear,
                          bg=C["btn_clr_bg"], fg=C["btn_clr_fg"],
                          font=("Courier New", 10, "bold"),
                          relief="flat", cursor="hand2")
    OUTPUT_WIDGETS.append((clear_btn, {"x": 378, "y": 560, "width": 134, "height": 34}))

    # ── RIGHT (Chart) ────────────────────────
    right_panel_cv = panel(557, 94, 326, 572)
    OUTPUT_WIDGETS.append((right_panel_cv, {"x": 557, "y": 94}))

    right_lbl = tk.Canvas(root, width=326, height=20, bg=C["panel"], highlightthickness=0)
    OUTPUT_WIDGETS.append((right_lbl, {"x": 557, "y": 106}))
    right_lbl.create_text(163, 10, text="DEGRADATION CHART",
                          font=("Courier New", 11, "bold"),
                          fill=C["accent"], anchor="center")

    fig = Figure(figsize=(3.1, 4.9), dpi=88)
    fig.patch.set_facecolor(C["panel"])
    ax  = fig.add_subplot(111)
    chart_canvas = FigureCanvasTkAgg(fig, master=root)
    OUTPUT_WIDGETS.append((chart_canvas.get_tk_widget(), {"x": 565, "y": 130, "width": 306, "height": 430}))
    _refresh_chart()

    # ── Status Bar (Always Visible) ───────────
    status_bar = tk.Label(root,
                          text="VOLT v3.0  •  Random Forest Model Loaded  •  Ready",
                          font=("Courier New", 8),
                          fg=C["subtext"], bg=C["panel2"])
    status_bar.place(x=0, y=660, width=1100, height=20)

    # Enter-key Navigation
    for i, e in enumerate(entry_widgets[:-1]):
        nxt = entry_widgets[i+1]
        e.bind("<Return>", lambda ev, n=nxt: n.focus())
    entry_capacity.bind("<Return>", _predict)

    # Initialize by showing inputs screen exclusively
    show_inputs()

    root.mainloop()

# ═══════════════════════════════════════════
#  DRAW HELPERS
# ═══════════════════════════════════════════
def _draw_gauge(soh=None):
    gauge_canvas.delete("all")
    gauge_canvas.configure(bg=C["panel"])
    cx, cy, r = 125, 140, 100

    # track
    gauge_canvas.create_arc(cx-r, cy-r, cx+r, cy+r,
                            start=0, extent=180,
                            style="arc", outline=C["gauge_track"], width=14)
    if soh is not None:
        ext = min(soh / 100, 1.0) * 180
        col = C["good"] if soh > 70 else (C["warn"] if soh > 60 else C["bad"])
        # value arc
        gauge_canvas.create_arc(cx-r, cy-r, cx+r, cy+r,
                                start=180, extent=-ext,
                                style="arc", outline=col, width=14)
        # needle
        ang = math.radians(180 - ext)
        nx  = cx + (r-8) * math.cos(ang)
        ny  = cy - (r-8) * math.sin(ang)
        gauge_canvas.create_line(cx, cy, nx, ny,
                                 fill=C["needle"], width=3)
        gauge_canvas.create_oval(cx-6, cy-6, cx+6, cy+6,
                                 fill=C["needle"], outline="")
        gauge_canvas.create_text(cx, cy-28, text=f"{soh:.1f}%",
                                 font=("Courier New", 22, "bold"),
                                 fill=col, anchor="s")
    else:
        gauge_canvas.create_text(cx, cy-28, text="—",
                                 font=("Courier New", 22, "bold"),
                                 fill=C["subtext"], anchor="s")

    gauge_canvas.create_text(cx, 155, text="State of Health",
                             font=("Courier New", 9), fill=C["subtext"])

def _draw_rul(rul=None, max_rul=1000):
    rul_canvas.delete("all")
    rul_canvas.configure(bg=C["panel"])
    w, h = 270, 22
    rul_canvas.create_rectangle(0, 4, w, h, fill=C["rul_track"], outline="")
    if rul is not None:
        ratio = min(rul / max_rul, 1.0)
        col   = C["good"] if ratio > 0.4 else (C["warn"] if ratio > 0.15 else C["bad"])
        rul_canvas.create_rectangle(0, 4, int(w*ratio), h, fill=col, outline="")
        rul_canvas.create_text(w//2, h//2+2,
                               text=f"RUL : {rul} cycles",
                               font=("Courier New", 9, "bold"),
                               fill="#ffffff")
    else:
        rul_canvas.create_text(w//2, h//2+2, text="RUL : —",
                               font=("Courier New", 9), fill=C["subtext"])

def _refresh_chart(cycle=None, soh=None):
    ax.clear()
    ax.set_facecolor(C["chart_bg"])
    fig.patch.set_facecolor(C["panel"])
    ax.tick_params(colors=C["subtext"], labelsize=7)
    for sp in ax.spines.values():
        sp.set_edgecolor(C["border"])
    ax.set_xlabel("Cycle Count", color=C["subtext"], fontsize=8)
    ax.set_ylabel("SOH (%)",     color=C["subtext"], fontsize=8)
    ax.grid(True, color=C["border"], linewidth=0.5, alpha=0.6)
    ax.plot(data["cycle_count"], data["SOH"],
            color=C["chart_line"], linewidth=1.8, label="Degradation")
    ax.axhline(y=REPLACEMENT_THRESHOLD, color=C["bad"],
               linestyle="--", linewidth=1, label="Replace threshold")
    if cycle is not None:
        ax.scatter(cycle, soh, color=C["chart_dot"],
                   s=80, zorder=5, label="Current")
    ax.legend(fontsize=7,
              facecolor=C["panel"],
              edgecolor=C["border"],
              labelcolor=C["accent"])
    chart_canvas.draw()

# ═══════════════════════════════════════════
#  ACTIONS
# ═══════════════════════════════════════════
def _predict(event=None):
    try:
        cycle    = float(entry_cycle.get())
        voltage  = float(entry_voltage.get())
        current  = float(entry_current.get())
        temp     = float(entry_temp.get())
        capacity = float(entry_capacity.get())
    except ValueError:
        messagebox.showerror("Input Error",
                             "Please enter valid numeric values in all fields.")
        return

    checks = [
        (cycle < 0,               "Cycle count must be ≥ 0"),
        (not (0 < voltage <= 5),  "Voltage must be between 0 and 5 V"),
        (current < 0,             "Current must be ≥ 0 A"),
        (not (0 <= temp <= 100),  "Temperature must be 0 – 100 °C"),
        (capacity <= 0,           "Capacity must be > 0 Ah"),
    ]
    for fail, msg in checks:
        if fail:
            messagebox.showerror("Validation Error", msg)
            return

    inp = pd.DataFrame([[cycle, voltage, current, temp, capacity]],
                       columns=["cycle_count","voltage","current",
                                "temperature","capacity"])
    soh = model.predict(inp)[0]

    if   soh > 85: condition, col = "✅  Excellent",       C["good"]
    elif soh > 70: condition, col = "🟢  Good",            C["accent_lt"]
    elif soh > 60: condition, col = "⚠️  Weak",            C["warn"]
    else:          condition, col = "🔴  Replace Battery", C["bad"]

    rul = 0 if soh <= REPLACEMENT_THRESHOLD else int((soh - REPLACEMENT_THRESHOLD) / 0.04)

    _draw_gauge(soh)
    status_var.set(condition)
    status_lbl.config(fg=col, bg=C["panel"])
    detail_var.set(f"SOH : {soh:.2f}%     RUL : {rul} cycles")
    detail_lbl.config(fg=C["subtext"], bg=C["panel"])
    _draw_rul(rul)
    _refresh_chart(cycle, soh)

    with open(history_file, "a", newline="") as f:
        csv.writer(f).writerow(
            [cycle, voltage, current, temp, capacity,
             round(soh, 2), condition.split()[-1], rul])

    # Add visually smooth transition: briefly flash predict button color, then swap frames
    predict_btn.config(bg=col, fg="#ffffff")
    
    def _transition():
        predict_btn.config(bg=C["btn_bg"], fg=C["btn_fg"])
        show_outputs()

    root.after(700, _transition)

def _clear():
    for e in entry_widgets:
        e.delete(0, tk.END)
    status_var.set("Awaiting input…")
    status_lbl.config(fg=C["subtext"])
    detail_var.set("")
    _draw_gauge()
    _draw_rul()
    _refresh_chart()
    show_inputs()  # Also redirects back to inputs if cleared from outputs

def _show_history():
    hw = tk.Toplevel(root)
    hw.title("Prediction History")
    hw.geometry("830x460")
    hw.configure(bg=C["bg"])
    hw.resizable(True, True)

    tk.Label(hw, text="PREDICTION HISTORY",
             font=("Courier New", 13, "bold"),
             fg=C["accent"], bg=C["bg"]).pack(pady=(14, 6))

    style = ttk.Style()
    style.theme_use("default")
    style.configure("H.Treeview",
                    background=C["panel"],
                    foreground=C["accent"],
                    fieldbackground=C["panel"],
                    rowheight=26,
                    font=("Courier New", 9))
    style.configure("H.Treeview.Heading",
                    background=C["panel2"],
                    foreground=C["accent"],
                    font=("Courier New", 9, "bold"))
    style.map("H.Treeview",
              background=[("selected", C["border"])],
              foreground=[("selected", C["accent"])])

    cols = ("Cycle","Voltage","Current","Temp","Capacity","SOH","Condition","RUL")
    tree = ttk.Treeview(hw, columns=cols, show="headings", style="H.Treeview")
    for col, w in zip(cols, [70,70,70,60,80,70,120,70]):
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=w)

    sb = ttk.Scrollbar(hw, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True, padx=(12,0), pady=(0,10))
    sb.pack(side="left", fill="y", pady=(0,10))

    tree.tag_configure("Excellent", foreground=C["good"])
    tree.tag_configure("Good",      foreground=C["accent_lt"])
    tree.tag_configure("Weak",      foreground=C["warn"])
    tree.tag_configure("Replace",   foreground=C["bad"])

    with open(history_file, "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            cond = row[6] if len(row) > 6 else ""
            tag  = cond.split()[0] if cond else ""
            tree.insert("", tk.END, values=row, tags=(tag,))

    def _del_sel():
        sel = tree.selection()
        if not sel:
            return
        remove = [str(tree.item(s)["values"][0]) for s in sel]
        with open(history_file, "r") as f:
            hdr = next(csv.reader(f))
        with open(history_file, "r") as f:
            r = csv.reader(f); next(r)
            kept = [row for row in r if row[0] not in remove]
        with open(history_file, "w", newline="") as f:
            w = csv.writer(f); w.writerow(hdr); w.writerows(kept)
        for s in sel:
            tree.delete(s)

    tk.Button(hw, text="🗑  Delete Selected",
              command=_del_sel,
              bg=C["btn_clr_bg"], fg=C["btn_clr_fg"],
              font=("Courier New", 10, "bold"),
              relief="flat", cursor="hand2").pack(pady=8)

# ═══════════════════════════════════════════
#  RUN
# ═══════════════════════════════════════════
splash.mainloop()
