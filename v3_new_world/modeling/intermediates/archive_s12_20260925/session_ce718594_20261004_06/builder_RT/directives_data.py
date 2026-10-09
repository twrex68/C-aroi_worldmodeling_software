"""directives_data.py -- R127-1's verbatim drainage directives (AUTHOR_RULINGS_2026-10-04_R127.md),
hand-transcribed into a routing-graph edge list. The author's words are the authority; this module
performs NO inference beyond: (a) splitting a multi-hop sentence into its successive hops in the
order the author wrote them, and (b) defaulting an unnamed terminal noun to "shore" where a basin's
only stated outcome is a bare compass direction (flagged per-edge with implicit=True). Everything
else -- directions, qualifiers, which basin is endorheic, which basins are left unmentioned -- is
transcribed as written. Obfuscated/uncertain labels are kept as placeholder nodes ("OBF:...") for
the label-overlap step to resolve; nothing is guessed here.

land key = (sheet_slug, continent_id, land_name) matching candidates_by_continent.json's entries.

Each edge: dict(frm=<index or OBF: or TERM dict as src is never a terminal>, to=<index, OBF:, or
terminal dict>, text=<verbatim sentence/clause>, implicit=<bool: terminal noun not stated>,
note=<free-text qualifier from the sentence, or None>).

Terminal dict: {"kind": one of shore/bay/inlet/fjords/carrand/sea/lake/bay_inlet,
                "dir": direction words as written (or None), "note": qualifier text or None}

Endorheic node: dict(index=<idx>, quality="balanced"|"salt"|None, text=<verbatim>)
"""

LANDS = {}


def _land(sheet, cid, name, basins_total, endorheic, edges, source_text):
    LANDS[(sheet, cid, name)] = dict(
        sheet=sheet, continent_id=cid, name=name, basins_total=basins_total,
        endorheic=endorheic, edges=edges, source_text=source_text,
    )


def T(kind, dir=None, note=None):
    return {"kind": kind, "dir": dir, "note": note}


def E(frm, to, text, implicit=False, note=None):
    return dict(frm=frm, to=to, text=text, implicit=implicit, note=note)


# ======================================================================================
# ELA TAREM (C1..C22) -- keeps NONE endorheic
# ======================================================================================
_ET_TEXT = (
    "c16 drains north to the shore. C6 drains east to the shore. C4 drains east to the shore. "
    "C7 drains to c5 which drains southeast to the shore. C17 drains south to the shore. C9 drains "
    "east to the shore. C22 drains west across the plains to the shore. C1 drains east to the shore. "
    "C15 drains east to the shore. C8 drains east to the shore. C11 drains east to the shore. C10 "
    "drains to c13 which drains to the lake to the south. C2 flows north into the lake. C14 flows "
    "north into the lake. C12 flows to c3 which flows to c20 which flows north to the lake. C21 "
    "drains west across the plains to the shore.. C19 drains south to the shore. C18 drains west "
    "into the bay."
)
_ET_EDGES = [
    E("C16", T("shore", "north"), "C16 drains north to the shore."),
    E("C6", T("shore", "east"), "C6 drains east to the shore."),
    E("C4", T("shore", "east"), "C4 drains east to the shore."),
    E("C7", "C5", "C7 drains to c5 which drains southeast to the shore."),
    E("C5", T("shore", "southeast"), "C7 drains to c5 which drains southeast to the shore."),
    E("C17", T("shore", "south"), "C17 drains south to the shore."),
    E("C9", T("shore", "east"), "C9 drains east to the shore."),
    E("C22", T("shore", "west", note="across the plains"), "C22 drains west across the plains to the shore."),
    E("C1", T("shore", "east"), "C1 drains east to the shore."),
    E("C15", T("shore", "east"), "C15 drains east to the shore."),
    E("C8", T("shore", "east"), "C8 drains east to the shore."),
    E("C11", T("shore", "east"), "C11 drains east to the shore."),
    E("C10", "C13", "C10 drains to c13 which drains to the lake to the south."),
    E("C13", T("lake", "south"), "C10 drains to c13 which drains to the lake to the south."),
    E("C2", T("lake", "north"), "C2 flows north into the lake."),
    E("C14", T("lake", "north"), "C14 flows north into the lake."),
    E("C12", "C3", "C12 flows to c3 which flows to c20 which flows north to the lake."),
    E("C3", "C20", "C12 flows to c3 which flows to c20 which flows north to the lake."),
    E("C20", T("lake", "north"), "C12 flows to c3 which flows to c20 which flows north to the lake."),
    E("C21", T("shore", "west", note="across the plains"), "C21 drains west across the plains to the shore.."),
    E("C19", T("shore", "south"), "C19 drains south to the shore."),
    E("C18", T("bay", "west"), "C18 drains west into the bay."),
]
_land("ela_tarem", 1, "Ela Tarëm", 22, [], _ET_EDGES, _ET_TEXT)

# ======================================================================================
# ALTURASIA (C1..C54) -- kept endorheic: C49 (balanced), C1 (balanced; terminal of the big chain),
# C38 & C35 (may stay endorheic as salt), + R124-2 ALTB basin (= C1, same basin -- the ALTB IS C1)
# ======================================================================================
_ALT_TEXT = (
    "C7 flows into the lake to its west, which then flows to the western shore.C14 flows into c5 "
    "which flows to c23 which flows to c50 which flows to the western shore. C49 is endorheic and "
    "balanced. C52 flows to c33 then to c15 then down to the western shore. C4? (obfuscated) flows "
    "to c48 then to the eastern shore. C9 flows north east to the shore and c25 flows into c9. C13 "
    "and c17 each independently flow into the lake to the west which drains north to the sea. C53 "
    "drains south to the bay there. C43 drains north as does c47 and c40. C38 and c35 can be "
    "endorheic and create salt lakes/marshes. C10 drains to c19 which drains to c3 which drains to "
    "c2 which drains to c36 which drains to the north. C27 drains to c54 to c18 to c30 to c22 to c1 "
    "which is balanced endorheic. C21 drains into c1 . C46 and whatever it obfuscates drain into c1. "
    "C29 drains west to the shore. C8 drains to c6 whixh drains north and west. C12 drains into c1, "
    "c11 drains south and west to the shore. C34 drains west. C28 drains south. whatever c41 "
    "obfuscates drains into it, then c41 drains into c39 to c20 to the north and east to the shore. "
    "C4 drains to c31 to the south west. C51 drains north. C32 deains to c16 to the north. C42 "
    "drains to c37(?obfuscated) to c26 to the south."
)
_ALT_EDGES = [
    E("C7", T("lake", "west", note="its (C7's) west"), "C7 flows into the lake to its west, which then flows to the western shore."),
    E(T("lake", "west"), T("shore", "west"), "C7 flows into the lake to its west, which then flows to the western shore."),
    E("C14", "C5", "C14 flows into c5 which flows to c23 which flows to c50 which flows to the western shore."),
    E("C5", "C23", "C14 flows into c5 which flows to c23 which flows to c50 which flows to the western shore."),
    E("C23", "C50", "C14 flows into c5 which flows to c23 which flows to c50 which flows to the western shore."),
    E("C50", T("shore", "west"), "C14 flows into c5 which flows to c23 which flows to c50 which flows to the western shore."),
    E("C52", "C33", "C52 flows to c33 then to c15 then down to the western shore."),
    E("C33", "C15", "C52 flows to c33 then to c15 then down to the western shore."),
    E("C15", T("shore", "west", note="down to"), "C52 flows to c33 then to c15 then down to the western shore."),
    E("OBF:alturasia_c4q", "C48", "C4? (obfuscated) flows to c48 then to the eastern shore."),
    E("C48", T("shore", "east"), "C4? (obfuscated) flows to c48 then to the eastern shore."),
    E("C9", T("shore", "northeast"), "C9 flows north east to the shore and c25 flows into c9."),
    E("C25", "C9", "C9 flows north east to the shore and c25 flows into c9."),
    E("C13", T("lake", "west", note="shared lake with C17"), "C13 and c17 each independently flow into the lake to the west which drains north to the sea."),
    E("C17", T("lake", "west", note="shared lake with C13"), "C13 and c17 each independently flow into the lake to the west which drains north to the sea."),
    E(T("lake", "west"), T("sea", "north"), "C13 and c17 each independently flow into the lake to the west which drains north to the sea."),
    E("C53", T("bay", "south", note="\"there\" -- local to C53"), "C53 drains south to the bay there."),
    E("C43", T("shore", "north"), "C43 drains north as does c47 and c40.", implicit=True),
    E("C47", T("shore", "north"), "C43 drains north as does c47 and c40.", implicit=True),
    E("C40", T("shore", "north"), "C43 drains north as does c47 and c40.", implicit=True),
    E("C10", "C19", "C10 drains to c19 which drains to c3 which drains to c2 which drains to c36 which drains to the north."),
    E("C19", "C3", "C10 drains to c19 which drains to c3 which drains to c2 which drains to c36 which drains to the north."),
    E("C3", "C2", "C10 drains to c19 which drains to c3 which drains to c2 which drains to c36 which drains to the north."),
    E("C2", "C36", "C10 drains to c19 which drains to c3 which drains to c2 which drains to c36 which drains to the north."),
    E("C36", T("shore", "north"), "C10 drains to c19 which drains to c3 which drains to c2 which drains to c36 which drains to the north.", implicit=True),
    E("C27", "C54", "C27 drains to c54 to c18 to c30 to c22 to c1 which is balanced endorheic."),
    E("C54", "C18", "C27 drains to c54 to c18 to c30 to c22 to c1 which is balanced endorheic."),
    E("C18", "C30", "C27 drains to c54 to c18 to c30 to c22 to c1 which is balanced endorheic."),
    E("C30", "C22", "C27 drains to c54 to c18 to c30 to c22 to c1 which is balanced endorheic."),
    E("C22", "C1", "C27 drains to c54 to c18 to c30 to c22 to c1 which is balanced endorheic."),
    E("C21", "C1", "C21 drains into c1 ."),
    E("C46", "C1", "C46 and whatever it obfuscates drain into c1."),
    E("OBF:alturasia_c46hidden", "C1", "C46 and whatever it obfuscates drain into c1."),
    E("C29", T("shore", "west"), "C29 drains west to the shore."),
    E("C8", "C6", "C8 drains to c6 whixh drains north and west."),
    E("C6", T("shore", "north/west"), "C8 drains to c6 whixh drains north and west."),
    E("C12", "C1", "C12 drains into c1, c11 drains south and west to the shore."),
    E("C11", T("shore", "south/west"), "C12 drains into c1, c11 drains south and west to the shore."),
    E("C34", T("shore", "west"), "C34 drains west.", implicit=True),
    E("C28", T("shore", "south"), "C28 drains south.", implicit=True),
    E("OBF:alturasia_c41hidden", "C41", "whatever c41 obfuscates drains into it, then c41 drains into c39 to c20 to the north and east to the shore."),
    E("C41", "C39", "whatever c41 obfuscates drains into it, then c41 drains into c39 to c20 to the north and east to the shore."),
    E("C39", "C20", "whatever c41 obfuscates drains into it, then c41 drains into c39 to c20 to the north and east to the shore."),
    E("C20", T("shore", "northeast"), "whatever c41 obfuscates drains into it, then c41 drains into c39 to c20 to the north and east to the shore."),
    E("C4", "C31", "C4 drains to c31 to the south west."),
    E("C31", T("shore", "southwest"), "C4 drains to c31 to the south west."),
    E("C51", T("shore", "north"), "C51 drains north.", implicit=True),
    E("C32", "C16", "C32 deains to c16 to the north."),
    E("C16", T("shore", "north"), "C32 deains to c16 to the north.", implicit=True),
    E("C42", "C37", "C42 drains to c37(?obfuscated) to c26 to the south.",
      note="author marked this label uncertain ('c37(?obfuscated)') -- the index itself IS written "
           "(unlike the C4?/C46-hidden/C41-hidden cases, which name no index at all); the "
           "obfuscation-overlap check verifies whether C37's plate label plausibly reads as C37."),
    E("C37", "C26", "C42 drains to c37(?obfuscated) to c26 to the south."),
    E("C26", T("shore", "south"), "C42 drains to c37(?obfuscated) to c26 to the south."),
]
_land("alturasia", 1, "Altruëasia", 54,
      [dict(index="C49", quality="balanced", text="C49 is endorheic and balanced."),
       dict(index="C1", quality="balanced", text="C27 drains to c54 to c18 to c30 to c22 to c1 which is balanced endorheic."),
       dict(index="C38", quality="salt", text="C38 and c35 can be endorheic and create salt lakes/marshes."),
       dict(index="C35", quality="salt", text="C38 and c35 can be endorheic and create salt lakes/marshes.")],
      _ALT_EDGES, _ALT_TEXT)

# ======================================================================================
# KAL TORITH (C1..C22) -- kept endorheic: C22
# ======================================================================================
_KT_TEXT = (
    "C9 drains east to the bay. C2 drains drains south east to the bay. C11 drains south to the "
    "bay. C4 drains into c1 which drains south to the bay. C6 drains into c18 which drains north to "
    "the shore. C19 drains north to the shore. C20 flows into c17 which drains south to the bay. C15 "
    "drains south and west to the bay. C3 drains to c21 which drains southwest to the bay. C8 drains "
    "west to the bay. C13 drains south to the inlet. C14 drains to c7 which drains south to the "
    "shore. C12 drains to c10 which drains south and east to the shore. C22 is endorheic. C5 drains "
    "into c16 which drains north and east."
)
_KT_EDGES = [
    E("C9", T("bay", "east"), "C9 drains east to the bay."),
    E("C2", T("bay", "southeast"), "C2 drains drains south east to the bay."),
    E("C11", T("bay", "south"), "C11 drains south to the bay."),
    E("C4", "C1", "C4 drains into c1 which drains south to the bay."),
    E("C1", T("bay", "south"), "C4 drains into c1 which drains south to the bay."),
    E("C6", "C18", "C6 drains into c18 which drains north to the shore."),
    E("C18", T("shore", "north"), "C6 drains into c18 which drains north to the shore."),
    E("C19", T("shore", "north"), "C19 drains north to the shore."),
    E("C20", "C17", "C20 flows into c17 which drains south to the bay."),
    E("C17", T("bay", "south"), "C20 flows into c17 which drains south to the bay."),
    E("C15", T("bay", "south/west"), "C15 drains south and west to the bay."),
    E("C3", "C21", "C3 drains to c21 which drains southwest to the bay."),
    E("C21", T("bay", "southwest"), "C3 drains to c21 which drains southwest to the bay."),
    E("C8", T("bay", "west"), "C8 drains west to the bay."),
    E("C13", T("inlet", "south"), "C13 drains south to the inlet."),
    E("C14", "C7", "C14 drains to c7 which drains south to the shore."),
    E("C7", T("shore", "south"), "C14 drains to c7 which drains south to the shore."),
    E("C12", "C10", "C12 drains to c10 which drains south and east to the shore."),
    E("C10", T("shore", "south/east"), "C12 drains to c10 which drains south and east to the shore."),
    E("C5", "C16", "C5 drains into c16 which drains north and east."),
    E("C16", T("shore", "north/east"), "C5 drains into c16 which drains north and east.", implicit=True,
      note="no terminal noun stated (shore/bay/etc) -- defaulted"),
]
_land("kal_torith", 1, "Kal Torith", 22,
      [dict(index="C22", quality=None, text="C22 is endorheic.")],
      _KT_EDGES, _KT_TEXT)

# ======================================================================================
# KAL USHAR (C1..C19) -- kept endorheic: C6 (salt/salt marsh)
# ======================================================================================
_KU_TEXT = (
    "C6 is endorheic, may be salt/salt marsh. C3 flows into c1, c9 flows into c1, c18 flows into c1, "
    "c4 flows into c1, c1 flows into the lake. C8 flows into the lake. C5 flows north into the lake. "
    "C17 flows east to the shore. C12 flows north to the shore. C19 flows to c11 which flows east "
    "and south to the shore. C15 flows into c13 which flows south to the shore. C7 flows south and "
    "west to the shore. C10 flows north to the shore. C14 flows to c2 which flows south to the "
    "shore. C17 flows south to the shore."
)
_KU_EDGES = [
    E("C3", "C1", "C3 flows into c1, c9 flows into c1, c18 flows into c1, c4 flows into c1, c1 flows into the lake."),
    E("C9", "C1", "C3 flows into c1, c9 flows into c1, c18 flows into c1, c4 flows into c1, c1 flows into the lake."),
    E("C18", "C1", "C3 flows into c1, c9 flows into c1, c18 flows into c1, c4 flows into c1, c1 flows into the lake."),
    E("C4", "C1", "C3 flows into c1, c9 flows into c1, c18 flows into c1, c4 flows into c1, c1 flows into the lake."),
    E("C1", T("lake", None), "C3 flows into c1, c9 flows into c1, c18 flows into c1, c4 flows into c1, c1 flows into the lake."),
    E("C8", T("lake", None), "C8 flows into the lake."),
    E("C5", T("lake", "north"), "C5 flows north into the lake."),
    E("C17", T("shore", "east"), "C17 flows east to the shore.", note="FIRST mention of C17 -- R127-2 item 2 double mention"),
    E("C12", T("shore", "north"), "C12 flows north to the shore."),
    E("C19", "C11", "C19 flows to c11 which flows east and south to the shore."),
    E("C11", T("shore", "east/south"), "C19 flows to c11 which flows east and south to the shore."),
    E("C15", "C13", "C15 flows into c13 which flows south to the shore."),
    E("C13", T("shore", "south"), "C15 flows into c13 which flows south to the shore."),
    E("C7", T("shore", "south/west"), "C7 flows south and west to the shore."),
    E("C10", T("shore", "north"), "C10 flows north to the shore."),
    E("C14", "C2", "C14 flows to c2 which flows south to the shore."),
    E("C2", T("shore", "south"), "C14 flows to c2 which flows south to the shore."),
    E("C17", T("shore", "south"), "C17 flows south to the shore.", note="SECOND mention of C17 -- R127-2 item 2 double mention"),
]
_land("kal_ushar", 1, "Kal Ushar", 19,
      [dict(index="C6", quality="salt", text="C6 is endorheic, may be salt/salt marsh.")],
      _KU_EDGES, _KU_TEXT)

# ======================================================================================
# KARAS GURAN (C1..C27) -- kept endorheic: C3 (balanced)
# ======================================================================================
_KG_TEXT = (
    "C3 balanced endorheic. C23 flows into c3. C9 flows into c3. C18 flows into c21 which flows to "
    "c3. C12 flows east and north to the shore. C22 flows into the lake to the north. C8 flows into "
    "c13 which flows east and south to the lake. C1 flows east to the shore.c25 flows to c27 which "
    "flows to c26 which flows east to the shore. C2 flows into the lake to the south. C6 flows south "
    "and west to the shore. C10 flows north to the shore.C5 flows north east to the lake. C20 flows "
    "east to the shore. C16 flows east to the shore. C24 flows east to the shore. C19 flows west to "
    "the shore. C15 flows to c1 which flows west to the shore. C7 flows north and west to the shore, "
    "c11 flows east to the shore. C14 flows east to the shore."
)
_KG_EDGES = [
    E("C23", "C3", "C23 flows into c3."),
    E("C9", "C3", "C9 flows into c3."),
    E("C18", "C21", "C18 flows into c21 which flows to c3."),
    E("C21", "C3", "C18 flows into c21 which flows to c3."),
    E("C12", T("shore", "east/north"), "C12 flows east and north to the shore."),
    E("C22", T("lake", "north"), "C22 flows into the lake to the north."),
    E("C8", "C13", "C8 flows into c13 which flows east and south to the lake."),
    E("C13", T("lake", "east/south"), "C8 flows into c13 which flows east and south to the lake."),
    E("C1", T("shore", "east"), "C1 flows east to the shore.c25 flows to c27 which flows to c26 which flows east to the shore.",
      note="FIRST mention of C1 -- conflicts with the later 'C15 flows to c1 which flows west'; NOT named in R127-2, found by this builder"),
    E("C25", "C27", "c25 flows to c27 which flows to c26 which flows east to the shore."),
    E("C27", "C26", "c25 flows to c27 which flows to c26 which flows east to the shore."),
    E("C26", T("shore", "east"), "c25 flows to c27 which flows to c26 which flows east to the shore."),
    E("C2", T("lake", "south"), "C2 flows into the lake to the south."),
    E("C6", T("shore", "south/west"), "C6 flows south and west to the shore."),
    E("C10", T("shore", "north"), "C10 flows north to the shore."),
    E("C5", T("lake", "northeast"), "C5 flows north east to the lake."),
    E("C20", T("shore", "east"), "C20 flows east to the shore."),
    E("C16", T("shore", "east"), "C16 flows east to the shore."),
    E("C24", T("shore", "east"), "C24 flows east to the shore."),
    E("C19", T("shore", "west"), "C19 flows west to the shore."),
    E("C15", "C1", "C15 flows to c1 which flows west to the shore."),
    E("C1", T("shore", "west"), "C15 flows to c1 which flows west to the shore.",
      note="SECOND mention of C1 -- conflicts with the earlier 'C1 flows east'; NOT named in R127-2, found by this builder"),
    E("C7", T("shore", "north/west"), "C7 flows north and west to the shore, c11 flows east to the shore."),
    E("C11", T("shore", "east"), "C7 flows north and west to the shore, c11 flows east to the shore."),
    E("C14", T("shore", "east"), "C14 flows east to the shore."),
]
_land("karas_guran", 1, "Karas Guran", 27,
      [dict(index="C3", quality="balanced", text="C3 balanced endorheic.")],
      _KG_EDGES, _KG_TEXT)

# ======================================================================================
# KETHARA (C1..C14) -- kept endorheic: C3 (balanced)
# ======================================================================================
_KE_TEXT = (
    "C7 flows west to the shore. C3 is balanced endorheic. C13 drains into c3. C11 drains south and "
    "west to the shore. C6 drains to c1 which drains south to the shore. C14 drains south and east "
    "to the shore. C9 flows east and south to the bay. C5 flows into c4, c10 flows into c4 which "
    "then flows north and east to the lake. C12 flows into c2, c8 flows into c2 which then flows "
    "north west to the shore."
)
_KE_EDGES = [
    E("C7", T("shore", "west"), "C7 flows west to the shore."),
    E("C13", "C3", "C13 drains into c3."),
    E("C11", T("shore", "south/west"), "C11 drains south and west to the shore."),
    E("C6", "C1", "C6 drains to c1 which drains south to the shore."),
    E("C1", T("shore", "south"), "C6 drains to c1 which drains south to the shore."),
    E("C14", T("shore", "south/east"), "C14 drains south and east to the shore."),
    E("C9", T("bay", "east/south"), "C9 flows east and south to the bay."),
    E("C5", "C4", "C5 flows into c4, c10 flows into c4 which then flows north and east to the lake."),
    E("C10", "C4", "C5 flows into c4, c10 flows into c4 which then flows north and east to the lake."),
    E("C4", T("lake", "north/east"), "C5 flows into c4, c10 flows into c4 which then flows north and east to the lake."),
    E("C12", "C2", "C12 flows into c2, c8 flows into c2 which then flows north west to the shore."),
    E("C8", "C2", "C12 flows into c2, c8 flows into c2 which then flows north west to the shore."),
    E("C2", T("shore", "northwest"), "C12 flows into c2, c8 flows into c2 which then flows north west to the shore."),
]
_land("kethara", 1, "Kethara", 14,
      [dict(index="C3", quality="balanced", text="C3 is balanced endorheic.")],
      _KE_EDGES, _KE_TEXT)

# ======================================================================================
# MARIS (C1..C8) -- kept endorheic: C1 (receives C2, C7)
# ======================================================================================
_MA_TEXT = (
    "C1 endorheic. C2 flows into c1. C7 flows into c1. C8 flows north to the shore. C6 flows west to "
    "the shore, c4 flows to c3 which flows to c5 which flows west to the shore."
)
_MA_EDGES = [
    E("C2", "C1", "C2 flows into c1."),
    E("C7", "C1", "C7 flows into c1."),
    E("C8", T("shore", "north"), "C8 flows north to the shore."),
    E("C6", T("shore", "west"), "C6 flows west to the shore, c4 flows to c3 which flows to c5 which flows west to the shore."),
    E("C4", "C3", "c4 flows to c3 which flows to c5 which flows west to the shore."),
    E("C3", "C5", "c4 flows to c3 which flows to c5 which flows west to the shore."),
    E("C5", T("shore", "west"), "c4 flows to c3 which flows to c5 which flows west to the shore."),
]
_land("maris", 1, "Maris", 8,
      [dict(index="C1", quality=None, text="C1 endorheic.")],
      _MA_EDGES, _MA_TEXT)

# ======================================================================================
# SIRONIA (C1..C3) -- kept endorheic: C1
# ======================================================================================
_SI_TEXT = "c1 endorheic. C2 flows south west to the shore. C3 flows north to the bay/inlet."
_SI_EDGES = [
    E("C2", T("shore", "southwest"), "C2 flows south west to the shore."),
    E("C3", T("bay_inlet", "north"), "C3 flows north to the bay/inlet."),
]
_land("sironia", 1, "Sironia", 3,
      [dict(index="C1", quality=None, text="c1 endorheic.")],
      _SI_EDGES, _SI_TEXT)

# ======================================================================================
# POLNARIA -- moot (south polar, ice cap); no directives, no outlet work (R127-1 impl note)
# ======================================================================================
_land("polnaria", 1, "Polnaria", 23, [], [], "Polnaria – likely moot as its the south polar continent with an ice cap.")

# ======================================================================================
# LP / LISHAN (L1..L7) -- keeps NONE endorheic
# ======================================================================================
_LI_TEXT = (
    "L5 drains south and west to the sea. L4 drains south to the sea. L6 drains to l7 which drains "
    "north east to the lake. L2 drains to l4 which drains west to the shore. L1 drains north and "
    "west to the shore."
)
_LI_EDGES = [
    E("L5", T("sea", "south/west"), "L5 drains south and west to the sea."),
    E("L4", T("sea", "south"), "L4 drains south to the sea.",
      note="FIRST mention of L4 -- conflicts with the later 'L2 drains to l4 which drains west to the shore'; NOT named in R127-2, found by this builder"),
    E("L6", "L7", "L6 drains to l7 which drains north east to the lake."),
    E("L7", T("lake", "northeast"), "L6 drains to l7 which drains north east to the lake."),
    E("L2", "L4", "L2 drains to l4 which drains west to the shore."),
    E("L4", T("shore", "west"), "L2 drains to l4 which drains west to the shore.",
      note="SECOND mention of L4 -- conflicts with the earlier 'L4 drains south to the sea'; NOT named in R127-2, found by this builder"),
    E("L1", T("shore", "north/west"), "L1 drains north and west to the shore."),
]
_land("lp", 1, "Lishan", 7, [], _LI_EDGES, _LI_TEXT)

# ======================================================================================
# LP / PALANTINE (P1..P14) -- kept endorheic: P2; "exempt candidates agreed" = the 5 Riftlands
# sub-basins already marked exempt in candidates_by_continent.json (bound programmatically)
# ======================================================================================
_PA_TEXT = (
    "exempt candidates agreed. P6 flows east to the shore. P11 drains north and east to the lake. "
    "P2 is endorheic. P4 drains north to carrand. P7 drains south and east to the bay. P14 drains "
    "northeast to the shore. P12 drains east to the shore.P1 drains east into the lake. P9 drains "
    "east to the shore."
)
_PA_EDGES = [
    E("P6", T("shore", "east"), "P6 flows east to the shore."),
    E("P11", T("lake", "northeast"), "P11 drains north and east to the lake."),
    E("P4", T("carrand", "north"), "P4 drains north to carrand."),
    E("P7", T("bay", "south/east"), "P7 drains south and east to the bay."),
    E("P14", T("shore", "northeast"), "P14 drains northeast to the shore."),
    E("P12", T("shore", "east"), "P12 drains east to the shore."),
    E("P1", T("lake", "east"), "P1 drains east into the lake."),
    E("P9", T("shore", "east"), "P9 drains east to the shore."),
]
_land("lp", 2, "Palantine", 14,
      [dict(index="P2", quality=None, text="P2 is endorheic.")],
      _PA_EDGES, _PA_TEXT)

# ======================================================================================
# ARISCA (A1..A12) -- kept endorheic: A1+A2 (balanced, lake country; receives A9, A4, A3)
# ======================================================================================
_AR_TEXT = (
    "A1 drains into a2, they are balanced endorheic lake country, A9 drains into a1 as does a4 and "
    "a3. A8 drains south to the fjords. A5 drains to a6 which drains along the continental divide "
    "then south to the fjords. A7 drains north. A10 drains north into the bay. A1?(obfuscated) "
    "drains to A12 which drains north and east to the sea."
)
_AR_EDGES = [
    E("A1", "A2", "A1 drains into a2, they are balanced endorheic lake country."),
    E("A9", "A1", "A9 drains into a1 as does a4 and a3."),
    E("A4", "A1", "A9 drains into a1 as does a4 and a3."),
    E("A3", "A1", "A9 drains into a1 as does a4 and a3."),
    E("A8", T("fjords", "south"), "A8 drains south to the fjords."),
    E("A5", "A6", "A5 drains to a6 which drains along the continental divide then south to the fjords."),
    E("A6", T("fjords", "south", note="along the continental divide, then south"),
      "A5 drains to a6 which drains along the continental divide then south to the fjords."),
    E("A7", T("shore", "north"), "A7 drains north.", implicit=True),
    E("A10", T("bay", "north"), "A10 drains north into the bay."),
    E("OBF:arisca_a1q", "A12", "A1?(obfuscated) drains to A12 which drains north and east to the sea."),
    E("A12", T("sea", "northeast"), "A1?(obfuscated) drains to A12 which drains north and east to the sea."),
]
_land("arisca_ulthwain", 2, "Arisca", 12,
      [dict(index="A1", quality="balanced", text="A1 drains into a2, they are balanced endorheic lake country."),
       dict(index="A2", quality="balanced", text="A1 drains into a2, they are balanced endorheic lake country.")],
      _AR_EDGES, _AR_TEXT)

# ======================================================================================
# ULTHWAIN (U1..U14) -- keeps NONE endorheic
# ======================================================================================
_UL_TEXT = (
    "U11 drains west to the bay. U10 drains to U5 then north and west into the sea. U2 drains north. "
    "U6 drains to u13 which drains west across the plains to the small bay. U1 drains north to the "
    "sea. U14 drains to u4 which drains south and west into the hooked bay, u9 drains into u12 as "
    "does u7 separately, u12 drains west into the hooked bay. U3 drains south to the fjords."
)
_UL_EDGES = [
    E("U11", T("bay", "west"), "U11 drains west to the bay."),
    E("U10", "U5", "U10 drains to U5 then north and west into the sea."),
    E("U5", T("sea", "north/west"), "U10 drains to U5 then north and west into the sea."),
    E("U2", T("shore", "north"), "U2 drains north.", implicit=True),
    E("U6", "U13", "U6 drains to u13 which drains west across the plains to the small bay."),
    E("U13", T("bay", "west", note="small; across the plains"), "U6 drains to u13 which drains west across the plains to the small bay."),
    E("U1", T("sea", "north"), "U1 drains north to the sea."),
    E("U14", "U4", "U14 drains to u4 which drains south and west into the hooked bay, u9 drains into u12 as does u7 separately, u12 drains west into the hooked bay."),
    E("U4", T("bay", "south/west", note="hooked bay"), "U14 drains to u4 which drains south and west into the hooked bay."),
    E("U9", "U12", "u9 drains into u12 as does u7 separately."),
    E("U7", "U12", "u9 drains into u12 as does u7 separately."),
    E("U12", T("bay", "west", note="hooked bay"), "u12 drains west into the hooked bay."),
    E("U3", T("fjords", "south"), "U3 drains south to the fjords."),
]
_land("arisca_ulthwain", 1, "Ulthwain", 14, [], _UL_EDGES, _UL_TEXT)

# ======================================================================================
# R127-2 item 1: obfuscation registry. "hidden" = a basin the author's sentence says drains into
# a NAMED index but whose OWN label cannot be read at all (truly unknown which basin it is);
# "uncertain_label" = the author named an index but marked IT uncertain (e.g. "c37(?obfuscated)")
# -- the index IS written, so it is kept as a normal edge node in the land's edges above, and
# this entry only asks the overlap check to confirm/deny that reading.
# ======================================================================================
OBFUSCATION_CASES = [
    dict(obf="OBF:alturasia_c4q", land=("alturasia", 1, "Altruëasia"), kind="hidden",
         author_text="C4? (obfuscated) flows to c48 then to the eastern shore.",
         near_index="C48", excluded_index="C4",
         note="R127-1 clarifies this is NOT C4 (C4 separately drains to C31 southwest); the hidden "
              "basin's label sat near/under C48's or nearby, overlapping some neighbour's text."),
    dict(obf="OBF:alturasia_c46hidden", land=("alturasia", 1, "Altruëasia"), kind="hidden",
         author_text="C46 and whatever it obfuscates drain into c1.",
         near_index="C46", excluded_index=None,
         note="a basin whose label sat under/near C46's, both draining to C1."),
    dict(obf="OBF:alturasia_c41hidden", land=("alturasia", 1, "Altruëasia"), kind="hidden",
         author_text="whatever c41 obfuscates drains into it, then c41 drains into c39 to c20 to the north and east to the shore.",
         near_index="C41", excluded_index=None,
         note="a basin whose label sat under/near C41's, draining into C41."),
    dict(obf=None, land=("alturasia", 1, "Altruëasia"), kind="uncertain_label",
         author_text="C42 drains to c37(?obfuscated) to c26 to the south.",
         near_index="C37", excluded_index=None,
         note="the author wrote the index C37 itself but flagged it uncertain; check whether C37's "
              "plate label is clean or overlaps a neighbour that could be misread as C37."),
    dict(obf="OBF:arisca_a1q", land=("arisca_ulthwain", 2, "Arisca"), kind="hidden",
         author_text="A1?(obfuscated) drains to A12 which drains north and east to the sea.",
         near_index="A12", excluded_index="A1",
         note="R127-1/R127-2 clarify this is NOT A1 (A1 is endorheic, part of the A1+A2 lake "
              "country); the hidden basin's label sat near A1's or A12's text."),
]
