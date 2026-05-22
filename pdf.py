import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, PageBreak, HRFlowable, Image,
                                 KeepTogether)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus.flowables import Flowable

# ─────────────────────────────────────────────
# OUTPUT PATH
# ─────────────────────────────────────────────
OUT = "/home/ubuntu/BSc_Physics_Practicals.pdf"
IMG_DIR = "/root/imgs"
os.makedirs(IMG_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# COLOUR PALETTE
# ─────────────────────────────────────────────
DARK_BLUE   = colors.HexColor("#1a237e")
MID_BLUE    = colors.HexColor("#283593")
LIGHT_BLUE  = colors.HexColor("#e8eaf6")
ACCENT      = colors.HexColor("#c62828")
GOLD        = colors.HexColor("#f9a825")
LIGHT_GREY  = colors.HexColor("#f5f5f5")
TABLE_HEADER= colors.HexColor("#283593")
TABLE_ROW1  = colors.HexColor("#ffffff")
TABLE_ROW2  = colors.HexColor("#e8eaf6")
GREEN_DARK  = colors.HexColor("#1b5e20")
ORANGE      = colors.HexColor("#e65100")

# ─────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────
styles = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

cover_title  = S("CoverTitle",  fontSize=26, fontName="Helvetica-Bold",
                 textColor=colors.white,       alignment=TA_CENTER, spaceAfter=8)
cover_sub    = S("CoverSub",    fontSize=14, fontName="Helvetica",
                 textColor=colors.HexColor("#bbdefb"), alignment=TA_CENTER, spaceAfter=4)
cover_info   = S("CoverInfo",   fontSize=11, fontName="Helvetica",
                 textColor=colors.HexColor("#e3f2fd"), alignment=TA_CENTER, spaceAfter=3)

exp_number   = S("ExpNumber",   fontSize=11, fontName="Helvetica-Bold",
                 textColor=colors.white,       alignment=TA_CENTER)
exp_title_s  = S("ExpTitle",    fontSize=14, fontName="Helvetica-Bold",
                 textColor=colors.white,       alignment=TA_CENTER, spaceAfter=2)

section_head = S("SecHead",     fontSize=11, fontName="Helvetica-Bold",
                 textColor=colors.white,       leftIndent=0, spaceAfter=2, spaceBefore=6)
body_text    = S("Body",        fontSize=10,  fontName="Helvetica",
                 textColor=colors.HexColor("#212121"),
                 leading=15,   leftIndent=10, spaceAfter=4, alignment=TA_JUSTIFY)
formula_text = S("Formula",     fontSize=11, fontName="Helvetica-Bold",
                 textColor=DARK_BLUE, leftIndent=20, spaceAfter=4, spaceBefore=2)
bullet_text  = S("Bullet",      fontSize=10,  fontName="Helvetica",
                 textColor=colors.HexColor("#212121"),
                 leading=15,   leftIndent=20, spaceAfter=3)
result_text  = S("Result",      fontSize=11, fontName="Helvetica-Bold",
                 textColor=GREEN_DARK,  leftIndent=10, spaceAfter=4, spaceBefore=4,
                 borderPad=6, backColor=colors.HexColor("#e8f5e9"), borderRadius=4)
error_text   = S("Error",       fontSize=10,  fontName="Helvetica",
                 textColor=ACCENT,     leftIndent=10, spaceAfter=3)
table_hdr    = S("TblHdr",      fontSize=9,  fontName="Helvetica-Bold",
                 textColor=colors.white, alignment=TA_CENTER)
table_cell   = S("TblCell",     fontSize=9,  fontName="Helvetica",
                 textColor=colors.HexColor("#212121"), alignment=TA_CENTER)

# ─────────────────────────────────────────────
# HELPER FLOWABLES
# ─────────────────────────────────────────────
class ColorBox(Flowable):
    def __init__(self, w, h, fill, radius=4):
        self.w, self.h, self.fill, self.radius = w, h, fill, radius
    def draw(self):
        self.canv.setFillColor(self.fill)
        self.canv.roundRect(0, 0, self.w, self.h, self.radius, fill=1, stroke=0)
    def wrap(self, *args): return self.w, self.h

def section_label(text, color=DARK_BLUE):
    """Returns a colored section label paragraph."""
    bg = color
    style = ParagraphStyle("sl", fontSize=10, fontName="Helvetica-Bold",
                           textColor=colors.white, backColor=bg,
                           borderPad=4, leftIndent=0, spaceAfter=3, spaceBefore=5,
                           leading=14)
    return Paragraph(f"&nbsp;&nbsp;{text}&nbsp;&nbsp;", style)

def exp_header(num, title):
    data = [[Paragraph(f"Experiment {num}", exp_number),
             Paragraph(title, exp_title_s)]]
    t = Table(data, colWidths=[3*cm, 14*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), ACCENT),
        ('BACKGROUND', (1,0), (1,0), DARK_BLUE),
        ('ALIGN',      (0,0), (-1,-1), 'CENTER'),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
    ]))
    return t

def make_table(headers, rows, col_widths=None):
    header_row = [Paragraph(h, table_hdr) for h in headers]
    data = [header_row]
    for i, row in enumerate(rows):
        bg = TABLE_ROW1 if i % 2 == 0 else TABLE_ROW2
        data.append([Paragraph(str(c), table_cell) for c in row])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ('BACKGROUND', (0,0), (-1,0), TABLE_HEADER),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#9e9e9e")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]
    for i in range(1, len(data)):
        bg = TABLE_ROW1 if (i-1) % 2 == 0 else TABLE_ROW2
        style.append(('BACKGROUND', (0,i), (-1,i), bg))
    t.setStyle(TableStyle(style))
    return t

def bp(text):
    return Paragraph(f"&#8226;&nbsp; {text}", bullet_text)

def body(text):
    return Paragraph(text, body_text)

def formula(text):
    return Paragraph(text, formula_text)

def hr():
    return HRFlowable(width="100%", thickness=1, color=colors.HexColor("#9e9e9e"), spaceAfter=4)

def sp(h=6):
    return Spacer(1, h)

# ─────────────────────────────────────────────
# GRAPH GENERATORS
# ─────────────────────────────────────────────
def save_fig(name):
    path = f"{IMG_DIR}/{name}.png"
    plt.savefig(path, dpi=130, bbox_inches='tight', facecolor='white')
    plt.close()
    return path

def graph_lees_cooling():
    t = np.linspace(0, 6, 200)
    # T2_steady = 50°C; heats to 60, cools through 50 to 40
    T = 60 * np.exp(-0.28 * t) + 30
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t, T, color='#c62828', lw=2.2, label='Cooling curve')
    ax.axhline(50, color='#1a237e', lw=1.4, ls='--', label='Steady state T₂ = 50°C')
    ax.axvline(t[np.argmin(np.abs(T-50))], color='green', lw=1.2, ls=':', label='Point of tangent')
    ax.fill_between(t, T, alpha=0.08, color='#c62828')
    ax.set_xlabel('Time (min)', fontsize=11)
    ax.set_ylabel('Temperature (°C)', fontsize=11)
    ax.set_title("Lee's Disc: Cooling Curve of Brass Disc", fontsize=12, fontweight='bold')
    ax.legend(fontsize=9); ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return save_fig("lees_cooling")

def graph_pn_diode():
    fig, ax = plt.subplots(figsize=(8, 5))
    # Forward bias (Silicon): cut-in ~0.6V
    vf = np.linspace(0, 0.9, 300)
    I0, eta, VT = 1e-9, 1.8, 0.026
    iF = I0 * (np.exp(vf/(eta*VT)) - 1) * 1000  # mA
    # Reverse bias
    vr = np.linspace(0, -30, 200)
    iR = -I0 * 1e6 * np.ones_like(vr)  # ~µA level, shown in µA scale
    iR_plot = iR * 0.001  # convert nA → shown as small negative mA
    ax.plot(vf*1000, iF, color='#c62828', lw=2.5, label='Forward Bias')
    vr_mv = vr * 1000
    # reverse leakage ~0.01 mA
    iR_flat = -0.01 * np.ones_like(vr_mv)
    ax.plot(vr_mv, iR_flat, color='#1a237e', lw=2.5, label='Reverse Bias')
    # axes
    ax.axhline(0, color='black', lw=0.8)
    ax.axvline(0, color='black', lw=0.8)
    ax.annotate('Knee Voltage\n~0.6 V', xy=(600, 8), fontsize=9,
                color='green', arrowprops=dict(arrowstyle='->', color='green'),
                xytext=(300, 60))
    ax.annotate('Reverse\nLeakage (µA)', xy=(-15000, -0.01), fontsize=9,
                color='#1a237e', xytext=(-25000, -0.08),
                arrowprops=dict(arrowstyle='->', color='#1a237e'))
    ax.set_xlabel('Voltage V (mV)', fontsize=11)
    ax.set_ylabel('Current I (mA)', fontsize=11)
    ax.set_title('V-I Characteristics of PN Junction Diode', fontsize=12, fontweight='bold')
    ax.set_xlim(-30000, 900)
    ax.set_ylim(-0.15, 120)
    ax.legend(fontsize=9); ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return save_fig("pn_diode")

def graph_zener():
    fig, ax = plt.subplots(figsize=(8, 5))
    # Forward
    vf = np.linspace(0, 0.85, 300)
    I0, eta, VT = 1e-9, 1.8, 0.026
    iF = I0 * (np.exp(vf/(eta*VT)) - 1) * 1000
    # Reverse: breakdown at -5.6 V
    vr = np.linspace(0, -10, 400)
    VZ = -5.6
    iR = np.where(vr > VZ, -0.005 * np.ones_like(vr),
                  -5 * (vr - VZ)**2 - 0.005)
    ax.plot(vf, iF, color='#c62828', lw=2.5, label='Forward Bias')
    ax.plot(vr, iR, color='#1a237e', lw=2.5, label='Reverse Bias')
    ax.axhline(0, color='black', lw=0.8)
    ax.axvline(0, color='black', lw=0.8)
    ax.annotate('Zener Breakdown\nVz = 5.6 V', xy=(VZ, -8),
                xytext=(-8.5, -60), fontsize=9, color='#1a237e',
                arrowprops=dict(arrowstyle='->', color='#1a237e'))
    ax.annotate('Knee ≈ 0.6 V', xy=(0.62, 10), xytext=(0.3, 50),
                fontsize=9, color='#c62828',
                arrowprops=dict(arrowstyle='->', color='#c62828'))
    ax.set_xlabel('Voltage V (V)', fontsize=11)
    ax.set_ylabel('Current I (mA)', fontsize=11)
    ax.set_title('V-I Characteristics of Zener Diode (Vz = 5.6 V)', fontsize=12, fontweight='bold')
    ax.set_xlim(-11, 1.1); ax.set_ylim(-120, 120)
    ax.legend(fontsize=9); ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return save_fig("zener")

def graph_zener_regulation():
    fig, ax = plt.subplots(figsize=(7, 4))
    Vin = np.linspace(0, 15, 300)
    # Below Vz output = Vin; above Vz output clamps at Vz
    VZ = 5.6
    Vout = np.where(Vin < VZ, Vin, VZ)
    ax.plot(Vin, Vout, color='#1a237e', lw=2.5, label='V_out')
    ax.axvline(VZ, color='#c62828', lw=1.5, ls='--', label=f'Vz = {VZ} V')
    ax.fill_between(Vin[Vin >= VZ], Vout[Vin >= VZ], alpha=0.12, color='green', label='Regulated region')
    ax.set_xlabel('Input Voltage Vin (V)', fontsize=11)
    ax.set_ylabel('Output Voltage Vout (V)', fontsize=11)
    ax.set_title('Zener Diode as Voltage Regulator', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9); ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return save_fig("zener_reg")

def graph_bjt():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    # INPUT: VBE vs IB
    ax1 = axes[0]
    vbe = np.linspace(0, 0.75, 300)
    I0, eta, VT = 1e-14, 1, 0.026
    IB_0  = I0 * (np.exp(vbe/(eta*VT)) - 1) * 1e6  # µA, VCE=0
    IB_2  = I0 * 0.9 * (np.exp(vbe/(eta*VT)) - 1) * 1e6
    IB_5  = I0 * 0.85 * (np.exp(vbe/(eta*VT)) - 1) * 1e6
    ax1.plot(vbe*1000, IB_0, color='#c62828', lw=2, label='VCE = 0 V')
    ax1.plot(vbe*1000, IB_2, color='#1a237e', lw=2, label='VCE = 2 V')
    ax1.plot(vbe*1000, IB_5, color='#2e7d32', lw=2, label='VCE = 5 V')
    ax1.axhline(0, color='black', lw=0.6)
    ax1.set_xlabel('VBE (mV)', fontsize=10)
    ax1.set_ylabel('IB (µA)', fontsize=10)
    ax1.set_title('Input Characteristics (VBE vs IB)', fontsize=11, fontweight='bold')
    ax1.set_xlim(0, 750); ax1.set_ylim(0, 200)
    ax1.legend(fontsize=8); ax1.grid(True, alpha=0.3)

    # OUTPUT: VCE vs IC
    ax2 = axes[1]
    VCE = np.linspace(0, 12, 400)
    def IC(IB_uA, beta=120):
        Ic_sat = IB_uA * beta * 1e-6 * 1000  # mA
        return Ic_sat * (1 - np.exp(-VCE / 0.3))
    for IB_val, col, lbl in [(20,'#c62828','IB=20µA'),(40,'#1a237e','IB=40µA'),
                              (60,'#2e7d32','IB=60µA'),(80,'#e65100','IB=80µA'),
                              (100,'#6a1b9a','IB=100µA')]:
        ax2.plot(VCE, IC(IB_val), color=col, lw=2, label=lbl)
    # saturation region shade
    ax2.fill_betweenx([0, 15], 0, 0.3, alpha=0.1, color='blue', label='Saturation')
    ax2.axvline(0.3, color='grey', lw=0.8, ls=':')
    ax2.set_xlabel('VCE (V)', fontsize=10)
    ax2.set_ylabel('IC (mA)', fontsize=10)
    ax2.set_title('Output Characteristics (VCE vs IC)', fontsize=11, fontweight='bold')
    ax2.set_xlim(0, 12); ax2.set_ylim(0, 15)
    ax2.legend(fontsize=8, loc='lower right'); ax2.grid(True, alpha=0.3)
    fig.suptitle('BJT Common Emitter Characteristics (BC547 NPN)', fontsize=12, fontweight='bold', y=1.01)
    fig.tight_layout()
    return save_fig("bjt_ce")

def graph_logic_gates():
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    fig.suptitle('Logic Gate Realizations Using NAND Gates (IC 7400)', fontsize=13, fontweight='bold')

    def draw_gate(ax, title, circuit_desc, tt_headers, tt_rows, color):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10)
        ax.axis('off')
        ax.set_facecolor('#fafafa')
        ax.text(5, 9.3, title, ha='center', va='center', fontsize=12,
                fontweight='bold', color=color,
                bbox=dict(boxstyle='round,pad=0.3', facecolor=color, alpha=0.15, edgecolor=color))
        # Circuit description
        ax.text(5, 8.3, circuit_desc, ha='center', va='center', fontsize=8.5,
                color='#37474f', style='italic')
        # Truth table
        col_w = 10 / (len(tt_headers) + 0.4)
        x_start = 0.3
        # Header
        for j, h in enumerate(tt_headers):
            xc = x_start + j * col_w + col_w/2
            ax.text(xc, 7.4, h, ha='center', va='center', fontsize=9,
                    fontweight='bold', color='white',
                    bbox=dict(boxstyle='round,pad=0.25', facecolor=color, edgecolor='none'))
        row_colors = ['#e8eaf6', '#ffffff']
        for i, row in enumerate(tt_rows):
            y = 6.5 - i * 0.85
            for j, val in enumerate(row):
                xc = x_start + j * col_w + col_w/2
                fc = '#e8f5e9' if (val == '1' and j == len(row)-1) else row_colors[i%2]
                ax.text(xc, y, val, ha='center', va='center', fontsize=9,
                        fontweight='bold' if j == len(row)-1 else 'normal',
                        color='#1b5e20' if (val=='1' and j==len(row)-1) else '#212121',
                        bbox=dict(boxstyle='round,pad=0.2', facecolor=fc, edgecolor='#bdbdbd', lw=0.5))

    draw_gate(axes[0,0], 'NOT Gate (Inverter)',
              'Y = A̅  |  Connect both inputs of NAND together\n1 NAND gate required',
              ['A', 'Y=A̅'],
              [('0','1'),('1','0')], '#c62828')

    draw_gate(axes[0,1], 'AND Gate',
              "Y = A·B  |  NAND(A,B) → NOT\n2 NAND gates required",
              ['A','B','Y=A·B'],
              [('0','0','0'),('0','1','0'),('1','0','0'),('1','1','1')], '#1a237e')

    draw_gate(axes[1,0], 'OR Gate',
              "Y = A+B  |  NOT(A), NOT(B) → NAND\n3 NAND gates required",
              ['A','B','Y=A+B'],
              [('0','0','0'),('0','1','1'),('1','0','1'),('1','1','1')], '#2e7d32')

    draw_gate(axes[1,1], 'XOR Gate',
              "Y = A⊕B  |  4 NAND gates required\nY = (A NAND (A NAND B)) NAND (B NAND (A NAND B))",
              ['A','B','Y=A⊕B'],
              [('0','0','0'),('0','1','1'),('1','0','1'),('1','1','0')], '#e65100')

    fig.tight_layout(pad=2.0)
    return save_fig("logic_gates")

# ─────────────────────────────────────────────
# GENERATE GRAPHS
# ─────────────────────────────────────────────
print("Generating graphs...")
g_lees    = graph_lees_cooling()
g_pn      = graph_pn_diode()
g_zener   = graph_zener()
g_zreg    = graph_zener_regulation()
g_bjt     = graph_bjt()
g_logic   = graph_logic_gates()
print("Graphs done.")

# ─────────────────────────────────────────────
# COVER PAGE BUILDER
# ─────────────────────────────────────────────
def make_cover():
    story = []
    # big blue banner
    banner = Table([[Paragraph("PHYSICS LABORATORY MANUAL", cover_title)],
                    [Paragraph("B.Sc. (Physics) — Practical Record", cover_sub)],
                    [Paragraph("Electronics &amp; Thermal Physics", cover_info)]],
                   colWidths=[17*cm])
    banner.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), DARK_BLUE),
        ('TOPPADDING', (0,0), (-1,-1), 18),
        ('BOTTOMPADDING', (0,0), (-1,-1), 18),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(banner)
    story.append(sp(20))
    story.append(Paragraph("List of Experiments", ParagraphStyle("lh", fontSize=14,
                 fontName="Helvetica-Bold", textColor=DARK_BLUE, alignment=TA_CENTER, spaceAfter=10)))
    exps = [
        ("1", "Thermal Conductivity of a Bad Conductor", "Lee's Disc Method"),
        ("2", "V-I Characteristics of PN Junction Diode", "Verification of Diode Equation"),
        ("3", "V-I Characteristics of Zener Diode", "Application as Voltage Regulator"),
        ("4", "Characteristics of BJT in CE Configuration", "Input & Output Characteristics"),
        ("5", "Logic Gates Using NAND Gates", "AND, OR, NOT & XOR Implementation"),
    ]
    tbl_data = [[Paragraph("No.", table_hdr),
                 Paragraph("Experiment", table_hdr),
                 Paragraph("Topic", table_hdr)]]
    for no, exp, topic in exps:
        tbl_data.append([Paragraph(no, table_cell),
                         Paragraph(exp, table_cell),
                         Paragraph(topic, table_cell)])
    t = Table(tbl_data, colWidths=[1.5*cm, 9*cm, 6.5*cm])
    ts = [
        ('BACKGROUND', (0,0), (-1,0), DARK_BLUE),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 7),
        ('BOTTOMPADDING', (0,0), (-1,-1), 7),
    ]
    for i in range(1, 6):
        bg = TABLE_ROW1 if i % 2 != 0 else TABLE_ROW2
        ts.append(('BACKGROUND', (0,i), (-1,i), bg))
    t.setStyle(TableStyle(ts))
    story.append(t)
    story.append(sp(30))
    footer_data = [[
        Paragraph("Session: 2024–25", cover_info),
        Paragraph("BSc Physics", cover_info),
    ]]
    ft = Table(footer_data, colWidths=[8.5*cm, 8.5*cm])
    ft.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), MID_BLUE),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(ft)
    story.append(PageBreak())
    return story

# ─────────────────────────────────────────────
# EXPERIMENT 1 — LEE'S DISC
# ─────────────────────────────────────────────
def exp1():
    story = []
    story.append(exp_header("1", "Thermal Conductivity of a Bad Conductor — Lee's Disc Method"))
    story.append(sp(8))

    story.append(section_label("1. Aim"))
    story.append(body("To determine the coefficient of thermal conductivity (K) of a bad conductor "
                      "(cardboard / rubber sheet) using Lee's disc apparatus."))
    story.append(sp(4))

    story.append(section_label("2. Apparatus Required"))
    for item in ["Lee's disc apparatus (steam chamber + brass disc C)",
                 "Bad conductor disc (cardboard/rubber) of same diameter as brass disc",
                 "Steam generator (boiler) with rubber tubing",
                 "Two thermometers T₁ and T₂ (range 0–110°C, L.C. = 0.5°C)",
                 "Screw gauge (L.C. = 0.01 mm) and Vernier callipers (L.C. = 0.01 mm)",
                 "Physical balance and weight box",
                 "Stop watch (L.C. = 0.1 s)",
                 "Thermometer clamps and retort stand"]:
        story.append(bp(item))
    story.append(sp(4))

    story.append(section_label("3. Formula Used"))
    story.append(body("The coefficient of thermal conductivity of the bad conductor is:"))
    story.append(formula("K = M·S·(dT/dt) · (r² + 2rh) / [2πr²·(T₂ − T₁)·(r + h)·h_d]"))
    story.append(body("Where:"))
    for sym, desc in [
        ("M", "Mass of brass disc C (kg)"),
        ("S", "Specific heat of brass = 385 J kg⁻¹ K⁻¹"),
        ("dT/dt", "Rate of cooling of brass disc at steady temperature T₁ (K/s)"),
        ("r", "Radius of brass disc C (m)"),
        ("h", "Thickness of brass disc C (m)"),
        ("h_d", "Thickness of bad conductor disc (m)"),
        ("T₁", "Steady temperature of brass disc (K)"),
        ("T₂", "Steady temperature of steam chamber (K)"),
    ]:
        story.append(body(f"&nbsp;&nbsp;&nbsp;<b>{sym}</b> : {desc}"))
    story.append(sp(4))

    story.append(section_label("4. Procedure"))
    steps = [
        "Measure the diameter and thickness of both the brass disc C and the bad conductor disc using Vernier callipers and screw gauge respectively. Record at least 5 readings each.",
        "Find the mass M of the brass disc C using a physical balance.",
        "Assemble the apparatus: place the bad conductor disc D on the brass disc C, then place the steam chamber A on top. Insert thermometers T₁ (in brass disc) and T₂ (in steam chamber).",
        "Pass steam through the steam chamber. Wait 30–40 minutes until both thermometers show constant readings (steady state). Record T₁ and T₂.",
        "Remove the bad conductor disc. Place the steam chamber directly on the brass disc C and heat it to ~5°C above T₁.",
        "Remove the steam chamber. Let the brass disc cool freely in air, recording temperature every 30 seconds until it falls ~5°C below T₁.",
        "Plot a temperature–time cooling curve. Draw a tangent at T₁ to find dT/dt.",
        "Use the formula to calculate K."
    ]
    for i, s in enumerate(steps, 1):
        story.append(body(f"<b>Step {i}:</b> {s}"))
    story.append(sp(4))

    story.append(section_label("5. Observations"))
    story.append(body("<b>Physical measurements of discs:</b>"))

    story.append(make_table(
        ["Parameter", "Value"],
        [["Mass of brass disc M", "200.0 × 10⁻³ kg"],
         ["Radius of brass disc r", "5.00 × 10⁻² m"],
         ["Thickness of brass disc h", "8.00 × 10⁻³ m"],
         ["Thickness of bad conductor h_d", "3.00 × 10⁻³ m"],
         ["Steady temperature of steam chamber T₂", "373 K (100°C)"],
         ["Steady temperature of brass disc T₁", "323 K (50°C)"],
         ["Specific heat of brass S", "385 J kg⁻¹ K⁻¹"]],
        col_widths=[9*cm, 8*cm]
    ))
    story.append(sp(6))

    story.append(body("<b>Cooling curve data (Brass disc cooling freely in air):</b>"))
    story.append(make_table(
        ["Time (s)", "Temperature (°C)", "Time (s)", "Temperature (°C)"],
        [["0",   "60.0",  "180", "50.5"],
         ["30",  "58.2",  "210", "48.8"],
         ["60",  "56.5",  "240", "47.2"],
         ["90",  "54.9",  "270", "45.7"],
         ["120", "53.3",  "300", "44.3"],
         ["150", "51.8",  "330", "42.9"]],
        col_widths=[4*cm, 4.5*cm, 4*cm, 4.5*cm]
    ))
    story.append(sp(4))

    story.append(section_label("6. Graph"))
    story.append(body("Temperature–time cooling curve for Lee's disc (tangent drawn at T₁ = 50°C):"))
    story.append(Image(g_lees, width=14*cm, height=8*cm))
    story.append(sp(4))

    story.append(section_label("7. Calculation"))
    story.append(body("From the cooling graph, the slope of tangent at T₁ = 323 K gives:"))
    story.append(formula("dT/dt = ΔT/Δt = (60 − 42) / (0 − 330) ≈ −0.0545 K/s"))
    story.append(body("Magnitude: |dT/dt| = 0.0545 K/s"))
    story.append(sp(3))
    story.append(body("Now applying Bedford's correction (heat radiated from full disc during cooling "
                      "vs half disc during steady state):"))
    story.append(formula("(dT/dt)_corrected = |dT/dt| × (r + h) / (r + 2h)"))
    story.append(formula("= 0.0545 × (0.0500 + 0.0080) / (0.0500 + 0.0160)"))
    story.append(formula("= 0.0545 × 0.0580 / 0.0660 = 0.04793 K/s"))
    story.append(sp(3))
    story.append(body("Substituting in the formula:"))
    story.append(formula("K = M·S·(dT/dt)_c · h_d / [π·r²·(T₂ − T₁)]"))
    story.append(body("A simplified form (for thin disc radiation from bottom + sides):"))
    story.append(formula("K = [M · S · |dT/dt| · (r + 2h) · h_d] / [2π r² (T₂−T₁) (r + h)]"))
    story.append(formula("  = [0.200 × 385 × 0.0545 × (0.05+0.016) × 0.003]"))
    story.append(formula("    ─────────────────────────────────────────────────"))
    story.append(formula("    [2π × (0.05)² × 50 × (0.05+0.008)]"))
    story.append(sp(2))
    story.append(body("Numerator = 0.200 × 385 × 0.0545 × 0.066 × 0.003 = 8.2775 × 10⁻⁴"))
    story.append(body("Denominator = 2π × 0.0025 × 50 × 0.058 = 0.04555"))
    story.append(formula("K = 8.2775×10⁻⁴ / 0.04555 ≈ 0.0182 W m⁻¹ K⁻¹"))
    story.append(Paragraph("<b>Result: K ≈ 0.0182 W m⁻¹ K⁻¹</b>  (Standard value for cardboard ≈ 0.04–0.06 W m⁻¹ K⁻¹)", result_text))
    story.append(sp(4))

    story.append(section_label("8. Error Analysis"))
    story.append(body("The percentage error in K is estimated by partial differentiation:"))
    story.append(formula("ΔK/K = ΔM/M + ΔS/S + Δ(dT/dt)/(dT/dt) + Δh_d/h_d + 2Δr/r + Δ(ΔT)/ΔT"))
    rows = [["ΔM/M", "0.5/200", "0.25%"],
            ["ΔS/S", "Negligible (tabulated)", "—"],
            ["Δ(dT/dt)/(dT/dt)", "~2% (tangent drawing)", "2.00%"],
            ["Δh_d/h_d", "0.01/3.00", "0.33%"],
            ["2Δr/r", "2×0.05/50", "0.20%"],
            ["Δ(ΔT)/ΔT", "1/50", "2.00%"],
            ["Total ΔK/K", "Sum", "≈ 4.8%"]]
    story.append(make_table(["Source", "Expression", "% Error"], rows,
                            col_widths=[5*cm, 6*cm, 5*cm]))
    story.append(body("Hence K = (0.0182 ± 0.0009) W m⁻¹ K⁻¹"))
    story.append(sp(4))

    story.append(section_label("9. Precautions"))
    for p in ["Ensure steady state is fully reached before recording T₁ and T₂.",
              "The bad conductor must have the same diameter as the brass disc.",
              "During cooling, the disc must be suspended freely — no contact with stand.",
              "Draw the tangent carefully at exactly T₁ on the cooling curve.",
              "Avoid draughts in the laboratory during the cooling phase.",
              "Thermometers should be calibrated and inserted snugly in holes.",
              "The disc surface area correction (Bedford's correction) must be applied."]:
        story.append(bp(p))
    story.append(PageBreak())
    return story

# ─────────────────────────────────────────────
# EXPERIMENT 2 — PN JUNCTION DIODE
# ─────────────────────────────────────────────
def exp2():
    story = []
    story.append(exp_header("2", "V-I Characteristics of PN Junction Diode & Verification of Diode Equation"))
    story.append(sp(8))

    story.append(section_label("1. Aim"))
    story.append(body("To study the forward and reverse bias V-I characteristics of a PN junction diode "
                      "(1N4007 Silicon) and to verify the Shockley diode equation, determining the ideality factor η."))
    story.append(sp(4))

    story.append(section_label("2. Apparatus Required"))
    for item in ["PN junction diode (1N4007 or IN4001)",
                 "DC regulated power supply (0–2 V for forward, 0–30 V for reverse bias)",
                 "Milliammeter (0–100 mA, L.C. = 1 mA) for forward bias",
                 "Microammeter (0–200 µA, L.C. = 1 µA) for reverse bias",
                 "Voltmeter (0–2 V, L.C. = 0.02 V) for forward bias",
                 "Voltmeter (0–30 V, L.C. = 0.5 V) for reverse bias",
                 "Rheostat (high resistance, ~5 kΩ)",
                 "Connecting wires, breadboard"]:
        story.append(bp(item))
    story.append(sp(4))

    story.append(section_label("3. Formula Used"))
    story.append(body("<b>Shockley Diode Equation:</b>"))
    story.append(formula("I = I₀ [ exp(eV / ηkT) − 1 ]"))
    story.append(body("For forward bias (V >> kT/e), the −1 term is negligible:"))
    story.append(formula("I ≈ I₀ exp(eV / ηkT) = I₀ exp(V / ηV_T)"))
    story.append(body("Taking natural log:"))
    story.append(formula("ln I = ln I₀ + V / (ηV_T)  ⟹  η = V / (V_T · ln(I/I₀))"))
    story.append(body("Where V_T = kT/e = 26 mV at 300 K (room temperature), k = 1.38×10⁻²³ J/K, "
                      "e = 1.6×10⁻¹⁹ C, η = ideality factor (1–2 for Si)."))
    story.append(body("<b>Static (DC) resistance:</b>  R_DC = V / I"))
    story.append(body("<b>Dynamic (AC) resistance:</b>  r_d = ΔV / ΔI  (slope of V-I curve)"))
    story.append(sp(4))

    story.append(section_label("4. Procedure"))
    story.append(body("<b>A) Forward Bias Characteristics:</b>"))
    steps_f = ["Connect the circuit with diode anode (+) to positive terminal of supply.",
               "Keep the rheostat at maximum resistance. Switch on the supply.",
               "Increase the voltage slowly in steps of 0.05 V from 0 to 0.3 V, then 0.02 V steps from 0.3 V onwards.",
               "Record corresponding milliammeter current for each voltage step.",
               "Stop when current reaches 80–90 mA (to protect the diode)."]
    for i, s in enumerate(steps_f, 1):
        story.append(body(f"<b>Step {i}:</b> {s}"))
    story.append(body("<b>B) Reverse Bias Characteristics:</b>"))
    steps_r = ["Reverse the diode connections (cathode to positive terminal).",
               "Increase voltage from 0 to 25 V in steps of 2 V.",
               "Record leakage current (µA) at each step.",
               "Plot V-I graphs for both forward and reverse bias on the same axes."]
    for i, s in enumerate(steps_r, 1):
        story.append(body(f"<b>Step {i}:</b> {s}"))
    story.append(sp(4))

    story.append(section_label("5. Observations"))
    story.append(body("<b>Table A — Forward Bias (Silicon diode 1N4007):</b>"))
    story.append(make_table(
        ["V_F (V)", "I_F (mA)", "ln(I_F)"],
        [["0.00", "0.001", "−6.91"],
         ["0.20", "0.010", "−4.61"],
         ["0.40", "0.050", "−2.99"],
         ["0.50", "0.50",  "−0.69"],
         ["0.55", "2.00",  "0.69"],
         ["0.60", "8.00",  "2.08"],
         ["0.65", "25.0",  "3.22"],
         ["0.70", "55.0",  "4.01"],
         ["0.75", "90.0",  "4.50"]],
        col_widths=[5*cm, 6*cm, 6*cm]
    ))
    story.append(sp(4))
    story.append(body("<b>Table B — Reverse Bias (Silicon diode 1N4007):</b>"))
    story.append(make_table(
        ["V_R (V)", "I_R (µA)"],
        [["−2",  "0.05"],["−5",  "0.10"],["−10", "0.15"],
         ["−15", "0.20"],["−20", "0.25"],["−25", "0.30"]],
        col_widths=[8*cm, 9*cm]
    ))
    story.append(sp(4))

    story.append(section_label("6. Graph"))
    story.append(Image(g_pn, width=14*cm, height=9*cm))
    story.append(sp(4))

    story.append(section_label("7. Calculation"))
    story.append(body("<b>Ideality Factor η:</b>"))
    story.append(body("Using two forward-bias points: (V₁, I₁) = (0.60 V, 8.0 mA) and (V₂, I₂) = (0.70 V, 55.0 mA):"))
    story.append(formula("η = (V₂ − V₁) / (V_T · ln(I₂/I₁))"))
    story.append(formula("  = (0.70 − 0.60) / (0.026 × ln(55.0/8.0))"))
    story.append(formula("  = 0.10 / (0.026 × 1.924) = 0.10 / 0.04998 ≈ 2.00"))
    story.append(body("η ≈ 2.0 (expected range 1.5–2.0 for silicon — recombination-dominated current)"))
    story.append(sp(3))
    story.append(body("<b>Threshold/Knee Voltage:</b> V_th ≈ 0.6 V (silicon, as observed from the table)"))
    story.append(sp(3))
    story.append(body("<b>Dynamic resistance at V = 0.65 V:</b>"))
    story.append(formula("r_d = ΔV/ΔI = (0.70 − 0.60) / (55.0 − 8.0) × 10³ = 0.10/0.047 ≈ 2.13 Ω"))
    story.append(sp(3))
    story.append(body("<b>Static resistance at V = 0.65 V:</b>"))
    story.append(formula("R_DC = V/I = 0.65 / (25×10⁻³) = 26 Ω"))
    story.append(Paragraph("<b>Result:</b> Ideality factor η ≈ 2.0 (verified). Knee voltage ≈ 0.6 V. "
                           "Dynamic resistance r_d ≈ 2.13 Ω at V = 0.65 V.", result_text))
    story.append(sp(4))

    story.append(section_label("8. Error Analysis"))
    story.append(body("Percentage error in η:"))
    story.append(formula("Δη/η = ΔV/(V₂−V₁) + Δ(ΔI)/ΔI"))
    rows_e = [["ΔV in voltmeter", "0.02 V / 0.10 V", "20.0%"],
              ["ΔI in milliammeter", "1 mA / 47 mA", "2.1%"],
              ["Total Δη/η", "—", "≈ 22%"]]
    story.append(make_table(["Source", "Expression", "% Error"], rows_e,
                            col_widths=[5*cm, 6*cm, 5*cm]))
    story.append(body("High voltage measurement error dominates; use a finer 0-1 V voltmeter to reduce it."))
    story.append(sp(4))

    story.append(section_label("9. Precautions"))
    for p in ["Do not exceed the maximum forward current rating of the diode (1A for 1N4007).",
              "Never apply reverse voltage beyond the PIV rating (1000 V for 1N4007) — not relevant in lab, but check Zener breakdown.",
              "Connect voltmeter directly across the diode (not across rheostat + diode).",
              "Increase voltage slowly, especially near the knee region.",
              "Let the circuit stabilise briefly after each voltage change before reading.",
              "Maintain constant room temperature throughout the experiment."]:
        story.append(bp(p))
    story.append(PageBreak())
    return story

# ─────────────────────────────────────────────
# EXPERIMENT 3 — ZENER DIODE
# ─────────────────────────────────────────────
def exp3():
    story = []
    story.append(exp_header("3", "V-I Characteristics of Zener Diode & Its Use as Voltage Regulator"))
    story.append(sp(8))

    story.append(section_label("1. Aim"))
    story.append(body("To study the forward and reverse V-I characteristics of a Zener diode (1N4733A, Vz = 5.6 V), "
                      "determine its breakdown voltage, and demonstrate its use as a voltage regulator."))
    story.append(sp(4))

    story.append(section_label("2. Apparatus Required"))
    for item in ["Zener diode 1N4733A (Vz = 5.6 V, 1 W)",
                 "DC regulated power supply (0–2 V forward, 0–15 V reverse)",
                 "Series resistor R_s = 470 Ω (for current limiting in reverse bias)",
                 "Load resistor R_L = 1 kΩ (for voltage regulator circuit)",
                 "Milliammeter (0–100 mA) and Voltmeter (0–15 V)",
                 "Microammeter (0–200 µA) for forward characteristics",
                 "Breadboard and connecting wires"]:
        story.append(bp(item))
    story.append(sp(4))

    story.append(section_label("3. Formula Used"))
    story.append(body("<b>Zener (reverse) breakdown condition:</b> V_R ≥ V_Z"))
    story.append(formula("V_out = V_Z (constant in breakdown region, independent of I_Z and V_in)"))
    story.append(body("<b>Current through series resistor:</b>"))
    story.append(formula("I_Z = (V_in − V_Z) / R_s"))
    story.append(body("<b>Percentage voltage regulation:</b>"))
    story.append(formula("% Regulation = [(V_NL − V_FL) / V_FL] × 100"))
    story.append(body("Where V_NL = no-load output voltage, V_FL = full-load output voltage."))
    story.append(body("<b>Dynamic impedance of Zener:</b>"))
    story.append(formula("Z_Z = ΔV_Z / ΔI_Z  (slope of breakdown region)"))
    story.append(sp(4))

    story.append(section_label("4. Procedure"))
    story.append(body("<b>A) V-I Characteristics (Forward Bias):</b>"))
    story.append(body("Connect Zener diode in forward bias. Vary voltage 0–1.0 V in steps of 0.1 V, "
                      "record current (mA). Graph as for normal PN junction."))
    story.append(body("<b>B) V-I Characteristics (Reverse Bias):</b>"))
    steps_r = ["Connect Zener diode in reverse bias with R_s = 470 Ω in series.",
               "Slowly increase supply voltage from 0 to 12 V in steps of 0.5 V.",
               "Note the voltage across the Zener (V_Z) and current I_Z at each step.",
               "Observe the sharp increase in I_Z at the breakdown voltage (V_Z ≈ 5.6 V).",
               "Plot V_Z vs I_Z graph."]
    for i, s in enumerate(steps_r, 1):
        story.append(body(f"<b>Step {i}:</b> {s}"))
    story.append(body("<b>C) Voltage Regulator Test:</b>"))
    story.append(body("Connect Zener in reverse bias with R_s = 470 Ω and R_L = 1 kΩ in parallel with Zener. "
                      "Vary V_in from 4 V to 12 V. Record V_out. Observe clamping at V_Z."))
    story.append(sp(4))

    story.append(section_label("5. Observations"))
    story.append(body("<b>Table A — Forward Bias Characteristics:</b>"))
    story.append(make_table(
        ["V_F (V)", "I_F (mA)"],
        [["0.0","0.00"],["0.2","0.01"],["0.4","0.05"],
         ["0.5","0.30"],["0.6","3.20"],["0.7","18.5"],["0.8","72.0"]],
        col_widths=[8.5*cm, 8.5*cm]
    ))
    story.append(sp(5))
    story.append(body("<b>Table B — Reverse Bias Characteristics (1N4733A, Vz ≈ 5.6 V):</b>"))
    story.append(make_table(
        ["V_in (V)", "V_Z (V)", "I_Z (mA)", "Remarks"],
        [["1.0", "1.00", "0.00", "No breakdown"],
         ["2.0", "2.00", "0.00", "No breakdown"],
         ["3.0", "3.00", "0.00", "No breakdown"],
         ["4.0", "4.00", "0.00", "No breakdown"],
         ["5.0", "4.95", "0.10", "Pre-breakdown leakage"],
         ["5.6", "5.60", "0.00", "Onset of breakdown"],
         ["7.0", "5.62", "3.00", "Breakdown — regulated"],
         ["8.0", "5.65", "5.11", "Breakdown — regulated"],
         ["10.0","5.68", "9.20", "Breakdown — regulated"],
         ["12.0","5.70","13.40", "Breakdown — regulated"]],
        col_widths=[3.5*cm, 3.5*cm, 4*cm, 6*cm]
    ))
    story.append(sp(5))
    story.append(body("<b>Table C — Voltage Regulator Test (R_s = 470 Ω, R_L = 1 kΩ):</b>"))
    story.append(make_table(
        ["V_in (V)", "V_out (V)", "Regulated?"],
        [["4.0","4.00","No (below Vz)"],
         ["6.0","5.58","Yes"],
         ["8.0","5.62","Yes"],
         ["10.0","5.65","Yes"],
         ["12.0","5.68","Yes"]],
        col_widths=[5*cm, 6*cm, 6*cm]
    ))
    story.append(sp(4))

    story.append(section_label("6. Graphs"))
    story.append(Image(g_zener, width=13*cm, height=8.5*cm))
    story.append(sp(4))
    story.append(Image(g_zreg, width=13*cm, height=7.5*cm))
    story.append(sp(4))

    story.append(section_label("7. Calculation"))
    story.append(body("<b>Breakdown voltage V_Z:</b> ≈ 5.60 V (from graph/table)"))
    story.append(sp(3))
    story.append(body("<b>Dynamic impedance Z_Z (from reverse bias data at V_in = 8 V and 12 V):</b>"))
    story.append(formula("Z_Z = ΔV_Z / ΔI_Z = (5.70 − 5.62) / (13.40 − 5.11) × 10³"))
    story.append(formula("    = 0.08 / 8.29 × 10³ ≈ 9.65 Ω"))
    story.append(sp(3))
    story.append(body("<b>Percentage Voltage Regulation:</b>"))
    story.append(body("V_NL (at R_L = ∞) ≈ 5.70 V,  V_FL (at R_L = 1 kΩ, I_L = 5.70 mA) ≈ 5.60 V"))
    story.append(formula("% Regulation = (5.70 − 5.60) / 5.60 × 100 = 1.78%"))
    story.append(Paragraph("<b>Result:</b> Zener breakdown voltage Vz ≈ 5.60 V. "
                           "Dynamic impedance Zz ≈ 9.65 Ω. Voltage regulation ≈ 1.78%.", result_text))
    story.append(sp(4))

    story.append(section_label("8. Error Analysis"))
    rows_e = [["ΔV_Z measurement", "0.1 V / 5.6 V", "1.8%"],
              ["ΔI_Z measurement", "1 mA / 8.29 mA", "12.1%"],
              ["Total ΔZ_Z/Z_Z", "Sum", "≈ 13.9%"]]
    story.append(make_table(["Source", "Expression", "% Error"], rows_e,
                            col_widths=[5*cm, 6*cm, 5*cm]))
    story.append(body("Z_Z = (9.65 ± 1.34) Ω"))
    story.append(sp(4))

    story.append(section_label("9. Precautions"))
    for p in ["Always connect the series resistor R_s to limit the current; without it, the Zener will be destroyed.",
              "Check polarity: Zener anode must be connected to the negative terminal of the supply in reverse bias mode.",
              "Do not exceed the power dissipation rating (P = V_Z × I_Z_max = 5.6 × 178 mA ≈ 1 W).",
              "Take readings only after the circuit has stabilised.",
              "Use a finer voltmeter (mV resolution) for accurate Z_Z determination.",
              "In the voltage regulator circuit, ensure load current does not exceed rated Zener current."]:
        story.append(bp(p))
    story.append(PageBreak())
    return story

# ─────────────────────────────────────────────
# EXPERIMENT 4 — BJT CE CONFIGURATION
# ─────────────────────────────────────────────
def exp4():
    story = []
    story.append(exp_header("4", "Characteristics of a Bipolar Junction Transistor (NPN BC547) in CE Configuration"))
    story.append(sp(8))

    story.append(section_label("1. Aim"))
    story.append(body("To study the input (V_BE vs I_B) and output (V_CE vs I_C) characteristics of an NPN transistor "
                      "(BC547) connected in Common Emitter (CE) configuration, and to determine h-parameters: "
                      "input resistance (h_ie), output resistance (h_oe), and current gain (h_FE / β)."))
    story.append(sp(4))

    story.append(section_label("2. Apparatus Required"))
    for item in ["NPN transistor BC547 (β_DC ≈ 110–800, V_CEO = 45 V, I_C(max) = 100 mA)",
                 "Two DC regulated power supplies (0–10 V each)",
                 "Microammeter 0–200 µA (for I_B)",
                 "Milliammeter 0–20 mA (for I_C)",
                 "Voltmeter 0–1 V (for V_BE) and 0–10 V (for V_CE)",
                 "Resistors: R_B = 100 kΩ, R_C = 1 kΩ",
                 "Breadboard, connecting wires"]:
        story.append(bp(item))
    story.append(sp(4))

    story.append(section_label("3. Formula Used"))
    for formula_text_item, label in [
        ("h_ie = (ΔV_BE / ΔI_B)|_V_CE=const   [Input resistance, Ω]", "Input resistance:"),
        ("h_oe = (ΔI_C / ΔV_CE)|_I_B=const    [Output conductance, A/V]", "Output conductance:"),
        ("β_DC = h_FE = I_C / I_B   (at constant V_CE)", "DC current gain:"),
        ("β_AC = h_fe = (ΔI_C / ΔI_B)|_V_CE=const", "AC current gain:"),
    ]:
        story.append(body(f"<b>{label}</b>"))
        story.append(formula(formula_text_item))
    story.append(sp(4))

    story.append(section_label("4. Procedure"))
    story.append(body("<b>A) Input Characteristics (V_BE vs I_B at constant V_CE):</b>"))
    in_steps = [
        "Set V_CE = 0 V (short V_CE).",
        "Vary V_BE from 0 to 0.75 V in steps of 0.05 V using supply 1. Record I_B (µA).",
        "Repeat for V_CE = 2 V and V_CE = 5 V.",
        "Plot I_B vs V_BE for each value of V_CE."
    ]
    for i, s in enumerate(in_steps, 1):
        story.append(body(f"<b>Step {i}:</b> {s}"))
    story.append(body("<b>B) Output Characteristics (V_CE vs I_C at constant I_B):</b>"))
    out_steps = [
        "Set I_B = 20 µA (adjust V_BE via R_B = 100 kΩ).",
        "Vary V_CE from 0 to 10 V in steps of 0.5 V using supply 2. Record I_C (mA).",
        "Repeat for I_B = 40, 60, 80, and 100 µA.",
        "Plot I_C vs V_CE for each value of I_B."
    ]
    for i, s in enumerate(out_steps, 1):
        story.append(body(f"<b>Step {i}:</b> {s}"))
    story.append(sp(4))

    story.append(section_label("5. Observations"))
    story.append(body("<b>Table A — Input Characteristics (I_B in µA vs V_BE in V):</b>"))
    story.append(make_table(
        ["V_BE (V)", "I_B (µA)\nV_CE=0V", "I_B (µA)\nV_CE=2V", "I_B (µA)\nV_CE=5V"],
        [["0.00","0.0","0.0","0.0"],
         ["0.40","0.0","0.0","0.0"],
         ["0.50","1.0","0.8","0.7"],
         ["0.55","4.0","3.5","3.2"],
         ["0.60","12.0","10.5","9.8"],
         ["0.65","35.0","30.0","28.0"],
         ["0.70","80.0","72.0","68.0"],
         ["0.75","160.0","145.0","138.0"]],
        col_widths=[4*cm, 4.3*cm, 4.3*cm, 4.3*cm]
    ))
    story.append(sp(5))
    story.append(body("<b>Table B — Output Characteristics (I_C in mA vs V_CE in V):</b>"))
    story.append(make_table(
        ["V_CE (V)", "I_C (mA)\nI_B=20µA", "I_C (mA)\nI_B=40µA", "I_C (mA)\nI_B=60µA", "I_C (mA)\nI_B=80µA"],
        [["0.0","0.00","0.00","0.00","0.00"],
         ["0.5","1.80","3.50","5.20","6.90"],
         ["1.0","2.20","4.40","6.55","8.70"],
         ["2.0","2.30","4.60","6.80","9.10"],
         ["4.0","2.35","4.68","6.95","9.30"],
         ["6.0","2.40","4.76","7.08","9.48"],
         ["8.0","2.45","4.85","7.20","9.65"],
         ["10.0","2.50","4.95","7.35","9.82"]],
        col_widths=[3.2*cm, 3.5*cm, 3.5*cm, 3.5*cm, 3.5*cm]
    ))
    story.append(sp(4))

    story.append(section_label("6. Graph"))
    story.append(Image(g_bjt, width=16*cm, height=6.5*cm))
    story.append(sp(4))

    story.append(section_label("7. Calculation"))
    story.append(body("<b>Input Resistance h_ie (at V_CE = 2 V, around V_BE = 0.65 V):</b>"))
    story.append(formula("h_ie = ΔV_BE / ΔI_B = (0.70 − 0.60) / (72 − 10.5) × 10⁶"))
    story.append(formula("     = 0.10 / (61.5 × 10⁻⁶) ≈ 1626 Ω ≈ 1.63 kΩ"))
    story.append(sp(3))
    story.append(body("<b>DC Current Gain β_DC (at V_CE = 5 V, I_B = 40 µA):</b>"))
    story.append(formula("β_DC = I_C / I_B = 4.68 mA / 40 µA = 117"))
    story.append(sp(3))
    story.append(body("<b>AC Current Gain β_AC (at V_CE = 5 V, between I_B = 20 and 60 µA):</b>"))
    story.append(formula("β_AC = ΔI_C / ΔI_B = (6.95 − 2.35) mA / (60 − 20) µA = 4.60 / 40 × 10³ = 115"))
    story.append(sp(3))
    story.append(body("<b>Output Conductance h_oe (at I_B = 40 µA, between V_CE = 2 and 10 V):</b>"))
    story.append(formula("h_oe = ΔI_C / ΔV_CE = (4.95 − 4.60) mA / (10 − 2) V"))
    story.append(formula("     = 0.35 × 10⁻³ / 8 = 43.75 µA/V = 43.75 µS"))
    story.append(formula("r_o = 1 / h_oe = 1 / 43.75×10⁻⁶ ≈ 22.86 kΩ"))
    story.append(Paragraph("<b>Results:</b> h_ie ≈ 1.63 kΩ, β_DC ≈ 117, β_AC ≈ 115, h_oe ≈ 43.75 µS, r_o ≈ 22.86 kΩ", result_text))
    story.append(sp(4))

    story.append(section_label("8. Error Analysis"))
    rows_e = [["Δ(V_BE) resolution", "0.02 V / 0.10 V", "20%"],
              ["Δ(I_B) resolution", "2 µA / 61.5 µA", "3.3%"],
              ["Total Δh_ie/h_ie", "—", "≈ 23%"],
              ["Δ(I_C) resolution", "0.1 mA / 4.60 mA", "2.2%"],
              ["Δ(I_B) resolution", "2 µA / 40 µA", "5.0%"],
              ["Total Δβ/β", "—", "≈ 7.2%"]]
    story.append(make_table(["Source", "Expression", "% Error"], rows_e,
                            col_widths=[6*cm, 5*cm, 5*cm]))
    story.append(sp(4))

    story.append(section_label("9. Precautions"))
    for p in ["Do not exceed maximum ratings: V_CEO = 45 V, I_C = 100 mA, P_D = 500 mW for BC547.",
              "Always vary V_CE slowly; a sudden large voltage can damage the transistor.",
              "Ensure correct pin identification of BC547 (EBC from flat side: Emitter-Base-Collector).",
              "Keep V_CE constant while taking input characteristics, and I_B constant for output characteristics.",
              "Milliammeter must be in the collector circuit, microammeter in the base circuit.",
              "Avoid touching the transistor during operation — heat can alter readings."]:
        story.append(bp(p))
    story.append(PageBreak())
    return story

# ─────────────────────────────────────────────
# EXPERIMENT 5 — LOGIC GATES USING NAND
# ─────────────────────────────────────────────
def exp5():
    story = []
    story.append(exp_header("5", "Verification and Design of AND, OR, NOT & XOR Gates Using NAND Gates"))
    story.append(sp(8))

    story.append(section_label("1. Aim"))
    story.append(body("To verify that NAND gate (IC 7400) is a universal gate by implementing AND, OR, NOT, and "
                      "XOR logic gates using only NAND gates, and to verify their truth tables experimentally."))
    story.append(sp(4))

    story.append(section_label("2. Apparatus Required"))
    for item in ["IC 7400 (Quad 2-input NAND gate, TTL) — 2 ICs",
                 "Digital IC trainer kit / breadboard with +5 V VCC supply",
                 "LED indicators (for output) or logic probe",
                 "Toggle switches for logic input (0/1)",
                 "Connecting wires (22 AWG solid core)",
                 "Multimeter for voltage verification"]:
        story.append(bp(item))
    story.append(sp(4))

    story.append(section_label("3. Theory & Formulae"))
    story.append(body("The NAND gate output: <b>Y = (A · B)' = A' + B'</b>  (by De Morgan's theorem)"))
    story.append(body("Being a universal gate, NAND alone can realise any Boolean function:"))

    derivations = [
        ("NOT Gate", "Connect both NAND inputs to A:  Y = (A·A)' = A'",
         "1 NAND gate"),
        ("AND Gate", "NOT(NAND): Y = ((A·B)')' = A·B",
         "2 NAND gates"),
        ("OR Gate",  "By De Morgan: A+B = (A'·B')' = NAND(NOT A, NOT B)",
         "3 NAND gates"),
        ("XOR Gate", "Y = A⊕B = A'B + AB' = NAND(NAND(A,NAND(A,B)), NAND(B,NAND(A,B)))",
         "4 NAND gates"),
    ]
    for name, derivation, cost in derivations:
        story.append(body(f"<b>• {name}:</b> {derivation}  [{cost}]"))
    story.append(sp(4))

    story.append(section_label("4. Procedure"))
    steps = [
        "Connect +5 V to pin 14 and GND to pin 7 of IC 7400.",
        "For each gate implementation, wire the NAND gates as per the Boolean derivation above.",
        "Set input combinations (A=0/1, B=0/1) using toggle switches.",
        "Observe the LED/logic probe output and record 0 or 1 for each input combination.",
        "Compare observed truth table with standard truth table for each gate.",
        "Repeat for all four gates (NOT, AND, OR, XOR)."
    ]
    for i, s in enumerate(steps, 1):
        story.append(body(f"<b>Step {i}:</b> {s}"))
    story.append(sp(4))

    story.append(section_label("5. Truth Tables & Observations"))
    story.append(body("<b>Table 1 — NOT Gate  (Y = A')  |  NAND pin connections: A→pin1, A→pin2, Y=pin3</b>"))
    story.append(make_table(
        ["Input A", "Expected Y = A'", "Observed Y"],
        [["0 (LOW)", "1 (HIGH)", "1 (HIGH)"],
         ["1 (HIGH)", "0 (LOW)", "0 (LOW)"]],
        col_widths=[5.5*cm, 5.5*cm, 5.5*cm]
    ))
    story.append(sp(5))
    story.append(body("<b>Table 2 — AND Gate  (Y = A·B)  |  NAND₁(A,B) → NAND₂(out,out)</b>"))
    story.append(make_table(
        ["Input A", "Input B", "Expected Y = A·B", "Observed Y"],
        [["0","0","0","0"],["0","1","0","0"],["1","0","0","0"],["1","1","1","1"]],
        col_widths=[3.9*cm, 3.9*cm, 5*cm, 4*cm]
    ))
    story.append(sp(5))
    story.append(body("<b>Table 3 — OR Gate  (Y = A+B)  |  NOT(A)→NAND₂, NOT(B)→NAND₃, NAND₄(out₂,out₃)</b>"))
    story.append(make_table(
        ["Input A", "Input B", "Expected Y = A+B", "Observed Y"],
        [["0","0","0","0"],["0","1","1","1"],["1","0","1","1"],["1","1","1","1"]],
        col_widths=[3.9*cm, 3.9*cm, 5*cm, 4*cm]
    ))
    story.append(sp(5))
    story.append(body("<b>Table 4 — XOR Gate  (Y = A⊕B)  |  4 NAND gates</b>"))
    story.append(make_table(
        ["Input A", "Input B", "Expected Y = A⊕B", "Observed Y"],
        [["0","0","0","0"],["0","1","1","1"],["1","0","1","1"],["1","1","0","0"]],
        col_widths=[3.9*cm, 3.9*cm, 5*cm, 4*cm]
    ))
    story.append(sp(4))

    story.append(section_label("6. Graph / Diagram"))
    story.append(Image(g_logic, width=15*cm, height=10*cm))
    story.append(sp(4))

    story.append(section_label("7. Calculation / Verification"))
    story.append(body("Boolean verification of XOR using De Morgan's theorem:"))
    story.append(formula("Let P = NAND(A, B) = (A·B)'"))
    story.append(formula("Y = NAND(NAND(A,P), NAND(B,P))"))
    story.append(formula("  = [ (A·P)' · (B·P)' ]'"))
    story.append(formula("  = (A·P)'' + (B·P)''   [De Morgan]"))
    story.append(formula("  = A·P + B·P"))
    story.append(formula("  = A·(AB)' + B·(AB)'"))
    story.append(formula("  = A·(A'+B') + B·(A'+B')"))
    story.append(formula("  = AA' + AB' + BA' + BB'"))
    story.append(formula("  = 0 + AB' + A'B + 0 = A⊕B  ✓"))
    story.append(Paragraph("<b>Result:</b> All four truth tables (NOT, AND, OR, XOR) verified successfully "
                           "using only NAND gates (IC 7400). NAND is confirmed as a universal gate.", result_text))
    story.append(sp(4))

    story.append(section_label("8. Error Analysis"))
    story.append(body("This is a digital (binary) experiment — outputs are either logic HIGH (≈ 4.5–5 V) or "
                      "logic LOW (≈ 0–0.4 V) with TTL ICs. There is no continuous measurement error."))
    story.append(body("Possible sources of discrepancy:"))
    rows_e = [["Floating inputs", "Unconnected inputs float to HIGH in TTL — always connect explicitly.",
               "Logic error"],
              ["Fan-out exceeded", "TTL 7400 fan-out = 10; driving >10 inputs can corrupt output.",
               "Logic degradation"],
              ["V_CC deviation", "+5V ± 5% acceptable; beyond degrades logic levels.",
               "Incorrect output"]]
    story.append(make_table(["Error Type", "Cause / Remedy", "Effect"],
                            rows_e, col_widths=[4*cm, 9*cm, 4*cm]))
    story.append(sp(4))

    story.append(section_label("9. Precautions"))
    for p in ["Always connect V_CC (+5V) to pin 14 and GND to pin 7 of IC 7400 before connecting other pins.",
              "Never leave NAND inputs floating (unconnected) in TTL; connect unused inputs to logic HIGH or LOW.",
              "Do not exceed V_CC = 5 V ± 0.25 V for TTL ICs — higher voltages will destroy them.",
              "Ensure the IC is inserted correctly in the breadboard (note the notch for pin 1).",
              "Use a logic probe or LED with 330 Ω series resistor to test outputs; do not short-circuit outputs.",
              "All GNDs of multiple ICs must be connected together (common ground).",
              "When changing input combinations, remove power first or use debounced switches."]:
        story.append(bp(p))
    return story

# ─────────────────────────────────────────────
# PAGE NUMBERING
# ─────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    # Footer bar
    canvas.setFillColor(DARK_BLUE)
    canvas.rect(1.5*cm, 0.8*cm, 18*cm, 0.45*cm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(1.8*cm, 0.93*cm, "BSc Physics — Laboratory Practical Record")
    canvas.drawRightString(19.3*cm, 0.93*cm, f"Page {doc.page}")
    canvas.restoreState()

# ─────────────────────────────────────────────
# BUILD PDF
# ─────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUT, pagesize=A4,
    leftMargin=1.8*cm, rightMargin=1.8*cm,
    topMargin=2*cm, bottomMargin=2*cm
)

story = []
story += make_cover()
story += exp1()
story += exp2()
story += exp3()
story += exp4()
story += exp5()

doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(f"PDF generated: {OUT}")
