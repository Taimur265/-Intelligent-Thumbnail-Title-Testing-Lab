import anthropic
from typing import List, Dict, Any, Optional
import json
import re
from app.core.config import settings


class AIService:
    def __init__(self):
        self.client = None
        if settings.ANTHROPIC_API_KEY:
            self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def generate_titles(
        self,
        topic: str,
        keywords: Optional[List[str]] = None,
        style: str = "engaging",
        target_length: int = 60,
        num_variants: int = 5,
        include_emoji: bool = False
    ) -> List[Dict[str, Any]]:
        """Generate title variants using Claude"""
        if not self.client:
            return self._generate_fallback_titles(topic, num_variants)

        style_instructions = {
            "engaging": "Create titles that spark curiosity and emotional engagement",
            "clickbait": "Create attention-grabbing titles with strong hooks (but not misleading)",
            "informative": "Create clear, descriptive titles that explain the content",
            "question": "Create titles as intriguing questions"
        }

        keywords_text = f"Include these keywords if possible: {', '.join(keywords)}" if keywords else ""
        emoji_text = "Include relevant emojis in some titles" if include_emoji else "Do not use emojis"

        prompt = f"""Generate {num_variants} YouTube video title variants for the following topic:

Topic: {topic}

Style: {style_instructions.get(style, style_instructions['engaging'])}

Requirements:
- Each title should be under {target_length} characters
- {keywords_text}
- {emoji_text}
- Vary the approach (numbers, questions, how-to, statements, etc.)
- Focus on click-worthiness while remaining accurate

Return the titles as a JSON array with this format:
[
  {{
    "title": "The title text",
    "emotion": "primary emotion (curiosity, urgency, excitement, etc.)",
    "hook_type": "the type of hook used (number, question, how-to, etc.)"
  }}
]

Return ONLY the JSON array, no other text."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )

            response_text = message.content[0].text
            titles_data = json.loads(response_text)

            # Process and return
            results = []
            for item in titles_data:
                title = item.get("title", "")
                results.append({
                    "title": title,
                    "character_count": len(title),
                    "emotion_scores": self._analyze_emotions(title, item.get("emotion", "")),
                    "keywords": self._extract_keywords(title),
                    "hook_type": item.get("hook_type", "unknown")
                })

            return results

        except Exception as e:
            print(f"AI title generation error: {e}")
            return self._generate_fallback_titles(topic, num_variants)

    def _generate_fallback_titles(self, topic: str, num_variants: int) -> List[Dict[str, Any]]:
        """Generate fallback titles when AI is unavailable"""
        templates = [
            f"How to {topic} - Complete Guide",
            f"The Ultimate {topic} Tutorial",
            f"{topic}: Everything You Need to Know",
            f"Why {topic} Changes Everything",
            f"10 Things About {topic} You Didn't Know"
        ]

        results = []
        for i in range(min(num_variants, len(templates))):
            title = templates[i]
            results.append({
                "title": title,
                "character_count": len(title),
                "emotion_scores": {"curiosity": 0.7, "interest": 0.6},
                "keywords": topic.split(),
                "hook_type": "template"
            })

        return results

    def _analyze_emotions(self, title: str, primary_emotion: str) -> Dict[str, float]:
        """Analyze emotional triggers in title"""
        emotions = {
            "curiosity": 0.0,
            "urgency": 0.0,
            "excitement": 0.0,
            "fear": 0.0,
            "desire": 0.0
        }

        title_lower = title.lower()

        # Curiosity triggers
        if any(word in title_lower for word in ["secret", "hidden", "truth", "reveal", "?", "why", "how"]):
            emotions["curiosity"] = 0.8

        # Urgency triggers
        if any(word in title_lower for word in ["now", "today", "immediately", "urgent", "must", "need"]):
            emotions["urgency"] = 0.8

        # Excitement triggers
        if any(word in title_lower for word in ["amazing", "incredible", "awesome", "!", "best", "top"]):
            emotions["excitement"] = 0.8

        # Fear triggers
        if any(word in title_lower for word in ["mistake", "wrong", "avoid", "never", "danger", "warning"]):
            emotions["fear"] = 0.7

        # Desire triggers
        if any(word in title_lower for word in ["want", "get", "achieve", "success", "rich", "easy"]):
            emotions["desire"] = 0.7

        # Set primary emotion higher
        if primary_emotion.lower() in emotions:
            emotions[primary_emotion.lower()] = max(emotions[primary_emotion.lower()], 0.9)

        return emotions

    def _extract_keywords(self, title: str) -> List[str]:
        """Extract keywords from title"""
        # Remove common words
        stop_words = {"the", "a", "an", "is", "are", "was", "were", "to", "of", "in", "for",
                     "on", "with", "at", "by", "from", "you", "your", "this", "that", "it"}

        words = re.findall(r'\b\w+\b', title.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]

        return keywords[:10]

    async def analyze_title(self, title: str) -> Dict[str, Any]:
        """Analyze a title for SEO and engagement"""
        character_count = len(title)
        word_count = len(title.split())
        keywords = self._extract_keywords(title)
        emotions = self._analyze_emotions(title, "")

        # Calculate scores
        readability_score = min(1.0, 10 / max(1, abs(word_count - 8)))

        # SEO score based on length and keyword presence
        length_score = 1.0 if 40 <= character_count <= 60 else 0.7
        keyword_score = min(1.0, len(keywords) / 5)
        seo_score = (length_score + keyword_score) / 2

        # Generate suggestions
        suggestions = []
        if character_count > 60:
            suggestions.append("Title is too long. Consider shortening to under 60 characters.")
        if character_count < 30:
            suggestions.append("Title is too short. Add more descriptive words.")
        if not any(emotions[e] > 0.5 for e in emotions):
            suggestions.append("Add emotional triggers to increase engagement.")
        if word_count < 4:
            suggestions.append("Add more keywords for better SEO.")

        return {
            "character_count": character_count,
            "word_count": word_count,
            "emotion_scores": emotions,
            "keywords": keywords,
            "readability_score": round(readability_score, 2),
            "seo_score": round(seo_score, 2),
            "suggestions": suggestions
        }

    async def get_improvement_suggestions(
        self,
        image_analysis: Dict[str, Any],
        category: Optional[str] = None
    ) -> List[str]:
        """Get AI-powered improvement suggestions for thumbnail"""
        if not self.client:
            return self._generate_fallback_suggestions(image_analysis)

        prompt = f"""Analyze this thumbnail composition data and provide specific improvement suggestions:

Composition Analysis:
- Brightness: {image_analysis.get('brightness', 'N/A')}
- Contrast: {image_analysis.get('contrast', 'N/A')}
- Saturation: {image_analysis.get('saturation', 'N/A')}
- Complexity: {image_analysis.get('complexity', 'N/A')}
- Face count: {image_analysis.get('face_count', 0)}
- Dominant colors: {image_analysis.get('colors', [])}

Category: {category or 'General'}

Provide 3-5 specific, actionable suggestions to improve click-through rate.
Return as a JSON array of strings.
Return ONLY the JSON array."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )

            response_text = message.content[0].text
            suggestions = json.loads(response_text)
            return suggestions

        except Exception as e:
            print(f"AI suggestion error: {e}")
            return self._generate_fallback_suggestions(image_analysis)

    def _generate_fallback_suggestions(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate fallback suggestions"""
        suggestions = []

        brightness = analysis.get('brightness', 0.5)
        contrast = analysis.get('contrast', 0.3)
        saturation = analysis.get('saturation', 0.5)
        face_count = analysis.get('face_count', 0)

        if brightness < 0.4:
            suggestions.append("Increase brightness to make the thumbnail more visible in search results")
        if brightness > 0.8:
            suggestions.append("Reduce brightness slightly to add depth and contrast")

        if contrast < 0.3:
            suggestions.append("Increase contrast to make elements stand out more")

        if saturation < 0.4:
            suggestions.append("Boost color saturation to make the thumbnail more eye-catching")

        if face_count == 0:
            suggestions.append("Consider adding a face - thumbnails with faces typically get higher CTR")
        elif face_count > 2:
            suggestions.append("Focus on fewer faces to create a clearer focal point")

        if not suggestions:
            suggestions.append("Add bold text overlay to communicate the video's value proposition")

        return suggestions


ai_service = AIService()
