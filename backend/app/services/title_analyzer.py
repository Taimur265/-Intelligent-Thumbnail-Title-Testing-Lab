"""Title analysis service for SEO and optimization."""
import re
from typing import List


class TitleAnalyzer:
    """Service for analyzing video titles."""

    # Power words that drive clicks
    POWER_WORDS = {
        "curiosity": ["secret", "hidden", "truth", "revealed", "discover", "mystery", "unknown"],
        "urgency": ["now", "today", "immediately", "quick", "fast", "instant", "hurry"],
        "excitement": ["amazing", "incredible", "awesome", "epic", "insane", "mind-blowing"],
        "value": ["free", "best", "ultimate", "complete", "guide", "tutorial", "tips"],
        "negative": ["mistake", "wrong", "avoid", "never", "stop", "worst", "fail"]
    }

    # SEO-friendly patterns
    SEO_PATTERNS = [
        r"how to",
        r"what is",
        r"why",
        r"\d+ (?:ways|tips|tricks|steps|reasons)",
        r"guide",
        r"tutorial",
        r"review",
        r"vs\.?",
        r"best"
    ]

    async def analyze(self, title_text: str) -> dict:
        """Analyze a title for quality and optimization."""
        # Basic metrics
        char_count = len(title_text)
        word_count = len(title_text.split())

        # Extract keywords
        keywords = self._extract_keywords(title_text)

        # Calculate emotion scores
        emotion_scores = self._calculate_emotion_scores(title_text)

        # Calculate readability
        readability = self._calculate_readability(title_text)

        # Calculate SEO score
        seo_score = self._calculate_seo_score(title_text)

        # Generate suggestions
        suggestions = self._generate_suggestions(
            title_text, char_count, keywords, emotion_scores, seo_score
        )

        # Predict CTR based on analysis
        predicted_ctr = self._predict_ctr(emotion_scores, seo_score, readability)

        return {
            "character_count": char_count,
            "word_count": word_count,
            "keywords": keywords,
            "emotion_scores": emotion_scores,
            "readability_score": round(readability, 1),
            "seo_score": round(seo_score, 1),
            "suggestions": suggestions,
            "predicted_ctr": round(predicted_ctr, 2)
        }

    def _extract_keywords(self, title: str) -> List[str]:
        """Extract important keywords from title."""
        # Remove common stop words
        stop_words = {
            "a", "an", "the", "is", "are", "was", "were", "be", "been",
            "being", "have", "has", "had", "do", "does", "did", "will",
            "would", "could", "should", "may", "might", "must", "shall",
            "to", "of", "in", "for", "on", "with", "at", "by", "from",
            "as", "into", "through", "during", "before", "after", "above",
            "below", "between", "under", "again", "further", "then", "once",
            "here", "there", "when", "where", "why", "how", "all", "each",
            "few", "more", "most", "other", "some", "such", "no", "nor",
            "not", "only", "own", "same", "so", "than", "too", "very",
            "can", "just", "don", "now", "and", "but", "or", "if", "this",
            "that", "these", "those", "i", "you", "he", "she", "it", "we", "they"
        }

        # Tokenize and filter
        words = re.findall(r'\b[a-zA-Z]+\b', title.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]

        # Return unique keywords maintaining order
        seen = set()
        unique_keywords = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique_keywords.append(kw)

        return unique_keywords[:10]

    def _calculate_emotion_scores(self, title: str) -> dict:
        """Calculate emotion trigger scores."""
        title_lower = title.lower()
        scores = {}

        for emotion, words in self.POWER_WORDS.items():
            count = sum(1 for word in words if word in title_lower)
            # Normalize to 0-1 scale
            scores[emotion] = min(1.0, count * 0.3)

        # Boost for punctuation
        if "!" in title:
            scores["excitement"] = min(1.0, scores.get("excitement", 0) + 0.2)
        if "?" in title:
            scores["curiosity"] = min(1.0, scores.get("curiosity", 0) + 0.2)

        # Numbers increase engagement
        if re.search(r'\d', title):
            scores["value"] = min(1.0, scores.get("value", 0) + 0.2)

        return scores

    def _calculate_readability(self, title: str) -> float:
        """Calculate readability score (0-100)."""
        score = 100.0

        # Penalize very long titles
        if len(title) > 70:
            score -= (len(title) - 70) * 0.5

        # Penalize very short titles
        if len(title) < 30:
            score -= (30 - len(title)) * 0.5

        # Penalize complex words (3+ syllables)
        words = title.split()
        complex_words = sum(1 for w in words if self._count_syllables(w) >= 3)
        score -= complex_words * 3

        # Penalize ALL CAPS (except acronyms)
        caps_words = sum(1 for w in words if w.isupper() and len(w) > 3)
        score -= caps_words * 5

        return max(0, min(100, score))

    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word (rough estimate)."""
        word = word.lower()
        count = 0
        vowels = "aeiouy"
        prev_was_vowel = False

        for char in word:
            is_vowel = char in vowels
            if is_vowel and not prev_was_vowel:
                count += 1
            prev_was_vowel = is_vowel

        # Adjust for silent e
        if word.endswith("e"):
            count -= 1

        return max(1, count)

    def _calculate_seo_score(self, title: str) -> float:
        """Calculate SEO optimization score (0-100)."""
        score = 50.0  # Base score
        title_lower = title.lower()

        # Check for SEO patterns
        for pattern in self.SEO_PATTERNS:
            if re.search(pattern, title_lower):
                score += 10

        # Optimal length (50-60 chars)
        if 50 <= len(title) <= 60:
            score += 15
        elif 40 <= len(title) <= 70:
            score += 10

        # Contains numbers
        if re.search(r'\d', title):
            score += 10

        # Not too many capital letters
        caps_ratio = sum(1 for c in title if c.isupper()) / max(1, len(title))
        if caps_ratio < 0.3:
            score += 5

        # Keywords at the beginning
        words = title.split()
        if words and len(words[0]) > 3 and words[0][0].isupper():
            score += 5

        return min(100, score)

    def _generate_suggestions(
        self,
        title: str,
        char_count: int,
        keywords: List[str],
        emotion_scores: dict,
        seo_score: float
    ) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []

        # Length suggestions
        if char_count > 70:
            suggestions.append(
                f"Title is {char_count} characters. Consider shortening to under 70 for better display."
            )
        elif char_count < 40:
            suggestions.append(
                "Title is quite short. Add more descriptive keywords for better SEO."
            )

        # Emotion suggestions
        max_emotion = max(emotion_scores.values()) if emotion_scores else 0
        if max_emotion < 0.3:
            suggestions.append(
                "Add power words to increase emotional impact (e.g., 'amazing', 'secret', 'ultimate')."
            )

        # SEO suggestions
        if seo_score < 60:
            suggestions.append(
                "Consider adding SEO patterns like 'How to', numbers, or 'Guide'."
            )

        # Pattern-specific suggestions
        if not re.search(r'\d', title):
            suggestions.append(
                "Numbers in titles often perform better (e.g., '5 Tips', '10 Ways')."
            )

        if "?" not in title and emotion_scores.get("curiosity", 0) < 0.3:
            suggestions.append(
                "Consider using a question to spark curiosity."
            )

        return suggestions

    def _predict_ctr(
        self,
        emotion_scores: dict,
        seo_score: float,
        readability: float
    ) -> float:
        """Predict CTR based on title analysis."""
        base_ctr = 4.0

        # Emotion impact
        avg_emotion = sum(emotion_scores.values()) / max(1, len(emotion_scores))
        base_ctr += avg_emotion * 2

        # SEO impact
        base_ctr += (seo_score - 50) / 50

        # Readability impact
        base_ctr += (readability - 70) / 100

        return max(1.0, min(15.0, base_ctr))
