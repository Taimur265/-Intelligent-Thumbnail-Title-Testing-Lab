"""Title generation service using AI."""
from typing import List, Optional
import httpx

from app.core.config import settings


class TitleGenerator:
    """Service for generating video titles using Claude API."""

    def __init__(self):
        self.api_key = settings.ANTHROPIC_API_KEY

    async def generate(
        self,
        topic: str,
        keywords: List[str] = None,
        style: str = "engaging",
        num_variants: int = 5,
        max_length: int = 100,
        target_emotion: Optional[str] = None
    ) -> List[dict]:
        """Generate title variants using AI."""
        if not self.api_key:
            # Return template-based titles if no API key
            return self._generate_template_titles(
                topic, keywords or [], style, num_variants, max_length
            )

        # Build prompt for Claude
        prompt = self._build_prompt(
            topic, keywords or [], style, num_variants, max_length, target_emotion
        )

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json"
                    },
                    json={
                        "model": "claude-3-haiku-20240307",
                        "max_tokens": 1024,
                        "messages": [
                            {"role": "user", "content": prompt}
                        ]
                    },
                    timeout=30.0
                )

                if response.status_code == 200:
                    result = response.json()
                    text = result["content"][0]["text"]
                    return self._parse_titles(text, num_variants)
                else:
                    # Fall back to templates
                    return self._generate_template_titles(
                        topic, keywords or [], style, num_variants, max_length
                    )

        except Exception:
            return self._generate_template_titles(
                topic, keywords or [], style, num_variants, max_length
            )

    def _build_prompt(
        self,
        topic: str,
        keywords: List[str],
        style: str,
        num_variants: int,
        max_length: int,
        target_emotion: Optional[str]
    ) -> str:
        """Build the prompt for title generation."""
        style_instructions = {
            "engaging": "Make them compelling and click-worthy while being honest",
            "informative": "Focus on clearly communicating what the video teaches",
            "clickbait": "Use curiosity gaps and emotional triggers (but don't mislead)",
            "professional": "Keep them clean, clear, and authoritative"
        }

        emotion_instructions = ""
        if target_emotion:
            emotion_map = {
                "curiosity": "Create titles that make viewers wonder 'what happens next?'",
                "urgency": "Include time-sensitive language or FOMO triggers",
                "excitement": "Use energetic language and exclamation points"
            }
            emotion_instructions = emotion_map.get(target_emotion, "")

        keywords_text = f"Include these keywords where natural: {', '.join(keywords)}" if keywords else ""

        prompt = f"""Generate {num_variants} YouTube video title variants for the following topic:

Topic: {topic}

Requirements:
- Maximum {max_length} characters each
- Style: {style_instructions.get(style, style_instructions['engaging'])}
{f'- {emotion_instructions}' if emotion_instructions else ''}
{f'- {keywords_text}' if keywords_text else ''}

For each title, also provide:
1. The emotion scores (curiosity, urgency, excitement) from 0-1
2. Key keywords in the title

Format each title as:
TITLE: [the title]
EMOTIONS: curiosity=X, urgency=X, excitement=X
KEYWORDS: word1, word2, word3

Generate the titles now:"""

        return prompt

    def _parse_titles(self, text: str, num_variants: int) -> List[dict]:
        """Parse generated titles from AI response."""
        titles = []
        current_title = {}

        for line in text.split('\n'):
            line = line.strip()
            if line.startswith('TITLE:'):
                if current_title.get('text'):
                    titles.append(current_title)
                current_title = {'text': line[6:].strip()}
            elif line.startswith('EMOTIONS:'):
                emotions = {}
                parts = line[9:].split(',')
                for part in parts:
                    if '=' in part:
                        key, value = part.split('=')
                        try:
                            emotions[key.strip()] = float(value.strip())
                        except ValueError:
                            emotions[key.strip()] = 0.5
                current_title['emotion_scores'] = emotions
            elif line.startswith('KEYWORDS:'):
                keywords = [k.strip() for k in line[9:].split(',')]
                current_title['keywords'] = keywords

        if current_title.get('text'):
            titles.append(current_title)

        # Ensure we have the right number
        return titles[:num_variants]

    def _generate_template_titles(
        self,
        topic: str,
        keywords: List[str],
        style: str,
        num_variants: int,
        max_length: int
    ) -> List[dict]:
        """Generate titles using templates when API is unavailable."""
        templates = {
            "engaging": [
                "How {topic} Changed Everything",
                "{topic}: What They Don't Tell You",
                "The Truth About {topic}",
                "Why {topic} Matters More Than You Think",
                "{topic} Explained in 10 Minutes"
            ],
            "informative": [
                "{topic}: Complete Guide",
                "Understanding {topic}: A Deep Dive",
                "{topic} Tutorial for Beginners",
                "Everything You Need to Know About {topic}",
                "{topic}: Step-by-Step Guide"
            ],
            "clickbait": [
                "I Tried {topic} and This Happened...",
                "{topic}: You Won't Believe This!",
                "The {topic} Secret Nobody Talks About",
                "{topic} Will Blow Your Mind",
                "Stop Making This {topic} Mistake!"
            ],
            "professional": [
                "{topic}: Best Practices",
                "Mastering {topic}",
                "{topic} Fundamentals",
                "Professional Guide to {topic}",
                "Expert Analysis: {topic}"
            ]
        }

        selected_templates = templates.get(style, templates["engaging"])
        titles = []

        for i in range(min(num_variants, len(selected_templates))):
            title_text = selected_templates[i].format(topic=topic)

            # Truncate if too long
            if len(title_text) > max_length:
                title_text = title_text[:max_length-3] + "..."

            # Generate fake emotion scores
            base_emotions = {
                "engaging": {"curiosity": 0.7, "urgency": 0.4, "excitement": 0.6},
                "informative": {"curiosity": 0.5, "urgency": 0.2, "excitement": 0.3},
                "clickbait": {"curiosity": 0.9, "urgency": 0.7, "excitement": 0.8},
                "professional": {"curiosity": 0.4, "urgency": 0.3, "excitement": 0.4}
            }

            titles.append({
                "text": title_text,
                "emotion_scores": base_emotions.get(style, base_emotions["engaging"]),
                "keywords": keywords if keywords else [topic.split()[0]] if topic else []
            })

        return titles
