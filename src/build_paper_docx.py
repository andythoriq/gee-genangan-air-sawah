"""Generate publication flowchart and Word (.docx) manuscript (1-col or 2-col).

Run with:
    /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 src/build_paper_docx.py
    /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 src/build_paper_docx.py --draft draft-3 --two-column --skip-flowchart
"""

from __future__ import annotations

import argparse
import os
import re
from typing import List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


# ---------------------------------------------------------------------------
# 1. Pipeline Flowchart Generator (Gambar 2)
# ---------------------------------------------------------------------------


def _draw_box(ax, cx, cy, w, h, text, fc, ec, text_color="#111827", fontsize=9.2, bold=False):
    patch = FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0),
        w,
        h,
        boxstyle="round,pad=0.012,rounding_size=0.018",
        facecolor=fc,
        edgecolor=ec,
        linewidth=1.5,
        zorder=3,
    )
    ax.add_patch(patch)
    ax.text(
        cx,
        cy,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        color=text_color,
        linespacing=1.28,
        zorder=4,
    )


def _draw_arrow(ax, x0, y0, x1, y1, color="#374151", lw=1.6, rad=0.0):
    arrow = FancyArrowPatch(
        (x0, y0),
        (x1, y1),
        arrowstyle="-|>,head_length=7.0,head_width=4.0",
        color=color,
        linewidth=lw,
        connectionstyle=f"arc3,rad={rad}",
        zorder=5,
    )
    ax.add_patch(arrow)


def build_flowchart(out_path: str) -> None:
    """Render clean two-branch pipeline diagram (300 DPI) replacing Mermaid."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans"})

    fig, ax = plt.subplots(figsize=(11.5, 9.0), dpi=300)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Background group containers for Phase 1 vs Phase 2
    p1_bg = FancyBboxPatch(
        (0.03, 0.04),
        0.445,
        0.525,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#F0F7FF",
        edgecolor="#2B83BA",
        linewidth=1.2,
        linestyle="--",
        zorder=1,
    )
    p2_bg = FancyBboxPatch(
        (0.525, 0.04),
        0.445,
        0.525,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#F8F5FF",
        edgecolor="#7048E8",
        linewidth=1.2,
        linestyle="--",
        zorder=1,
    )
    ax.add_patch(p1_bg)
    ax.add_patch(p2_bg)

    # Labels anchored toward outer corners so branching arrows pass cleanly in center
    ax.text(
        0.05,
        0.548,
        "FASE 1 — PCD KLASIK (UTAMA)",
        ha="left",
        va="center",
        fontsize=9.2,
        fontweight="bold",
        color="#1864AB",
        zorder=4,
    )
    ax.text(
        0.95,
        0.548,
        "FASE 2 — PEMBANDING ML MULTI-PITA",
        ha="right",
        va="center",
        fontsize=9.2,
        fontweight="bold",
        color="#5F3DC4",
        zorder=4,
    )

    # Title with generous breathing room above top box
    ax.text(
        0.50,
        0.975,
        "Arsitektur Alur Pemrosesan Deteksi Anomali Genangan Sawah — Desa Citrajaya",
        ha="center",
        va="top",
        fontsize=11.5,
        fontweight="bold",
        color="#111827",
    )

    # Shared Preprocessing Stage (note pad=0.012 adds 0.012 around half-height h/2)
    _draw_box(
        ax,
        0.50,
        0.880,
        0.56,
        0.064,
        "Citra Sentinel-2 L2A (S2_SR_HARMONIZED)\nPita B2, B3, B4, B8 (10 m), B11, B12 (20 m → 10 m)",
        fc="#F1F3F5",
        ec="#495057",
        bold=True,
    )
    _draw_box(
        ax,
        0.50,
        0.770,
        0.56,
        0.064,
        "Masker Awan per Piksel: SCL (utama) vs QA60 & Strict\n+ Komposit Median Jendela Kejadian & Referensi",
        fc="#F1F3F5",
        ec="#495057",
    )
    _draw_box(
        ax,
        0.50,
        0.660,
        0.52,
        0.064,
        "Uji Gerbang Cakupan AOI (≥ 50% piksel bebas awan)\nMenolak puncak banjir t1 (0%) & memakai resesi t2",
        fc="#FFF9DB",
        ec="#E67700",
        bold=True,
    )

    _draw_arrow(ax, 0.50, 0.835, 0.50, 0.816, "#495057")
    _draw_arrow(ax, 0.50, 0.725, 0.50, 0.706, "#495057")

    # Left branch: Fase 1 (PCD Klasik)
    x1 = 0.2525
    _draw_box(
        ax,
        x1,
        0.460,
        0.40,
        0.068,
        "Ekstraksi Indeks Air & Delta Multitemporal\nNDWI, MNDWI, ΔNDWI, dan ΔMNDWI",
        fc="#E7F5FF",
        ec="#1971C2",
    )
    _draw_box(
        ax,
        x1,
        0.340,
        0.40,
        0.070,
        "Kalibrasi 121 Ambang (15 Blok Validasi)\nTitik operasi τ = 0,05 + Pembanding Otsu (0,045)",
        fc="#E7F5FF",
        ec="#1971C2",
    )
    _draw_box(
        ax,
        x1,
        0.220,
        0.40,
        0.070,
        "Morfologi Preserve-Linear Path Opening\n17 arah (L = 15 px) + Closing + Pemulihan Mask Awan",
        fc="#D0EBFF",
        ec="#1864AB",
        bold=True,
    )
    _draw_box(
        ax,
        x1,
        0.098,
        0.40,
        0.070,
        "Luas Genangan Geodesik (ha)\n& Kontrol Null-Model (17 Jendela Tenang 2025)",
        fc="#EBFBEE",
        ec="#2B8A3E",
        bold=True,
    )

    # Right branch: Fase 2 (ML Multi-Pita)
    x2 = 0.7475
    _draw_box(
        ax,
        x2,
        0.460,
        0.40,
        0.068,
        "Ekstraksi 10 Fitur Spektral & Indeks\nB2, B3, B4, B8, B11, B12, MNDWI, NDWI, NDVI, ΔMNDWI",
        fc="#F3F0FF",
        ec="#6741D9",
    )
    _draw_box(
        ax,
        x2,
        0.340,
        0.40,
        0.070,
        "Klasifikasi Pembelajaran Mesin Ringan\nK-Means (k=4), CART, & Random Forest (LOPO-CV)",
        fc="#F3F0FF",
        ec="#6741D9",
    )
    _draw_box(
        ax,
        x2,
        0.220,
        0.40,
        0.070,
        "Pembersihan Spasial Seragam\nMorfologi Preserve-Linear (Clean L = 15 px)",
        fc="#E5DBFF",
        ec="#5F3DC4",
    )
    _draw_box(
        ax,
        x2,
        0.098,
        0.40,
        0.070,
        "Evaluasi Fase 1 vs Fase 2 & Peta Prioritas Petani\nBalanced Accuracy, Luas Bersih, & Feature Importance",
        fc="#EBFBEE",
        ec="#2B8A3E",
        fontsize=8.8,
        bold=True,
    )

    # Branching arrows from gate to top box of both tracks (passing right of Fase 1 label / left of Fase 2 label)
    _draw_arrow(ax, 0.39, 0.615, 0.33, 0.508, "#1971C2", rad=-0.06)
    _draw_arrow(ax, 0.61, 0.615, 0.67, 0.508, "#6741D9", rad=0.06)

    # Vertical arrows within Fase 1
    _draw_arrow(ax, x1, 0.413, x1, 0.388, "#1971C2")
    _draw_arrow(ax, x1, 0.292, x1, 0.268, "#1971C2")
    _draw_arrow(ax, x1, 0.172, x1, 0.146, "#2B8A3E")

    # Vertical arrows within Fase 2
    _draw_arrow(ax, x2, 0.413, x2, 0.388, "#6741D9")
    _draw_arrow(ax, x2, 0.292, x2, 0.268, "#6741D9")
    _draw_arrow(ax, x2, 0.172, x2, 0.146, "#2B8A3E")

    # Bidirectional dashed comparison link between bottom boxes
    ax.annotate(
        "",
        xy=(0.534, 0.098),
        xytext=(0.466, 0.098),
        arrowprops=dict(arrowstyle="<->", color="#2B8A3E", lw=1.5, ls="--"),
        zorder=5,
    )

    fig.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.01)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 2. OMML Equation Helpers
# ---------------------------------------------------------------------------


def _m(tag: str) -> str:
    return f"{{{M_NS}}}{tag}"


def _m_el(tag: str, *children):
    el = OxmlElement(f"m:{tag}")
    for c in children:
        if c is not None:
            el.append(c)
    return el


def _mr(text: str, italic: bool = True):
    r = OxmlElement("m:r")
    if not italic:
        rPr = OxmlElement("m:rPr")
        sty = OxmlElement("m:sty")
        sty.set(qn("m:val"), "p")
        rPr.append(sty)
        r.append(rPr)
    w_rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Cambria Math")
    rFonts.set(qn("w:hAnsi"), "Cambria Math")
    w_rPr.append(rFonts)
    r.append(w_rPr)
    t = OxmlElement("m:t")
    if text.startswith(" ") or text.endswith(" "):
        t.set(qn("xml:space"), "preserve")
    t.text = text
    r.append(t)
    return r


def _me(*items):
    return _m_el("e", *items)


def _mfrac(num_items, den_items):
    num = _m_el("num", *num_items)
    den = _m_el("den", *den_items)
    return _m_el("f", num, den)


def _msub(base_items, sub_items):
    e = _m_el("e", *base_items)
    sub = _m_el("sub", *sub_items)
    return _m_el("sSub", e, sub)


def _msup(base_items, sup_items):
    e = _m_el("e", *base_items)
    sup = _m_el("sup", *sup_items)
    return _m_el("sSup", e, sup)


def _msubsup(base_items, sub_items, sup_items):
    e = _m_el("e", *base_items)
    sub = _m_el("sub", *sub_items)
    sup = _m_el("sup", *sup_items)
    return _m_el("sSubSup", e, sub, sup)


def _mdelim(beg: str, end: str, *items):
    dPr = OxmlElement("m:dPr")
    begChr = OxmlElement("m:begChr")
    begChr.set(qn("m:val"), beg)
    endChr = OxmlElement("m:endChr")
    endChr.set(qn("m:val"), end)
    dPr.append(begChr)
    dPr.append(endChr)
    return _m_el("d", dPr, _m_el("e", *items))


def _mnary(op_char: str, sub_items, body_items):
    nPr = OxmlElement("m:naryPr")
    chr_el = OxmlElement("m:chr")
    chr_el.set(qn("m:val"), op_char)
    lim = OxmlElement("m:limLoc")
    lim.set(qn("m:val"), "subSup")
    supHide = OxmlElement("m:supHide")
    supHide.set(qn("m:val"), "1")
    nPr.append(chr_el)
    nPr.append(lim)
    nPr.append(supHide)
    return _m_el("nary", nPr, _m_el("sub", *sub_items), _m_el("sup"), _m_el("e", *body_items))


def _omath_para(*items):
    omath = _m_el("oMath", *items)
    jc = OxmlElement("m:jc")
    jc.set(qn("m:val"), "center")
    paraPr = _m_el("oMathParaPr", jc)
    return _m_el("oMathPara", paraPr, omath)


def build_omml_equation(eq_index: int):
    """Build verified native Word OMML display equation for Eq (1)..(8)."""
    if eq_index == 1:
        # V_SCL(p) = 𝟙[SCL(p) ∉ {3, 8, 9, 10, 11}]
        return _omath_para(
            _msub([_mr("V")], [_mr("SCL", False)]),
            _mdelim("(", ")", _mr("p")),
            _mr(" = ", False),
            _mr("𝟙", False),
            _mdelim(
                "[",
                "]",
                _mr("SCL", False),
                _mdelim("(", ")", _mr("p")),
                _mr(" ∉ ", False),
                _mdelim("{", "}", _mr("3, 8, 9, 10, 11", False)),
            ),
        )
    if eq_index == 2:
        # NDWI = (B_3 - B_8)/(B_3 + B_8),  MNDWI = (B_3 - B_11)/(B_3 + B_11)
        b3 = _msub([_mr("B")], [_mr("3", False)])
        b8 = _msub([_mr("B")], [_mr("8", False)])
        b11 = _msub([_mr("B")], [_mr("11", False)])
        b3_b = _msub([_mr("B")], [_mr("3", False)])
        b8_b = _msub([_mr("B")], [_mr("8", False)])
        b3_c = _msub([_mr("B")], [_mr("3", False)])
        b11_b = _msub([_mr("B")], [_mr("11", False)])
        b3_d = _msub([_mr("B")], [_mr("3", False)])
        return _omath_para(
            _mr("NDWI", False),
            _mr(" = ", False),
            _mfrac([b3, _mr(" − ", False), b8], [b3_b, _mr(" + ", False), b8_b]),
            _mr(",    ", False),
            _mr("MNDWI", False),
            _mr(" = ", False),
            _mfrac([b3_c, _mr(" − ", False), b11], [b3_d, _mr(" + ", False), b11_b]),
        )
    if eq_index == 3:
        # ΔMNDWI(p) = MNDWI_{t_ev}(p) - MNDWI_{t_ref}(p)
        t_ev = _msub([_mr("t")], [_mr("ev", False)])
        t_ref = _msub([_mr("t")], [_mr("ref", False)])
        return _omath_para(
            _mr("ΔMNDWI", False),
            _mdelim("(", ")", _mr("p")),
            _mr(" = ", False),
            _msub([_mr("MNDWI", False)], [t_ev]),
            _mdelim("(", ")", _mr("p")),
            _mr(" − ", False),
            _msub([_mr("MNDWI", False)], [t_ref]),
            _mdelim("(", ")", _mr("p")),
        )
    if eq_index == 4:
        # σ_B^2(τ) = ω_0(τ) ω_1(τ) [μ_0(τ) - μ_1(τ)]^2
        return _omath_para(
            _msubsup([_mr("σ")], [_mr("B", False)], [_mr("2", False)]),
            _mdelim("(", ")", _mr("τ")),
            _mr(" = ", False),
            _msub([_mr("ω")], [_mr("0", False)]),
            _mdelim("(", ")", _mr("τ")),
            _mr(" ", False),
            _msub([_mr("ω")], [_mr("1", False)]),
            _mdelim("(", ")", _mr("τ")),
            _mr(" ", False),
            _msup(
                [
                    _mdelim(
                        "[",
                        "]",
                        _msub([_mr("μ")], [_mr("0", False)]),
                        _mdelim("(", ")", _mr("τ")),
                        _mr(" − ", False),
                        _msub([_mr("μ")], [_mr("1", False)]),
                        _mdelim("(", ")", _mr("τ")),
                    )
                ],
                [_mr("2", False)],
            ),
        )
    if eq_index == 5:
        # K_{L,θ}(u, v) = 𝟙[|u sin θ − v cos θ| ≤ 0,5],  u, v ∈ {−(L−1)/2, ..., (L−1)/2}
        return _omath_para(
            _msub([_mr("K")], [_mr("L,θ")]),
            _mdelim("(", ")", _mr("u, v")),
            _mr(" = ", False),
            _mr("𝟙", False),
            _mdelim(
                "[",
                "]",
                _mdelim("|", "|", _mr("u "), _mr("sin", False), _mr(" θ − v "), _mr("cos", False), _mr(" θ")),
                _mr(" ≤ 0,5", False),
            ),
            _mr(",   u, v ∈ ", False),
            _mdelim(
                "{",
                "}",
                _mr("−", False),
                _mfrac([_mr("L − 1")], [_mr("2", False)]),
                _mr(", …, ", False),
                _mfrac([_mr("L − 1")], [_mr("2", False)]),
            ),
        )
    if eq_index == 6:
        # preserve(M_0) = (⋃_{θ ∈ Θ} (M_0 ⊕ D_1) ∘ K_{L,θ}) ⊖ D_1
        m0_a = _msub([_mr("M")], [_mr("0", False)])
        d1_a = _msub([_mr("D")], [_mr("1", False)])
        k_lt = _msub([_mr("K")], [_mr("L,θ")])
        m0_b = _msub([_mr("M")], [_mr("0", False)])
        d1_b = _msub([_mr("D")], [_mr("1", False)])
        return _omath_para(
            _mr("preserve", False),
            _mdelim("(", ")", m0_a),
            _mr(" = ", False),
            _mdelim(
                "(",
                ")",
                _mnary(
                    "⋃",
                    [_mr("θ ∈ Θ")],
                    [_mdelim("(", ")", m0_b, _mr(" ⊕ ", False), d1_a), _mr(" ∘ ", False), k_lt],
                ),
            ),
            _mr(" ⊖ ", False),
            d1_b,
        )
    if eq_index == 7:
        # M_clean = ((preserve(M_0) ⊕ D_1) ⊖ D_1) ⊙ mask(M_0)
        return _omath_para(
            _msub([_mr("M")], [_mr("clean", False)]),
            _mr(" = ", False),
            _mdelim(
                "(",
                ")",
                _mdelim(
                    "(",
                    ")",
                    _mr("preserve", False),
                    _mdelim("(", ")", _msub([_mr("M")], [_mr("0", False)])),
                    _mr(" ⊕ ", False),
                    _msub([_mr("D")], [_mr("1", False)]),
                ),
                _mr(" ⊖ ", False),
                _msub([_mr("D")], [_mr("1", False)]),
            ),
            _mr(" ⊙ ", False),
            _mr("mask", False),
            _mdelim("(", ")", _msub([_mr("M")], [_mr("0", False)])),
        )
    if eq_index == 8:
        # Recall = TP/(TP+FN), Specificity = TN/(TN+FP), Balanced Accuracy = (Recall+Specificity)/2
        return _omath_para(
            _mr("Recall", False),
            _mr(" = ", False),
            _mfrac([_mr("TP", False)], [_mr("TP + FN", False)]),
            _mr(",   ", False),
            _mr("Specificity", False),
            _mr(" = ", False),
            _mfrac([_mr("TN", False)], [_mr("TN + FP", False)]),
            _mr(",   ", False),
            _mr("Balanced Accuracy", False),
            _mr(" = ", False),
            _mfrac([_mr("Recall + Specificity", False)], [_mr("2", False)]),
        )
    raise ValueError(f"Unsupported eq_index: {eq_index}")


# ---------------------------------------------------------------------------
# 3. Inline Markdown + Inline Math Cleaner / Renderer
# ---------------------------------------------------------------------------

LATEX_REPLACEMENTS = [
    (r"\text{--}", "–"),
    (r"\ge", "≥"),
    (r"\le", "≤"),
    (r"\approx", "≈"),
    (r"\sim", "∼"),
    (r"\pm", "±"),
    (r"\notin", "∉"),
    (r"\in", "∈"),
    (r"\land", "∧"),
    (r"\oplus", "⊕"),
    (r"\ominus", "⊖"),
    (r"\circ", "∘"),
    (r"\odot", "⊙"),
    (r"\Delta", "Δ"),
    (r"\Theta", "Θ"),
    (r"\theta", "θ"),
    (r"\tau", "τ"),
    (r"\kappa", "κ"),
    (r"\omega", "ω"),
    (r"\mu", "μ"),
    (r"\sigma", "σ"),
    (r"\sin", "sin"),
    (r"\cos", "cos"),
    (r"\bigcup", "⋃"),
    (r"\%", "%"),
    (r"\,", " "),
    (r"\quad", "  "),
    (r"\qquad", "    "),
    (r"{,}", ","),
    (r"\,", " "),
]


def _render_math_inline(para, expr: str, base_pt: float, force_bold: bool = False, force_italic: bool = False):
    """Render inline $...$ LaTeX cleanly as styled runs + true Word sub/superscripts."""
    s = expr.strip()
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbb\{([^}]*)\}", r"\1", s)
    for k, v in LATEX_REPLACEMENTS:
        s = s.replace(k, v)
    s = s.replace(r"^\circ", "°")
    s = s.replace("{", "").replace("}", "")
    s = s.replace("\\", "")
    # Clean spacing around comparison symbols
    s = re.sub(r"\s+", " ", s)

    # Split into normal vs _sub / ^sup tokens
    pattern = re.compile(r"(_[A-Za-z0-9,θ]+|\^[A-Za-z0-9°]+)")
    pos = 0
    for m in pattern.finditer(s):
        if m.start() > pos:
            r = para.add_run(s[pos : m.start()])
            _style_run(r, base_pt, bold=force_bold, italic=force_italic)
        tok = m.group(0)
        r = para.add_run(tok[1:])
        _style_run(r, base_pt, bold=force_bold, italic=force_italic)
        if tok.startswith("_"):
            r.font.subscript = True
        else:
            r.font.superscript = True
        pos = m.end()
    if pos < len(s):
        r = para.add_run(s[pos:])
        _style_run(r, base_pt, bold=force_bold, italic=force_italic)


def _style_run(run, pt: float, bold: bool = False, italic: bool = False, color: RGBColor | None = None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(pt)
    if bold:
        run.bold = True
    if italic:
        run.italic = True
    if color is not None:
        run.font.color.rgb = color


def add_inline_formatted(para, text: str, base_pt: float = 11.0, bold: bool = False, italic: bool = False, color: RGBColor | None = None):
    """Parse **bold**, *italic*, `code`, and $math$ recursively with zero leaked markup."""
    clean = text.replace(r"\%", "%")
    # Allow single *italic* inside **bold ... *italic* ...** via negative lookahead on **
    token_re = re.compile(r"(\$[^$]+\$|\*\*(?:(?!\*\*).)+\*\*|`[^`]+`|\*[^*]+\*)")
    pos = 0
    for m in token_re.finditer(clean):
        if m.start() > pos:
            r = para.add_run(clean[pos : m.start()])
            _style_run(r, base_pt, bold=bold, italic=italic, color=color)
        tok = m.group(0)
        if tok.startswith("$") and tok.endswith("$"):
            _render_math_inline(para, tok[1:-1], base_pt, force_bold=bold, force_italic=italic)
        elif tok.startswith("**") and tok.endswith("**"):
            add_inline_formatted(para, tok[2:-2], base_pt=base_pt, bold=True, italic=italic, color=color)
        elif tok.startswith("`") and tok.endswith("`"):
            # Render code terms cleanly in plain/roman Times New Roman without backticks
            add_inline_formatted(para, tok[1:-1], base_pt=base_pt, bold=bold, italic=italic, color=color)
        elif tok.startswith("*") and tok.endswith("*"):
            add_inline_formatted(para, tok[1:-1], base_pt=base_pt, bold=bold, italic=True, color=color)
        pos = m.end()
    if pos < len(clean):
        r = para.add_run(clean[pos:])
        _style_run(r, base_pt, bold=bold, italic=italic, color=color)


# ---------------------------------------------------------------------------
# 4. DOCX Document Styling Helpers
# ---------------------------------------------------------------------------


def _set_cell_shading(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_booktabs_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="10" w:space="0" w:color="1F4E79"/>'
        '<w:bottom w:val="single" w:sz="10" w:space="0" w:color="1F4E79"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>'
        '<w:left w:val="none"/>'
        '<w:right w:val="none"/>'
        '<w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def _set_borderless(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:bottom w:val="none"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def _add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("Halaman ")
    _style_run(r1, 9.0, color=RGBColor(0x55, 0x55, 0x55))
    fld1 = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld1)


def _apply_section_page(section, two_col_mode: bool):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    if two_col_mode:
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.2)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(2.0)
    else:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)


def _set_section_columns(section, num_cols: int, space_cm: float = 0.7):
    sectPr = section._sectPr
    for existing in sectPr.findall(qn("w:cols")):
        sectPr.remove(existing)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(num_cols))
    if num_cols > 1:
        # 1 cm = 567 twips
        cols.set(qn("w:space"), str(int(round(space_cm * 567))))
        cols.set(qn("w:equalWidth"), "1")
    sectPr.append(cols)


def _switch_columns(doc: Document, state: dict, target_cols: int):
    if not state["two_col_mode"] or state["cols"] == target_cols:
        return
    sec = doc.add_section(WD_SECTION.CONTINUOUS)
    # Shrink the carrier paragraph added right before the continuous break
    carrier = doc.paragraphs[-1]
    carrier.paragraph_format.space_before = Pt(0)
    carrier.paragraph_format.space_after = Pt(0)
    carrier.paragraph_format.line_spacing = 1.0
    r = carrier.add_run()
    r.font.size = Pt(1)

    _apply_section_page(sec, two_col_mode=True)
    _set_section_columns(sec, target_cols)
    sec.footer.is_linked_to_previous = True
    state["cols"] = target_cols


def _set_omml_font_size(omath_para, font_pt: float):
    half_pts = str(int(round(font_pt * 2)))
    for rPr in omath_para.findall(f".//{{{W_NS}}}rPr"):
        for tag in ("sz", "szCs"):
            existing = rPr.find(qn(f"w:{tag}"))
            if existing is not None:
                rPr.remove(existing)
            el = OxmlElement(f"w:{tag}")
            el.set(qn("w:val"), half_pts)
            rPr.append(el)


def _add_equation_row(doc: Document, eq_idx: int, state: dict):
    # Eq (5) and Eq (8) are wide multi-term equations -> full 1-column width in 2-col layout
    wide_eq = eq_idx in (5, 8)
    if state["two_col_mode"]:
        _switch_columns(doc, state, 1 if wide_eq else 2)
        in_two_col = not wide_eq
    else:
        in_two_col = False

    c0_cm, c1_cm = (6.95, 1.20) if in_two_col else (15.30 if state["two_col_mode"] else 14.30, 1.70)
    eq_pt = 9.2 if in_two_col else 10.5

    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_borderless(tbl)

    c0, c1 = tbl.rows[0].cells
    c0.width = Cm(c0_cm)
    c1.width = Cm(c1_cm)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    _set_cell_margins(c0, top=30, bottom=30, left=0, right=0)
    _set_cell_margins(c1, top=30, bottom=30, left=0, right=0)

    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))

    om = build_omml_equation(eq_idx)
    _set_omml_font_size(om, eq_pt)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(2)
    p0.paragraph_format.space_after = Pt(4)
    p0._p.append(om)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(4)
    r = p1.add_run(f"({eq_idx})")
    _style_run(r, 9.5 if in_two_col else 10.5)


def _split_md_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def _add_markdown_table(doc: Document, rows: List[List[str]], alignments: List[str]):
    ncols = len(rows[0])
    tbl = doc.add_table(rows=len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = True
    _set_booktabs_borders(tbl)

    # Compact font for wide 14-column Tabel 3
    font_pt = 8.0 if ncols >= 12 else (8.8 if ncols >= 7 else 9.5)

    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if r_idx == 0:
            trPr.append(OxmlElement("w:tblHeader"))

        for c_idx in range(ncols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_margins(cell, top=45, bottom=45, left=55, right=55)
            if r_idx == 0:
                _set_cell_shading(cell, "D9E2F3")
            elif r_idx % 2 == 0:
                _set_cell_shading(cell, "F8FAFC")

            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            align = alignments[c_idx] if c_idx < len(alignments) else "left"
            if r_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if align != "left" else WD_ALIGN_PARAGRAPH.LEFT
            elif align == "right":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            elif align == "center":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

            add_inline_formatted(
                p,
                val,
                base_pt=font_pt,
                bold=(r_idx == 0),
                color=RGBColor(0x0F, 0x2C, 0x59) if r_idx == 0 else None,
            )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def _add_image_block(doc: Document, md_dir: str, rel_path: str, state: dict):
    img_path = os.path.normpath(os.path.join(md_dir, rel_path))
    if not os.path.isfile(img_path):
        raise FileNotFoundError(f"Missing image referenced in markdown: {img_path}")
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    aspect = w_px / max(1, h_px)

    if state["two_col_mode"]:
        # Portrait single-map screenshots fit naturally inside 1 column (8.15 cm);
        # multi-panel charts & wide maps break out cleanly to full 1-column width (17.0 cm).
        if aspect < 1.05:
            _switch_columns(doc, state, 2)
            target_w_cm = 7.8
        else:
            _switch_columns(doc, state, 1)
            base = os.path.basename(img_path)
            if base.startswith("fig1_"):
                target_w_cm = 12.8
            elif base.startswith("fig2_"):
                target_w_cm = 15.8
            else:
                target_w_cm = 16.5
    else:
        target_w_cm = 15.6 if aspect >= 1.15 else 10.2

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(img_path, width=Cm(target_w_cm))


def _add_bottom_divider(para):
    pPr = para._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        '<w:bottom w:val="single" w:sz="6" w:space="6" w:color="CBD5E1"/>'
        "</w:pBdr>"
    )
    pPr.append(pBdr)


# ---------------------------------------------------------------------------
# 5. Markdown -> DOCX Compiler
# ---------------------------------------------------------------------------


def build_docx(md_path: str, out_docx: str, two_col_mode: bool = False) -> None:
    md_dir = os.path.dirname(os.path.abspath(md_path))
    with open(md_path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()

    sec = doc.sections[0]
    _apply_section_page(sec, two_col_mode=two_col_mode)
    _set_section_columns(sec, 1)
    _add_page_number_footer(sec)

    body_pt = 10.0 if two_col_mode else 11.0
    body_leading = 1.12 if two_col_mode else 1.15

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(body_pt)

    state = {"two_col_mode": two_col_mode, "cols": 1}
    eq_counter = 0
    in_references = False
    in_abstract = False
    entered_body = False
    just_finished_table = False
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Display equation $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            eq_counter += 1
            _add_equation_row(doc, eq_counter, state)
            just_finished_table = False
            i += 1
            continue

        # Markdown image ![alt](path) followed optionally by caption line *Gambar ...*
        img_m = re.match(r"^!\[[^\]]*\]\(([^)]+)\)$", stripped)
        if img_m:
            _add_image_block(doc, md_dir, img_m.group(1), state)
            just_finished_table = False
            i += 1
            if i < n and lines[i].strip().startswith("*Gambar "):
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cap.paragraph_format.space_before = Pt(0)
                cap.paragraph_format.space_after = Pt(7 if two_col_mode else 8)
                cap.paragraph_format.line_spacing = 1.08
                add_inline_formatted(cap, lines[i].strip(), base_pt=9.0 if two_col_mode else 9.5)
                i += 1
            continue

        # Markdown table block
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            if two_col_mode:
                _switch_columns(doc, state, 1)
            header = _split_md_row(lines[i])
            sep_cells = _split_md_row(lines[i + 1])
            alignments = []
            for s in sep_cells:
                if s.startswith(":") and s.endswith(":"):
                    alignments.append("center")
                elif s.endswith(":"):
                    alignments.append("right")
                else:
                    alignments.append("left")
            table_rows = [header]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                table_rows.append(_split_md_row(lines[i]))
                i += 1
            _add_markdown_table(doc, table_rows, alignments)
            just_finished_table = True
            continue

        # Headings
        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.15
            add_inline_formatted(p, stripped[2:].strip(), base_pt=14.0, bold=True, color=RGBColor(0x0F, 0x2C, 0x59))
            just_finished_table = False
            i += 1
            continue

        if stripped.startswith("**English Title:**"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(9)
            p.paragraph_format.line_spacing = 1.15
            add_inline_formatted(p, stripped, base_pt=10.5 if two_col_mode else 11.0)
            just_finished_table = False
            i += 1
            continue

        if stripped.startswith("## "):
            title = stripped[3:].strip()
            in_references = title == "Daftar Pustaka"
            in_abstract = title in ("Abstrak", "Abstract")
            if not in_abstract:
                entered_body = True
            if two_col_mode:
                _switch_columns(doc, state, 1 if in_abstract else 2)
            p = doc.add_paragraph()
            if in_abstract and two_col_mode:
                p.paragraph_format.left_indent = Cm(0.4)
                p.paragraph_format.right_indent = Cm(0.4)
            p.paragraph_format.space_before = Pt(10 if two_col_mode else 12)
            p.paragraph_format.space_after = Pt(3.5 if two_col_mode else 4)
            p.paragraph_format.keep_with_next = True
            add_inline_formatted(
                p,
                title,
                base_pt=11.0 if two_col_mode else 12.0,
                bold=True,
                color=RGBColor(0x0F, 0x2C, 0x59),
            )
            just_finished_table = False
            i += 1
            continue

        if stripped.startswith("### "):
            if two_col_mode and entered_body:
                _switch_columns(doc, state, 2)
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8 if two_col_mode else 9)
            p.paragraph_format.space_after = Pt(2.5 if two_col_mode else 3)
            p.paragraph_format.keep_with_next = True
            add_inline_formatted(p, stripped[4:].strip(), base_pt=10.2 if two_col_mode else 11.0, bold=True)
            just_finished_table = False
            i += 1
            continue

        if stripped.startswith("#### "):
            if two_col_mode and entered_body:
                _switch_columns(doc, state, 2)
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(5 if two_col_mode else 6)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            add_inline_formatted(p, stripped[5:].strip(), base_pt=10.0 if two_col_mode else 11.0, bold=True, italic=True)
            just_finished_table = False
            i += 1
            continue

        # Table title lines (**Tabel X.** ...) stay in 1-col with their table
        if stripped.startswith("**Tabel "):
            if two_col_mode:
                _switch_columns(doc, state, 1)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            add_inline_formatted(p, stripped, base_pt=9.5 if two_col_mode else 10.0)
            just_finished_table = False
            i += 1
            continue

        # Bullet list (- ...)
        if stripped.startswith("- "):
            if two_col_mode and entered_body:
                _switch_columns(doc, state, 2)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.45 if two_col_mode else 0.6)
            p.paragraph_format.first_line_indent = Cm(-0.25 if two_col_mode else -0.3)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2.5 if two_col_mode else 3)
            p.paragraph_format.line_spacing = body_leading
            add_inline_formatted(p, "• " + stripped[2:].strip(), base_pt=body_pt)
            just_finished_table = False
            i += 1
            continue

        # Numbered list (1. ... / 2. ...)
        num_m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if num_m:
            if two_col_mode and entered_body:
                _switch_columns(doc, state, 2)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.5 if two_col_mode else 0.65)
            p.paragraph_format.first_line_indent = Cm(-0.35 if two_col_mode else -0.45)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2.5 if two_col_mode else 3)
            p.paragraph_format.line_spacing = body_leading
            add_inline_formatted(p, f"{num_m.group(1)}. {num_m.group(2)}", base_pt=body_pt)
            just_finished_table = False
            i += 1
            continue

        # Reference entries ([1] ...)
        if in_references and re.match(r"^\[\d+\]\s+", stripped):
            if two_col_mode:
                _switch_columns(doc, state, 2)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.6 if two_col_mode else 0.75)
            p.paragraph_format.first_line_indent = Cm(-0.6 if two_col_mode else -0.75)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2.5 if two_col_mode else 3)
            p.paragraph_format.line_spacing = 1.08 if two_col_mode else 1.10
            add_inline_formatted(p, stripped, base_pt=9.0 if two_col_mode else 9.8)
            just_finished_table = False
            i += 1
            continue

        # Normal body / abstract / keyword / note paragraph
        is_table_note = stripped.startswith("*Catatan:") and just_finished_table
        if two_col_mode and entered_body and not is_table_note:
            _switch_columns(doc, state, 2)

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if in_abstract and two_col_mode:
            p.paragraph_format.left_indent = Cm(0.4)
            p.paragraph_format.right_indent = Cm(0.4)
        p.paragraph_format.line_spacing = 1.10 if in_abstract else body_leading
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5 if in_abstract else (3.5 if two_col_mode else 4))
        if is_table_note:
            pt_size = 9.0 if two_col_mode else 10.0
        elif in_abstract:
            pt_size = 9.5 if two_col_mode else 10.0
        else:
            pt_size = body_pt
        add_inline_formatted(p, stripped, base_pt=pt_size)
        if two_col_mode and stripped.startswith("**Keywords:**"):
            _add_bottom_divider(p)
        just_finished_table = False
        i += 1

    if eq_counter != 8:
        raise RuntimeError(f"Expected 8 display equations, parsed {eq_counter}")

    doc.save(out_docx)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build flowchart and DOCX paper bundle.")
    parser.add_argument("--draft", default="draft-2", help="Subfolder inside docs/paper-draft/ (e.g. draft-2, draft-3)")
    parser.add_argument("--two-column", action="store_true", help="Use 2-column journal layout for body text & 1-col for abstract/wide elements")
    parser.add_argument("--skip-flowchart", action="store_true", help="Reuse existing fig2_pipeline_architecture.png without regenerating")
    args = parser.parse_args()

    draft_dir = os.path.join(REPO_ROOT, "docs", "paper-draft", args.draft)
    md_path = os.path.join(draft_dir, "draft-artikel-pcd.md")
    docx_path = os.path.join(draft_dir, "laporan-artikel-pcd.docx")
    flowchart_path = os.path.join(draft_dir, "figures", "fig2_pipeline_architecture.png")

    if not args.skip_flowchart or not os.path.isfile(flowchart_path):
        build_flowchart(flowchart_path)
        print("Generated flowchart:", flowchart_path)
    else:
        print("Reusing flowchart:", flowchart_path)

    if os.path.isfile(md_path):
        build_docx(md_path, docx_path, two_col_mode=args.two_column)
        print("Generated DOCX:", docx_path, "(2-col)" if args.two_column else "(1-col)")
    else:
        print("Markdown not found, skipped DOCX:", md_path)


if __name__ == "__main__":
    main()
