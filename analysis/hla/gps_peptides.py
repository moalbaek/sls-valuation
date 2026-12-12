"""Galinpepimut-S (GPS) peptide definitions.

Every sequence is derived from UniProt P19544 (canonical WT1, 449 aa) and
cross-checked against an IEDB epitope record whose cited references are the
galinpepimut-S trial papers. Numbering validated by the fact that P19544
residues 126-134 == RMFPNAPYL, the canonical WT1 class I epitope.
"""

WT1_P19544 = (
    "MGSDVRDLNALLPAVPSLGGGGGCALPVSGAAQWAPVLDFAPPGASAYGSLGGPAPPPAP"
    "PPPPPPPPHSFIKQEPSWGGAEPHEEQCLSAFTVHFSGQFTGTAGACRYGPFGPPPPSQA"
    "SSGQARMFPNAPYLPSCLESQPAIRNQGYSTVTFDGTPSYGHTPSHHAAQFPNHSFKHED"
    "PMGQQGSLGEQQYSVPPPVYGCHTPTDSCTGSQALLLRTPYSSDNLYQMTSQLECMTWNQ"
    "MNLGATLKGVAAGSSSSVKWTEGQSNHSTGYESDNHTTPILCGAQYRIHTHGVFRGIQDV"
    "RRVPGVAPTLVRSASETSEKRPFMCAYPGCNKRYFKLSHLQMHSRKHTGEKPYQCDFKDC"
    "ERRFSRSDQLKRHQRRHTGVKPFQCKTCQRKFSRSDHLKTHTRTHTGKTSEKPFSCRWPS"
    "CQKKFARSDELVRHHNMHQRNMTKLQLAL"
)

GPS_PEPTIDES = {
    "WT1-A1": dict(
        sequence="YMFPNAPYL", length=9, wt1_span=(126, 134),
        native="RMFPNAPYL", substitution="R126Y",
        kind="heteroclitic", mhc_class="I", restriction="HLA-A*02:01",
        iedb=158523,
    ),
    "WT1-122A1 long": dict(
        sequence="SGQAYMFPNAPYLPSCLES", length=19, wt1_span=(122, 140),
        native="SGQARMFPNAPYLPSCLES", substitution="R126Y",
        kind="heteroclitic", mhc_class="I+II", restriction="HLA-A*02:01 + HLA-DR",
        iedb=868809,
    ),
    "WT1-331 long": dict(
        sequence="PGCNKRYFKLSHLQMHSRKHTG", length=22, wt1_span=(328, 349),
        native=None, substitution=None,
        kind="native", mhc_class="II", restriction="HLA-DR",
        iedb=2187755,
    ),
    "WT1-427 long": dict(
        sequence="RSDELVRHHNMHQRNMTKL", length=19, wt1_span=(427, 445),
        native=None, substitution=None,
        kind="native", mhc_class="II", restriction="HLA-DR",
        iedb=2187797,
    ),
}

# Native counterparts, used to test the heteroclitic-enhancement claim.
NATIVE_COMPARATORS = {
    "WT1 126-134 (native)": "RMFPNAPYL",
    "WT1 122-140 (native)": "SGQARMFPNAPYLPSCLES",
}


def verify():
    """Assert every stated span matches canonical WT1. Raises on mismatch."""
    s = WT1_P19544
    assert len(s) == 449, f"WT1 length {len(s)} != 449"
    assert s[125:134] == "RMFPNAPYL", "numbering check failed"
    problems = []
    for name, p in GPS_PEPTIDES.items():
        a, b = p["wt1_span"]
        window = s[a - 1:b]
        if len(window) != p["length"]:
            problems.append(f"{name}: span length {len(window)} != {p['length']}")
        ref = p["native"] or p["sequence"]
        if window != ref:
            problems.append(f"{name}: WT1[{a}-{b}]={window} != stated native/seq {ref}")
        if p["substitution"]:
            pos = int(p["substitution"][1:-1])
            frm, to = p["substitution"][0], p["substitution"][-1]
            off = pos - a
            if s[pos - 1] != frm:
                problems.append(f"{name}: WT1 residue {pos} is {s[pos-1]}, not {frm}")
            if p["sequence"][off] != to:
                problems.append(f"{name}: analog position {off} is {p['sequence'][off]}, not {to}")
            if p["sequence"][:off] + frm + p["sequence"][off + 1:] != window:
                problems.append(f"{name}: reverting {p['substitution']} does not restore native")
    if problems:
        raise AssertionError("; ".join(problems))
    return True


if __name__ == "__main__":
    verify()
    print("All GPS peptide definitions verified against UniProt P19544.\n")
    hdr = f"{'peptide':16s} {'len':>3s} {'WT1 span':>10s} {'kind':13s} {'class':5s} {'IEDB':>8s}  sequence"
    print(hdr); print("-" * len(hdr))
    for n, p in GPS_PEPTIDES.items():
        a, b = p["wt1_span"]
        print(f"{n:16s} {p['length']:3d} {f'{a}-{b}':>10s} {p['kind']:13s} "
              f"{p['mhc_class']:5s} {p['iedb']:8d}  {p['sequence']}")
    print("\nHeteroclitic substitutions revert cleanly to native: verified.")
