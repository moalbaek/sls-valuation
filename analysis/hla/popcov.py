"""Population coverage from IEDB allele-frequency data.

Own implementation of the standard Hardy-Weinberg calculation, so the method is
inspectable rather than taken on trust. The IEDB pickle is read as DATA ONLY,
through a restricted unpickler that permits nothing but collections.OrderedDict.

Method (IEDB / Bui et al. 2006):
  For each locus, sum the frequencies of the alleles that are "hit".
  Fraction of individuals carrying >=1 hit allele at that locus = 1 - (1 - F)^2
  (two chromosomes, Hardy-Weinberg).
  Loci are combined as independent: 1 - prod_over_loci(1 - coverage_locus).
"""
import collections
import pickle

PICKLE = ("../iedb_pop/population_coverage/population_coverage_pickle/"
          "population_genotype_map.p")


class _SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ("collections", "OrderedDict"):
            return collections.OrderedDict
        raise pickle.UnpicklingError(f"blocked global: {module}.{name}")


def load_frequencies(path=PICKLE, mhc_class="I"):
    with open(path, "rb") as f:
        data = _SafeUnpickler(f).load()
    return data[mhc_class]


def allele_phenotype_frequency(freqs, allele):
    """Fraction of individuals carrying >=1 copy of one allele, per population."""
    locus = allele.split("*")[0]
    out = {}
    for pop, loci in freqs.items():
        if locus not in loci:
            continue
        f = dict(loci[locus]).get(allele)
        if f is None:
            continue
        out[pop] = 1.0 - (1.0 - f) ** 2
    return out


def coverage(freqs, hit_alleles, min_loci=1):
    """Fraction of individuals with >=1 hit allele, per population.

    hit_alleles: iterable of allele names the epitope set is predicted to bind.
    Returns {population: (coverage, {locus: locus_coverage}, n_loci_present)}.
    """
    hits = set(hit_alleles)
    out = {}
    for pop, loci in freqs.items():
        per_locus, miss = {}, 1.0
        present = 0
        for locus, pairs in loci.items():
            table = dict(pairs)
            F = sum(f for a, f in table.items() if a in hits)
            if not table:
                continue
            present += 1
            c = 1.0 - (1.0 - min(F, 1.0)) ** 2
            per_locus[locus] = c
            miss *= (1.0 - c)
        if present >= min_loci:
            out[pop] = (1.0 - miss, per_locus, present)
    return out


def summarize(cov, populations=None, top=15):
    rows = [(p, v[0]) for p, v in cov.items()
            if populations is None or p in populations]
    rows.sort(key=lambda r: -r[1])
    return rows[:top]


# Broad ancestry groupings present in the IEDB dataset, used for headline numbers.
HEADLINE_POPULATIONS = [
    "Europe", "European", "North America", "South America",
    "East Asia", "Southeast Asia", "South Asia",
    "Sub-Saharan Africa", "North Africa", "Oceania",
    "World",
]
