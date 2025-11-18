from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import numpy as np
from scipy import stats
from app.models.thumbnail import ThumbnailTest, ThumbnailVariant
from app.models.title import TitleTest, TitleVariant


class AnalyticsService:
    async def calculate_statistical_significance(
        self,
        variants: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate statistical significance between variants using chi-square test"""
        if len(variants) < 2:
            return {"significant": False, "p_value": 1.0, "confidence": 0}

        # Prepare contingency table
        observed = []
        for v in variants:
            clicks = v.get('clicks', 0)
            impressions = v.get('impressions', 0)
            non_clicks = impressions - clicks
            observed.append([clicks, max(0, non_clicks)])

        observed = np.array(observed)

        # Check for sufficient data
        if np.any(observed.sum(axis=1) < 100):
            return {
                "significant": False,
                "p_value": 1.0,
                "confidence": 0,
                "message": "Insufficient data - need at least 100 impressions per variant"
            }

        # Chi-square test
        chi2, p_value, dof, expected = stats.chi2_contingency(observed)

        confidence = (1 - p_value) * 100
        significant = p_value < 0.05

        return {
            "significant": significant,
            "p_value": round(p_value, 4),
            "confidence": round(confidence, 2),
            "chi2_statistic": round(chi2, 4),
            "degrees_of_freedom": dof
        }

    async def get_test_results(
        self,
        test_id: int,
        db: AsyncSession,
        test_type: str = "thumbnail"
    ) -> Dict[str, Any]:
        """Get comprehensive test results"""
        if test_type == "thumbnail":
            test_query = select(ThumbnailTest).where(ThumbnailTest.id == test_id)
            variant_query = select(ThumbnailVariant).where(
                ThumbnailVariant.test_id == test_id
            ).order_by(ThumbnailVariant.variant_name)
        else:
            test_query = select(TitleTest).where(TitleTest.id == test_id)
            variant_query = select(TitleVariant).where(
                TitleVariant.test_id == test_id
            ).order_by(TitleVariant.variant_name)

        test_result = await db.execute(test_query)
        test = test_result.scalar_one_or_none()

        if not test:
            return {}

        variants_result = await db.execute(variant_query)
        variants = variants_result.scalars().all()

        # Prepare variant data
        variant_data = []
        for v in variants:
            ctr = (v.clicks / v.impressions * 100) if v.impressions > 0 else 0
            variant_data.append({
                "id": v.id,
                "name": v.variant_name,
                "impressions": v.impressions,
                "clicks": v.clicks,
                "ctr": round(ctr, 2),
                "is_winner": v.is_winner,
                "is_control": v.is_control
            })

        # Calculate significance
        significance = await self.calculate_statistical_significance(variant_data)

        # Determine winner
        winner = None
        if variant_data:
            best_variant = max(variant_data, key=lambda x: x['ctr'])
            if significance['significant']:
                winner = best_variant

        return {
            "test_id": test_id,
            "test_name": test.name,
            "status": test.status,
            "variants": variant_data,
            "significance": significance,
            "winner": winner,
            "total_impressions": sum(v['impressions'] for v in variant_data),
            "total_clicks": sum(v['clicks'] for v in variant_data),
            "test_duration": self._calculate_duration(test.start_date, test.end_date)
        }

    def _calculate_duration(
        self,
        start_date: Optional[datetime],
        end_date: Optional[datetime]
    ) -> str:
        """Calculate test duration as human-readable string"""
        if not start_date:
            return "Not started"

        end = end_date or datetime.utcnow()
        duration = end - start_date

        hours = duration.total_seconds() / 3600
        if hours < 24:
            return f"{int(hours)} hours"
        else:
            days = hours / 24
            return f"{int(days)} days"

    async def get_element_performance(
        self,
        user_id: int,
        db: AsyncSession,
        element_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Analyze performance of different thumbnail elements"""
        # Get all completed tests with variants
        query = select(ThumbnailVariant).join(ThumbnailTest).where(
            and_(
                ThumbnailTest.user_id == user_id,
                ThumbnailTest.status == "completed",
                ThumbnailVariant.impressions > 0
            )
        )

        result = await db.execute(query)
        variants = result.scalars().all()

        # Analyze elements
        element_stats = {}

        for variant in variants:
            elements = variant.elements or {}
            ctr = (variant.clicks / variant.impressions * 100) if variant.impressions > 0 else 0

            for element_name, element_value in elements.items():
                if element_type and element_name != element_type:
                    continue

                key = f"{element_name}:{element_value}"
                if key not in element_stats:
                    element_stats[key] = {
                        "element_type": element_name,
                        "element_value": element_value,
                        "ctrs": [],
                        "usage_count": 0
                    }

                element_stats[key]["ctrs"].append(ctr)
                element_stats[key]["usage_count"] += 1

        # Calculate averages and sort
        results = []
        for key, stats in element_stats.items():
            avg_ctr = np.mean(stats["ctrs"]) if stats["ctrs"] else 0
            results.append({
                "element_type": stats["element_type"],
                "element_value": stats["element_value"],
                "avg_ctr": round(avg_ctr, 2),
                "usage_count": stats["usage_count"],
                "min_ctr": round(min(stats["ctrs"]), 2) if stats["ctrs"] else 0,
                "max_ctr": round(max(stats["ctrs"]), 2) if stats["ctrs"] else 0
            })

        return sorted(results, key=lambda x: x['avg_ctr'], reverse=True)

    async def get_channel_ctr_trends(
        self,
        user_id: int,
        db: AsyncSession,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get CTR trends over time"""
        start_date = datetime.utcnow() - timedelta(days=days)

        query = select(ThumbnailTest).where(
            and_(
                ThumbnailTest.user_id == user_id,
                ThumbnailTest.created_at >= start_date
            )
        ).order_by(ThumbnailTest.created_at)

        result = await db.execute(query)
        tests = result.scalars().all()

        # Group by week
        weekly_data = {}
        for test in tests:
            week_key = test.created_at.strftime('%Y-W%W')
            if week_key not in weekly_data:
                weekly_data[week_key] = {
                    "tests": 0,
                    "total_impressions": 0,
                    "total_clicks": 0
                }

            weekly_data[week_key]["tests"] += 1

            # Sum variant performance
            for variant in test.variants:
                weekly_data[week_key]["total_impressions"] += variant.impressions
                weekly_data[week_key]["total_clicks"] += variant.clicks

        # Calculate weekly CTR
        trends = []
        for week, data in sorted(weekly_data.items()):
            ctr = (data["total_clicks"] / data["total_impressions"] * 100) \
                if data["total_impressions"] > 0 else 0
            trends.append({
                "week": week,
                "tests": data["tests"],
                "impressions": data["total_impressions"],
                "clicks": data["total_clicks"],
                "ctr": round(ctr, 2)
            })

        return {
            "trends": trends,
            "average_ctr": round(np.mean([t['ctr'] for t in trends]), 2) if trends else 0,
            "total_tests": sum(t['tests'] for t in trends)
        }

    async def get_test_summary(
        self,
        user_id: int,
        db: AsyncSession
    ) -> Dict[str, Any]:
        """Get summary statistics for all tests"""
        # Thumbnail tests
        thumb_query = select(
            func.count(ThumbnailTest.id).label('total'),
            func.sum(func.cast(ThumbnailTest.status == 'active', Integer)).label('active'),
            func.sum(func.cast(ThumbnailTest.status == 'completed', Integer)).label('completed')
        ).where(ThumbnailTest.user_id == user_id)

        thumb_result = await db.execute(thumb_query)
        thumb_stats = thumb_result.first()

        # Title tests
        title_query = select(
            func.count(TitleTest.id).label('total'),
            func.sum(func.cast(TitleTest.status == 'active', Integer)).label('active'),
            func.sum(func.cast(TitleTest.status == 'completed', Integer)).label('completed')
        ).where(TitleTest.user_id == user_id)

        title_result = await db.execute(title_query)
        title_stats = title_result.first()

        return {
            "thumbnail_tests": {
                "total": thumb_stats.total or 0,
                "active": thumb_stats.active or 0,
                "completed": thumb_stats.completed or 0
            },
            "title_tests": {
                "total": title_stats.total or 0,
                "active": title_stats.active or 0,
                "completed": title_stats.completed or 0
            }
        }

    async def export_test_report(
        self,
        test_id: int,
        db: AsyncSession,
        format: str = "json"
    ) -> Dict[str, Any]:
        """Export detailed test report"""
        results = await self.get_test_results(test_id, db)

        if format == "json":
            return results

        # Could add CSV, PDF export here
        return results


# Need to import Integer for the summary query
from sqlalchemy import Integer

analytics_service = AnalyticsService()
