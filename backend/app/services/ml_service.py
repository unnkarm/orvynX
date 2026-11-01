import logging
from typing import Any, Dict, List, Tuple
import numpy as np
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)


class CricketMLService:
    """
    Scikit-learn powered ML analysis for batting video deliveries:
    - Outlier detection (IsolationForest + Statistical 1.5 SD z-scores)
    - Delivery clustering (K-Means)
    - Technique consistency index (0-100)
    - Automated coaching takeaways
    """

    def process_session(self, deliveries: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any], Dict[str, Any]]:
        """
        Takes raw delivery readings, applies ML analysis, and outputs:
        - enriched deliveries with `isOutlier` flag
        - summary statistics
        - ml insights (clusters, score, coach takeaways)
        """
        if not deliveries:
            return [], {}, {}

        n = len(deliveries)
        head_vals = np.array([d["head"] for d in deliveries], dtype=float)
        front_foot_vals = np.array([d["frontFoot"] for d in deliveries], dtype=float)
        knee_vals = np.array([d["kneeAngle"] for d in deliveries], dtype=float)
        lean_vals = np.array([d["torsoLean"] for d in deliveries], dtype=float)

        mean_head = float(np.mean(head_vals))
        sd_head = float(np.std(head_vals)) or 0.001
        mean_front_foot = float(np.mean(front_foot_vals))
        sd_front_foot = float(np.std(front_foot_vals)) or 0.001
        stance_spread = float(np.max(knee_vals) - np.min(knee_vals))

        # Build feature matrix: shape (n, 4)
        X = np.column_stack([head_vals, front_foot_vals, knee_vals, lean_vals])

        # 1. Scikit-learn Outlier Detection: Isolation Forest
        # If we have at least 4 deliveries, fit IsolationForest
        ml_outlier_flags = [False] * n
        if n >= 4:
            try:
                iso = IsolationForest(contamination=0.25, random_state=42)
                preds = iso.fit_predict(X)
                # IsolationForest predicts -1 for anomalies, 1 for normal
                ml_outlier_flags = [p == -1 for p in preds]
            except Exception as e:
                logger.warning(f"IsolationForest fitting note: {e}")

        # 2. Protocol 1.5 SD rule (from Orvyn cricket protocol in frontend)
        stat_outlier_flags = [
            abs(head - mean_head) > (1.5 * sd_head) or abs(ff - mean_front_foot) > (1.5 * sd_front_foot)
            for head, ff in zip(head_vals, front_foot_vals)
        ]

        # Combine ML and statistical outlier flags
        enriched_deliveries = []
        flagged_deliveries_indices = []
        for i, d in enumerate(deliveries):
            is_outlier = bool(stat_outlier_flags[i] or ml_outlier_flags[i])
            if is_outlier:
                flagged_deliveries_indices.append(d["delivery"])
            enriched_deliveries.append({
                **d,
                "isOutlier": is_outlier,
            })

        # 3. Scikit-learn K-Means Clustering (Group into Movement Patterns)
        clusters = []
        if n >= 4:
            try:
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(X)
                kmeans = KMeans(n_clusters=min(2, n), random_state=42, n_init=10)
                cluster_labels = kmeans.fit_predict(X_scaled)
                clusters = [int(c) for c in cluster_labels]
            except Exception as e:
                logger.warning(f"K-Means clustering note: {e}")
                clusters = [0] * n
        else:
            clusters = [0] * n

        # 4. Technique Consistency Score (0 - 100)
        # Based on stance spread penalty and head displacement stability
        base_score = 100.0
        # Ideal stance spread <= 5 degrees, penalty beyond that
        stance_penalty = max(0.0, (stance_spread - 4.0) * 2.5)
        # Head movement penalty
        head_penalty = max(0.0, (mean_head - 2.5) * 6.0) + (sd_head * 5.0)
        consistency_score = round(float(np.clip(base_score - stance_penalty - head_penalty, 50.0, 98.0)), 1)

        # 5. Coaching Insights
        if flagged_deliveries_indices:
            flagged_str = " and ".join(str(x) for x in flagged_deliveries_indices)
            takeaway = (
                f"Deliveries {flagged_str} stand out from the rest of the session on head movement and "
                "front-foot travel. Watch those clips with your coach before drawing conclusions."
            )
        else:
            takeaway = "Exceptional consistency throughout the session across stance setup and head balance."

        summary = {
            "clip": "Net Session Analysis",
            "total_deliveries": n,
            "average_head_movement": round(mean_head, 1),
            "stance_spread": round(stance_spread, 1),
            "flagged_deliveries_count": len(flagged_deliveries_indices),
            "technique_consistency_score": consistency_score,
        }

        ml_insights = {
            "algorithm": "IsolationForest + StandardScaler + KMeans",
            "flagged_deliveries": flagged_deliveries_indices,
            "clusters": clusters,
            "consistency_score": consistency_score,
            "coaching_takeaway": takeaway,
            "candidate_indicator_disclaimer": "Candidate indicators measured from pose estimation. Does not replace accredited coach review.",
        }

        return enriched_deliveries, summary, ml_insights


ml_service = CricketMLService()
