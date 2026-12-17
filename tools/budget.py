"""budget.py: which parts a model may use, for the checks and the export.

A set model (the usual kind) may use its set's parts, up to the set's quantities: inventory.json
beside the model.

A free model has "free": true in meta.json and no set. It may use any part in palette.md, plus any
part listed in meta.json "extra_parts" that the checker can verify, in any colour Studio's element
list has for that part (via the part index). That list holds LEGO's element numbers, which miss some
older colours: after checking BrickLink sells it, allow one with "part:colour" in extra_parts, like
"3065:4". meta.json "colors" (LDraw colour codes) narrows the colours if it is not empty. There is no limit on quantity: the export writes a shopping
list instead.
"""
import json, os
import _env

INDEX = os.path.join(_env.TOOLS, "checker", "data", "part-index.json")


def _index():
    if not os.path.exists(INDEX):
        import index
        print("part index missing: building it (once, about a minute)")
        index.build()
    return {r["part"]: r for r in json.load(open(INDEX))}


class Budget:
    def __init__(self, model_dir):
        self.dir = model_dir
        meta_path = os.path.join(model_dir, "meta.json")
        self.meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
        self.free = bool(self.meta.get("free"))
        if self.free:
            import index
            self.idx = _index()
            self.palette = {p for p, _, _ in index.palette_rows()}
            ex = [str(p).lower().split(":") for p in self.meta.get("extra_parts", [])]
            self.extra = {e[0] for e in ex}
            self.extra_color = {(e[0], int(e[1])) for e in ex if len(e) > 1}
            self.colors = set(self.meta.get("colors") or [])
        else:
            self.inv = {(i["part"], i["color"]): i for i in json.load(open(os.path.join(model_dir, "inventory.json")))}

    def over(self, used):
        """Problems with the parts used ({(part, colour): count}), as messages. Empty means fine."""
        if not self.free:
            return [f"{k[0]} colour {k[1]}: used {n}, have {self.inv[k]['qty'] if k in self.inv else 0}"
                    for k, n in used.items() if n > (self.inv[k]["qty"] if k in self.inv else 0)]
        out = []
        for (part, color), n in sorted(used.items()):
            r = self.idx.get(part)
            if part not in self.palette and part not in self.extra:
                out.append(f"{part}: not in palette.md or meta.json extra_parts")
            elif not r:
                out.append(f"{part}: not in the part index")
            elif part in self.extra and (not r["checker"] or r["snaps"] not in ("part", "primitives")):
                out.append(f"{part} {r['name']}: the checker can't verify it (connection data {r['snaps']})")
            if r and r["colors"] and color not in r["colors"] and (part, color) not in self.extra_color:
                out.append(f"{part} {r['name']}: no LEGO element in colour {color} in Studio's list. If BrickLink "
                           f"sells it (older parts can be missing), add \"{part}:{color}\" to meta.json extra_parts")
            if self.colors and color not in self.colors:
                out.append(f"{part} colour {color}: not one of this model's colours {sorted(self.colors)}")
        return out

    def lot(self, part, color):
        """Name, colour name, BrickLink number and quantity available for one part and colour."""
        if not self.free:
            i = self.inv[(part, color)]
            return {"name": i["name"], "color_name": i["color_name"], "bricklink": i["bricklink"], "have": i["qty"]}
        import server
        r = self.idx[part]
        return {"name": r["name"], "color_name": server.color_name(color), "bricklink": r["bl"] or part, "have": None}

    def wanted_list(self, used):
        """BrickLink wanted-list XML (upload at bricklink.com: Want > Upload) and a readable parts list."""
        import server
        server.load_colors()
        xml, md, missing = ["<INVENTORY>"], ["| qty | part | BrickLink no. | colour | BrickLink colour |", "|---|---|---|---|---|"], []
        for (part, color), n in sorted(used.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            lot = self.lot(part, color)
            c = server._color_by_ldraw.get(color, {})
            blc = c.get("bricklink_code", "")
            if not blc: missing.append(f"{part} colour {color}")
            xml.append(f"  <ITEM><ITEMTYPE>P</ITEMTYPE><ITEMID>{lot['bricklink']}</ITEMID>"
                       f"<COLOR>{blc}</COLOR><MINQTY>{n}</MINQTY></ITEM>")
            md.append(f"| {n} | {lot['name']} | {lot['bricklink']} | {lot['color_name']} | {c.get('bricklink_name') or blc} |")
        xml.append("</INVENTORY>")
        return "\n".join(xml) + "\n", "\n".join(md) + "\n", missing
