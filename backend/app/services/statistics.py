"""Statistical analysis service for A/B testing."""
import math
from typing import List
from scipy import stats


class StatisticsService:
    """Service for statistical analysis of A/B tests."""

    async def calculate_significance(self, variants: List) -> dict:
        """Calculate statistical significance between variants."""
        if len(variants) < 2:
            return {
                "is_significant": False,
                "p_value": None,
                "confidence_level": 0,
                "winner_id": None,
                "message": "Need at least 2 variants for comparison"
            }

        # Find the two best performers
        sorted_variants = sorted(
            variants,
            key=lambda v: v.clicks / max(1, v.impressions),
            reverse=True
        )

        best = sorted_variants[0]
        second = sorted_variants[1]

        # Check minimum sample size
        min_impressions = 100
        if best.impressions < min_impressions or second.impressions < min_impressions:
            return {
                "is_significant": False,
                "p_value": None,
                "confidence_level": 0,
                "winner_id": None,
                "message": f"Need at least {min_impressions} impressions per variant"
            }

        # Perform chi-squared test
        chi2, p_value = self._chi_squared_test(
            best.clicks, best.impressions,
            second.clicks, second.impressions
        )

        confidence_level = (1 - p_value) * 100
        is_significant = p_value < 0.05

        return {
            "is_significant": is_significant,
            "p_value": round(p_value, 4),
            "confidence_level": round(confidence_level, 1),
            "chi_squared": round(chi2, 2),
            "winner_id": best.id if is_significant else None,
            "winner_name": best.name if is_significant else None,
            "relative_improvement": self._calculate_improvement(best, second),
            "message": self._get_significance_message(is_significant, confidence_level)
        }

    def _chi_squared_test(
        self,
        clicks_a: int,
        impressions_a: int,
        clicks_b: int,
        impressions_b: int
    ) -> tuple:
        """Perform chi-squared test for two variants."""
        # Observed frequencies
        observed = [
            [clicks_a, impressions_a - clicks_a],
            [clicks_b, impressions_b - clicks_b]
        ]

        # Perform test
        try:
            chi2, p_value, dof, expected = stats.chi2_contingency(observed)
            return chi2, p_value
        except ValueError:
            # If test fails, return non-significant
            return 0, 1.0

    def _calculate_improvement(self, winner, loser) -> float:
        """Calculate relative improvement percentage."""
        winner_ctr = winner.clicks / max(1, winner.impressions)
        loser_ctr = loser.clicks / max(1, loser.impressions)

        if loser_ctr == 0:
            return 0

        improvement = ((winner_ctr - loser_ctr) / loser_ctr) * 100
        return round(improvement, 1)

    def _get_significance_message(self, is_significant: bool, confidence: float) -> str:
        """Get human-readable significance message."""
        if is_significant:
            if confidence >= 99:
                return "Very strong evidence - winner is clearly better"
            elif confidence >= 95:
                return "Strong evidence - confident in winner"
            else:
                return "Moderate evidence - winner is likely better"
        else:
            if confidence >= 80:
                return "Approaching significance - continue testing"
            elif confidence >= 60:
                return "Some trend visible - need more data"
            else:
                return "No significant difference yet - continue testing"

    async def calculate_sample_size(
        self,
        baseline_ctr: float,
        minimum_detectable_effect: float,
        confidence_level: float = 0.95,
        power: float = 0.8
    ) -> int:
        """Calculate required sample size for desired statistical power."""
        # Z-scores
        alpha = 1 - confidence_level
        z_alpha = stats.norm.ppf(1 - alpha / 2)
        z_beta = stats.norm.ppf(power)

        # Expected CTRs
        p1 = baseline_ctr / 100
        p2 = p1 * (1 + minimum_detectable_effect / 100)

        # Pooled proportion
        p_pooled = (p1 + p2) / 2

        # Sample size formula
        numerator = (z_alpha * math.sqrt(2 * p_pooled * (1 - p_pooled)) +
                     z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
        denominator = (p2 - p1) ** 2

        if denominator == 0:
            return 10000  # Default large number

        n = numerator / denominator
        return int(math.ceil(n))

    async def calculate_test_duration(
        self,
        daily_impressions: int,
        required_sample_size: int,
        num_variants: int
    ) -> int:
        """Calculate estimated test duration in days."""
        total_required = required_sample_size * num_variants
        impressions_per_day = daily_impressions

        if impressions_per_day == 0:
            return 30  # Default to 30 days

        days = math.ceil(total_required / impressions_per_day)
        return max(3, min(days, 90))  # Between 3 and 90 days

    async def get_confidence_interval(
        self,
        clicks: int,
        impressions: int,
        confidence: float = 0.95
    ) -> tuple:
        """Calculate confidence interval for CTR."""
        if impressions == 0:
            return (0, 0)

        p = clicks / impressions
        z = stats.norm.ppf(1 - (1 - confidence) / 2)

        # Wilson score interval (better for small samples)
        denominator = 1 + z ** 2 / impressions
        center = (p + z ** 2 / (2 * impressions)) / denominator
        margin = (z * math.sqrt(p * (1 - p) / impressions +
                                z ** 2 / (4 * impressions ** 2))) / denominator

        lower = max(0, (center - margin) * 100)
        upper = min(100, (center + margin) * 100)

        return (round(lower, 2), round(upper, 2))
