#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 EDSDI contributors
"""Render 256x256 PNG icons from the ED master SVG without Inkscape.

The SVG is edited as XML (text, font size, visible colour layer) and then
rasterised in-process with resvg (pip install resvg-py).
"""
import argparse, csv, re, sys
from pathlib import Path
import xml.etree.ElementTree as ET

try:
    import resvg_py
except ImportError:
    print("ERROR: resvg-py is not installed. Run: python -m pip install resvg-py", file=sys.stderr)
    raise SystemExit(1)

SVG="http://www.w3.org/2000/svg"
NSINK="http://www.inkscape.org/namespaces/inkscape"
XLINK="http://www.w3.org/1999/xlink"
LAYERS={"amber":"layer-amber","dark-amber":"layer-darkamber","blue":"layer-blue","dark-blue":"layer-darkblue","red":"layer-red","dark-red":"layer-darkred"}
SIZE=256

ET.register_namespace("",SVG); ET.register_namespace("inkscape",NSINK)
ET.register_namespace("sodipodi","http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd")
ET.register_namespace("xlink",XLINK)

def die(msg):
    print(f"ERROR: {msg}", file=sys.stderr); raise SystemExit(1)

def el(root, ident):
    x=root.find(f".//*[@id='{ident}']")
    if x is None: die(f"Element '{ident}' not found in template.")
    return x

def set_text(root, ident, text, size):
    x=el(root,ident); x.text=text; x.set("font-size",str(size))

def set_visibility(root, active):
    for color, ident in LAYERS.items():
        x=el(root,ident)
        parts={}
        for p in x.get("style","").split(";"):
            if ":" in p:
                k,v=p.split(":",1); parts[k.strip()]=v.strip()
        if color==active: parts.pop("display",None)
        else: parts["display"]="none"
        x.set("style",";".join(f"{k}:{v}" for k,v in parts.items()))

def safe_name(s):
    s=s.strip()
    s=re.sub(r'[<>:"/\\\\|?*]','_',s).rstrip(". ")
    return s or "icon"

def render(svg_text, png, font_files):
    """Render and write the PNG. Returns 'written', 'unchanged' or 'locked'."""
    try:
        data=bytes(resvg_py.svg_to_bytes(svg_string=svg_text,width=SIZE,height=SIZE,
                                         dpi=96,  # template size is in mm; dpi=0 would make it 0px
                                         font_files=font_files or None))
    except ValueError as e: die(f"Rendering failed for {png.name}: {e}")
    try:
        if png.read_bytes()==data: return "unchanged"
    except OSError: pass  # missing or unreadable: try to write it
    try: png.write_bytes(data)
    except PermissionError:
        # Typically the Stream Deck plugin has the icon open while it is displayed.
        print(f"WARNING: {png} is in use by another program, skipped.", file=sys.stderr)
        return "locked"
    return "written"

def main():
    ap=argparse.ArgumentParser(description="Render 256x256 PNGs from the ED master SVG (no Inkscape needed).")
    ap.add_argument("--template",required=True,type=Path)
    ap.add_argument("--csv",required=True,type=Path)
    ap.add_argument("--output",type=Path,default=Path("output"))
    ap.add_argument("--font",action="append",type=Path,default=[],
                    help="Extra font file (e.g. EUROCAPS.TTF) if it is not installed system-wide. Repeatable.")
    ap.add_argument("--keep-svg",action="store_true")
    a=ap.parse_args()
    if not a.template.is_file(): die(f"Template not found: {a.template}")
    if not a.csv.is_file(): die(f"CSV not found: {a.csv}")
    for f in a.font:
        if not f.is_file(): die(f"Font not found: {f}")
    fonts=[str(f) for f in a.font]
    a.output.mkdir(parents=True,exist_ok=True)
    data=a.template.read_bytes()
    try: ET.fromstring(data)
    except ET.ParseError as e: die(f"Invalid SVG/XML: {e}")
    with a.csv.open("r",encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    counts={"written":0,"unchanged":0,"locked":0}; locked=[]
    required={"filename","label1","label2","action","label1_size","label2_size","action_size"}
    for n,row in enumerate(rows,2):
        missing=required-set(row)
        if missing: die(f"CSV line {n}: missing {sorted(missing)}")
        for k in ("label1_size","label2_size","action_size"):
            try:
                if float(row[k])<=0: raise ValueError
            except ValueError: die(f"CSV line {n}: {k} must be a positive number")
        name=safe_name(row["filename"])
        for color in LAYERS:
            root=ET.fromstring(data)
            set_text(root,"label1",row["label1"],row["label1_size"])
            set_text(root,"label2",row["label2"],row["label2_size"])
            set_text(root,"action",row["action"],row["action_size"])
            set_visibility(root,color)
            svg_text=ET.tostring(root,encoding="unicode")
            png=a.output/f"{name}_{color}.png"
            status=render(svg_text,png,fonts)
            counts[status]+=1
            if status=="locked": locked.append(png)
            if a.keep_svg: (a.output/f"{name}_{color}.svg").write_text(svg_text,encoding="utf-8")
            if status=="written": print(png)
    print(f"Done. {counts['written']} written, {counts['unchanged']} unchanged, {counts['locked']} skipped (in use).")
    if locked:
        print("Close the Stream Deck software (or the Elite Dangerous plugin) and run again to update:", file=sys.stderr)
        for p in locked: print(f"  {p}", file=sys.stderr)
        raise SystemExit(2)

if __name__=="__main__": main()
