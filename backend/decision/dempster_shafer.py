"""
SENTINEL — Dempster-Shafer Theory of Evidence
Decision-level fusion combining beliefs from multiple sensor modalities.
"""
from loguru import logger


class DempsterShafer:
    """Dempster-Shafer belief combination for multi-sensor decision fusion."""

    def __init__(self, hypotheses: list):
        self.hypotheses = hypotheses
        self.frame = hypotheses + ["uncertainty"]

    def create_bpa(self, beliefs: dict) -> dict:
        """Create a Basic Probability Assignment from sensor beliefs.
        beliefs: dict mapping hypothesis -> probability, remainder goes to uncertainty.
        """
        bpa = {}
        total = sum(beliefs.values())
        for h, p in beliefs.items():
            bpa[frozenset([h])] = p
        if total < 1.0:
            bpa[frozenset(self.hypotheses)] = 1.0 - total
        return bpa

    def combine(self, bpa1: dict, bpa2: dict) -> dict:
        """Dempster's combination rule for two BPAs."""
        combined = {}
        conflict = 0.0

        for a, m1 in bpa1.items():
            for b, m2 in bpa2.items():
                intersection = a & b
                if len(intersection) == 0:
                    conflict += m1 * m2
                else:
                    if intersection not in combined:
                        combined[intersection] = 0.0
                    combined[intersection] += m1 * m2

        # Normalize by (1 - conflict)
        norm = 1.0 - conflict
        if norm <= 0:
            logger.warning("Total conflict in Dempster-Shafer combination")
            return bpa1  # Fallback

        normalized = {k: v / norm for k, v in combined.items()}
        return normalized

    def combine_multiple(self, bpas: list) -> dict:
        """Combine multiple BPAs sequentially."""
        if not bpas:
            return {}
        result = bpas[0]
        for bpa in bpas[1:]:
            result = self.combine(result, bpa)
        return result

    def belief(self, combined_bpa: dict, hypothesis: str) -> float:
        """Compute belief for a single hypothesis."""
        target = frozenset([hypothesis])
        return sum(v for k, v in combined_bpa.items() if k.issubset(target))

    def plausibility(self, combined_bpa: dict, hypothesis: str) -> float:
        """Compute plausibility for a single hypothesis."""
        target = frozenset([hypothesis])
        return sum(v for k, v in combined_bpa.items() if len(k & target) > 0)

    def analyze(self, combined_bpa: dict) -> dict:
        """Full belief/plausibility analysis for all hypotheses."""
        result = {}
        for h in self.hypotheses:
            bel = self.belief(combined_bpa, h)
            pl = self.plausibility(combined_bpa, h)
            result[h] = {
                "belief": round(bel, 4),
                "plausibility": round(pl, 4),
                "uncertainty_interval": round(pl - bel, 4),
            }
        return result
