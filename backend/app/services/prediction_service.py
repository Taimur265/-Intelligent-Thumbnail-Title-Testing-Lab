import numpy as np
from typing import Dict, Any, List, Optional
from sklearn.ensemble import RandomForestRegressor
import joblib
import os
from app.services.image_service import image_service


class PredictionService:
    def __init__(self):
        self.model = None
        self.model_path = "/tmp/thumbnail_lab/ctr_model.joblib"
        self._initialize_model()

    def _initialize_model(self):
        """Initialize or load the CTR prediction model"""
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
            except Exception:
                self._create_base_model()
        else:
            self._create_base_model()

    def _create_base_model(self):
        """Create a base model with synthetic training data"""
        # Create synthetic training data based on known CTR factors
        np.random.seed(42)
        n_samples = 1000

        # Features: brightness, contrast, saturation, complexity, face_count,
        # text_presence, color_vibrancy, edge_density
        X = np.random.rand(n_samples, 8)

        # Generate CTR based on known factors
        y = (
            0.02 +  # base CTR
            X[:, 0] * 0.01 +  # brightness (moderate positive)
            X[:, 1] * 0.015 +  # contrast (positive)
            X[:, 2] * 0.02 +  # saturation (strong positive)
            (1 - X[:, 3]) * 0.01 +  # complexity (negative - simpler is better)
            np.minimum(X[:, 4] * 3, 2) * 0.02 +  # face count (positive up to 2)
            X[:, 5] * 0.015 +  # text presence (positive)
            X[:, 6] * 0.01 +  # color vibrancy
            np.random.normal(0, 0.005, n_samples)  # noise
        )

        # Clip CTR to realistic range
        y = np.clip(y, 0.01, 0.15)

        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.model.fit(X, y)

        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.model, self.model_path)

    def extract_features(self, image_analysis: Dict[str, Any]) -> np.ndarray:
        """Extract features from image analysis for prediction"""
        features = [
            image_analysis.get('brightness', 0.5),
            image_analysis.get('contrast', 0.3),
            image_analysis.get('saturation', 0.5),
            image_analysis.get('complexity', 0.3),
            min(image_analysis.get('face_count', 0) / 3, 1.0),
            1.0 if image_analysis.get('has_text', False) else 0.0,
            self._calculate_color_vibrancy(image_analysis.get('colors', [])),
            image_analysis.get('complexity', 0.3)
        ]
        return np.array(features).reshape(1, -1)

    def _calculate_color_vibrancy(self, colors: List[str]) -> float:
        """Calculate overall color vibrancy from palette"""
        if not colors:
            return 0.5

        total_vibrancy = 0
        for color in colors:
            try:
                # Convert hex to RGB
                hex_color = color.lstrip('#')
                r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

                # Calculate saturation as vibrancy proxy
                max_c = max(r, g, b)
                min_c = min(r, g, b)
                if max_c > 0:
                    saturation = (max_c - min_c) / max_c
                    total_vibrancy += saturation
            except Exception:
                continue

        return total_vibrancy / len(colors) if colors else 0.5

    async def predict_ctr(
        self,
        image_data: str,
        category: Optional[str] = None
    ) -> Dict[str, Any]:
        """Predict CTR for a thumbnail image"""
        # Analyze image
        analysis = image_service.analyze_composition(image_data)

        # Extract features
        features = self.extract_features(analysis)

        # Predict CTR
        predicted_ctr = self.model.predict(features)[0]

        # Calculate confidence based on feature completeness
        confidence = self._calculate_confidence(analysis)

        # Get element scores
        element_scores = self._get_element_scores(analysis)

        # Generate suggestions
        from app.services.ai_service import ai_service
        suggestions = await ai_service.get_improvement_suggestions(analysis, category)

        # Identify strengths and weaknesses
        strengths, weaknesses = self._identify_strengths_weaknesses(analysis, element_scores)

        return {
            "predicted_ctr": round(predicted_ctr * 100, 2),  # Return as percentage
            "confidence": round(confidence, 2),
            "element_scores": element_scores,
            "improvement_suggestions": suggestions,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "raw_analysis": analysis
        }

    def _calculate_confidence(self, analysis: Dict[str, Any]) -> float:
        """Calculate prediction confidence"""
        confidence = 0.7  # Base confidence

        # Increase for presence of key elements
        if analysis.get('face_count', 0) > 0:
            confidence += 0.1

        if len(analysis.get('colors', [])) >= 3:
            confidence += 0.05

        # Decrease for unusual values
        if analysis.get('brightness', 0.5) < 0.2 or analysis.get('brightness', 0.5) > 0.9:
            confidence -= 0.1

        return min(0.95, max(0.5, confidence))

    def _get_element_scores(self, analysis: Dict[str, Any]) -> Dict[str, float]:
        """Score individual elements"""
        scores = {}

        # Brightness score (optimal around 0.5-0.7)
        brightness = analysis.get('brightness', 0.5)
        scores['brightness'] = 1.0 - abs(brightness - 0.6) * 2

        # Contrast score (higher is generally better)
        contrast = analysis.get('contrast', 0.3)
        scores['contrast'] = min(contrast * 2, 1.0)

        # Saturation score (higher is generally better for thumbnails)
        saturation = analysis.get('saturation', 0.5)
        scores['saturation'] = min(saturation * 1.5, 1.0)

        # Complexity score (lower is generally better)
        complexity = analysis.get('complexity', 0.3)
        scores['simplicity'] = 1.0 - complexity

        # Face score
        face_count = analysis.get('face_count', 0)
        if face_count == 0:
            scores['faces'] = 0.3
        elif face_count <= 2:
            scores['faces'] = 1.0
        else:
            scores['faces'] = 0.6

        return {k: round(v, 2) for k, v in scores.items()}

    def _identify_strengths_weaknesses(
        self,
        analysis: Dict[str, Any],
        scores: Dict[str, float]
    ) -> tuple:
        """Identify strengths and weaknesses"""
        strengths = []
        weaknesses = []

        for element, score in scores.items():
            if score >= 0.7:
                if element == 'brightness':
                    strengths.append("Good brightness level for visibility")
                elif element == 'contrast':
                    strengths.append("High contrast makes elements stand out")
                elif element == 'saturation':
                    strengths.append("Vibrant colors attract attention")
                elif element == 'simplicity':
                    strengths.append("Clean, uncluttered composition")
                elif element == 'faces':
                    strengths.append("Faces create personal connection")
            elif score < 0.5:
                if element == 'brightness':
                    weaknesses.append("Brightness could be optimized")
                elif element == 'contrast':
                    weaknesses.append("Low contrast may make elements hard to see")
                elif element == 'saturation':
                    weaknesses.append("Colors appear muted")
                elif element == 'simplicity':
                    weaknesses.append("Image appears cluttered")
                elif element == 'faces':
                    weaknesses.append("Consider adding a face for better engagement")

        return strengths, weaknesses

    async def batch_predict(self, image_data_list: List[str]) -> List[Dict[str, Any]]:
        """Predict CTR for multiple thumbnails"""
        results = []
        for image_data in image_data_list:
            result = await self.predict_ctr(image_data)
            results.append(result)
        return results

    def update_model(self, training_data: List[Dict[str, Any]]):
        """Update model with new training data"""
        if not training_data:
            return

        X = []
        y = []

        for item in training_data:
            if 'features' in item and 'ctr' in item:
                X.append(item['features'])
                y.append(item['ctr'])

        if X:
            X = np.array(X)
            y = np.array(y)

            # Partial fit or retrain
            self.model.fit(X, y)
            joblib.dump(self.model, self.model_path)


prediction_service = PredictionService()
