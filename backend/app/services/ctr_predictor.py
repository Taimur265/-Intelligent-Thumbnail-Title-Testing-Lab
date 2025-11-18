"""CTR prediction service using ML model."""
import pickle
from typing import Optional
import numpy as np

from app.core.config import settings


class CTRPredictor:
    """Service for predicting thumbnail CTR using ML."""

    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load the trained CTR prediction model."""
        try:
            with open(settings.CTR_MODEL_PATH, 'rb') as f:
                self.model = pickle.load(f)
        except FileNotFoundError:
            # Use default heuristic-based prediction
            self.model = None

    async def predict(
        self,
        image_url: str,
        elements: Optional[dict] = None,
        channel_category: Optional[str] = None
    ) -> dict:
        """Predict CTR for a thumbnail."""
        # Extract features from elements
        features = self._extract_features(elements or {})

        if self.model:
            # Use trained model
            prediction = self.model.predict([features])[0]
            confidence = 0.85  # Would come from model
        else:
            # Use heuristic-based prediction
            prediction, confidence = self._heuristic_predict(elements or {})

        # Generate improvement suggestions
        suggestions = self._generate_suggestions(elements or {}, prediction)

        # Calculate element scores
        element_scores = self._score_elements(elements or {})

        # Compare to category average
        category_avg = self._get_category_average(channel_category)
        comparison = ((prediction - category_avg) / category_avg * 100) if category_avg > 0 else 0

        return {
            "predicted_ctr": round(prediction, 2),
            "confidence": round(confidence, 2),
            "improvement_suggestions": suggestions,
            "element_scores": element_scores,
            "comparison_to_average": round(comparison, 1)
        }

    def _extract_features(self, elements: dict) -> list:
        """Extract ML features from elements."""
        features = []

        # Face features
        faces = elements.get("faces", [])
        features.append(len(faces))  # face_count
        features.append(sum(f.get("size_ratio", 0) for f in faces))  # total_face_area
        features.append(1 if any(f.get("position") == "center" for f in faces) else 0)  # face_centered

        # Text features
        text = elements.get("text", [])
        features.append(len(text))  # text_count
        features.append(1 if text else 0)  # has_text

        # Color features
        colors = elements.get("colors", {})
        features.append(colors.get("brightness", 0.5))  # brightness
        features.append(colors.get("saturation", 0.5))  # saturation

        # Object features
        objects = elements.get("objects", [])
        features.append(len(objects))  # object_count

        return features

    def _heuristic_predict(self, elements: dict) -> tuple:
        """Heuristic-based CTR prediction when no model is available."""
        base_ctr = 4.0  # Average YouTube CTR

        # Face bonus
        faces = elements.get("faces", [])
        if faces:
            base_ctr += 1.0
            # Large face bonus
            if any(f.get("size_ratio", 0) > 0.15 for f in faces):
                base_ctr += 0.5
            # Centered face bonus
            if any(f.get("position") == "center" for f in faces):
                base_ctr += 0.3

        # Color analysis
        colors = elements.get("colors", {})
        brightness = colors.get("brightness", 0.5)
        saturation = colors.get("saturation", 0.5)

        # High saturation bonus
        if saturation > 0.6:
            base_ctr += 0.5

        # Good brightness bonus
        if 0.4 < brightness < 0.7:
            base_ctr += 0.3

        # Text presence
        text = elements.get("text", [])
        if text:
            base_ctr += 0.4

        # Clamp to reasonable range
        predicted_ctr = max(1.0, min(15.0, base_ctr))

        # Confidence based on available data
        confidence = 0.6
        if faces:
            confidence += 0.1
        if colors:
            confidence += 0.1
        if text:
            confidence += 0.05

        return predicted_ctr, min(0.95, confidence)

    def _generate_suggestions(self, elements: dict, predicted_ctr: float) -> list:
        """Generate improvement suggestions based on analysis."""
        suggestions = []

        faces = elements.get("faces", [])
        colors = elements.get("colors", {})
        text = elements.get("text", [])

        # Face suggestions
        if not faces:
            suggestions.append({
                "type": "face",
                "priority": "high",
                "message": "Add a face to increase engagement. Thumbnails with faces get 38% more clicks.",
                "potential_improvement": 1.5
            })
        elif faces and all(f.get("size_ratio", 0) < 0.1 for f in faces):
            suggestions.append({
                "type": "face",
                "priority": "medium",
                "message": "Make the face larger. Faces should occupy at least 15% of the thumbnail.",
                "potential_improvement": 0.5
            })

        # Color suggestions
        saturation = colors.get("saturation", 0.5)
        brightness = colors.get("brightness", 0.5)

        if saturation < 0.4:
            suggestions.append({
                "type": "color",
                "priority": "medium",
                "message": "Increase color saturation for more visual pop.",
                "potential_improvement": 0.5
            })

        if brightness < 0.3:
            suggestions.append({
                "type": "color",
                "priority": "medium",
                "message": "Brighten the image. Dark thumbnails perform poorly in feeds.",
                "potential_improvement": 0.4
            })
        elif brightness > 0.8:
            suggestions.append({
                "type": "color",
                "priority": "low",
                "message": "Reduce brightness slightly for better contrast.",
                "potential_improvement": 0.2
            })

        # Text suggestions
        if not text:
            suggestions.append({
                "type": "text",
                "priority": "medium",
                "message": "Consider adding 2-4 words of bold text to reinforce the topic.",
                "potential_improvement": 0.4
            })

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        suggestions.sort(key=lambda x: priority_order.get(x["priority"], 3))

        return suggestions

    def _score_elements(self, elements: dict) -> dict:
        """Score individual element categories."""
        scores = {}

        # Face score
        faces = elements.get("faces", [])
        if not faces:
            scores["face"] = 0
        else:
            score = 50  # Base score for having a face
            if any(f.get("size_ratio", 0) > 0.15 for f in faces):
                score += 30
            if any(f.get("position") == "center" for f in faces):
                score += 20
            scores["face"] = min(100, score)

        # Color score
        colors = elements.get("colors", {})
        score = 50
        saturation = colors.get("saturation", 0.5)
        brightness = colors.get("brightness", 0.5)

        if saturation > 0.5:
            score += 25
        if 0.3 < brightness < 0.7:
            score += 25
        scores["color"] = min(100, score)

        # Text score
        text = elements.get("text", [])
        if text:
            scores["text"] = 75
        else:
            scores["text"] = 30

        # Overall composition
        scores["overall"] = int(sum(scores.values()) / len(scores))

        return scores

    def _get_category_average(self, category: Optional[str]) -> float:
        """Get average CTR for a category."""
        # Default category averages (would come from database)
        averages = {
            "gaming": 5.5,
            "education": 4.0,
            "entertainment": 6.0,
            "howto": 4.5,
            "music": 3.5,
            "news": 3.0,
            "sports": 5.0,
            "tech": 4.5,
            "vlog": 5.5,
        }
        return averages.get(category, 4.5)


class CTRModelTrainer:
    """Trainer for CTR prediction model."""

    def __init__(self):
        self.model = None

    async def train(self, training_data: list):
        """Train the CTR prediction model."""
        from sklearn.ensemble import RandomForestRegressor

        X = []
        y = []

        for data in training_data:
            features = self._extract_features(data["features"])
            X.append(features)
            y.append(data["actual_ctr"])

        X = np.array(X)
        y = np.array(y)

        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.model.fit(X, y)

        # Save model
        with open(settings.CTR_MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)

        return {"status": "success", "samples_trained": len(training_data)}

    def _extract_features(self, features: dict) -> list:
        """Extract feature vector from features dict."""
        predictor = CTRPredictor()
        return predictor._extract_features(features)
