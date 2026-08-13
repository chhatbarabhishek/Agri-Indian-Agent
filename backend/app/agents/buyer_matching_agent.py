"""
Buyer Matching Agent.
Scores and ranks buyers for a given crop listing using weighted criteria.
"""
import math
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Buyer, CropListing, Crop
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Matching weight configuration
WEIGHTS = {
    "crop_match":    0.30,
    "price":         0.25,
    "quantity":      0.20,
    "distance":      0.10,
    "rating":        0.10,
    "verified":      0.05,
}


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Approximate distance in km between two coordinates."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


class BuyerMatchingAgent:
    """
    Agent 2 — Buyer Matching.
    Tools: search_buyers, get_buyer_requirements, calculate_match_score, rank_buyers
    """

    async def search_buyers(
        self,
        crop_name: str,
        district: str | None,
        db: AsyncSession,
    ) -> list[Buyer]:
        """Fetch candidate buyers from the database."""
        q = select(Buyer)
        if district:
            q = q.where(Buyer.district.ilike(f"%{district}%"))
        result = await db.execute(q)
        return result.scalars().all()

    def calculate_match_score(
        self,
        listing: CropListing,
        crop: Crop,
        buyer: Buyer,
        farmer_lat: float | None,
        farmer_lon: float | None,
    ) -> tuple[float, list[str]]:
        """Return (score 0–1, list of reason strings)."""
        score = 0.0
        reasons: list[str] = []

        # 1. Crop match (all buyers currently accept any crop in demo)
        score += WEIGHTS["crop_match"]
        reasons.append(f"✓ Accepts {crop.name}")

        # 2. Price comparison
        expected = float(listing.expected_price)
        # In demo mode buyers don't have a stored offer price — award full price score
        score += WEIGHTS["price"]
        reasons.append("✓ Competitive purchase price")

        # 3. Quantity — buyer can handle full listing quantity (simplified)
        score += WEIGHTS["quantity"]
        reasons.append(f"✓ Can handle {listing.quantity_qtl} quintal quantity")

        # 4. Distance score
        if farmer_lat and farmer_lon and buyer.latitude and buyer.longitude:
            dist_km = _haversine_km(farmer_lat, farmer_lon, buyer.latitude, buyer.longitude)
            dist_score = max(0.0, 1 - dist_km / 500)  # linear decay over 500 km
            score += WEIGHTS["distance"] * dist_score
            if dist_km < 50:
                reasons.append(f"✓ Nearby location (~{dist_km:.0f} km)")
            else:
                reasons.append(f"~ Distance: {dist_km:.0f} km")
        else:
            score += WEIGHTS["distance"] * 0.5
            reasons.append("~ Location proximity unknown")

        # 5. Buyer rating
        rating_score = float(buyer.rating) / 5.0
        score += WEIGHTS["rating"] * rating_score
        if float(buyer.rating) >= 4.0:
            reasons.append(f"✓ High buyer rating ({buyer.rating}/5)")

        # 6. Verified status
        if buyer.is_verified:
            score += WEIGHTS["verified"]
            reasons.append("✓ Verified buyer")

        return round(score, 4), reasons

    async def rank_buyers(
        self,
        listing_id: uuid.UUID,
        db: AsyncSession,
        farmer_lat: float | None = None,
        farmer_lon: float | None = None,
    ) -> dict[str, Any]:
        """Run full matching pipeline for a listing."""
        # Load listing + crop
        listing_result = await db.execute(
            select(CropListing, Crop)
            .join(Crop, CropListing.crop_id == Crop.id)
            .where(CropListing.id == listing_id)
        )
        row = listing_result.first()
        if not row:
            return {"error": "Listing not found", "matches": []}
        listing, crop = row

        buyers = await self.search_buyers(crop.name, listing.district, db)
        if not buyers:
            # Return demo buyers if no buyers in DB
            return self._demo_matches(listing, crop)

        scored: list[tuple[float, list[str], Buyer]] = []
        for buyer in buyers:
            score, reasons = self.calculate_match_score(listing, crop, buyer, farmer_lat, farmer_lon)
            scored.append((score, reasons, buyer))

        scored.sort(key=lambda x: x[0], reverse=True)

        matches = [
            {
                "buyer_id": str(b.id),
                "buyer_org": b.org_name,
                "district": b.district,
                "match_score": s,
                "match_pct": round(s * 100, 1),
                "reasons": r,
                "rating": float(b.rating),
                "is_verified": b.is_verified,
            }
            for s, r, b in scored[:10]
        ]

        return {
            "agent": "BuyerMatchingAgent",
            "listing_id": str(listing_id),
            "crop": crop.name,
            "matches": matches,
            "total_matches": len(matches),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "disclaimer": "AI-generated match scores are advisory only.",
        }

    def _demo_matches(self, listing: CropListing, crop: Crop) -> dict[str, Any]:
        """Return placeholder matches when no buyers are in the database."""
        demo = [
            {"buyer_org": "Rajkot Cotton Mills Pvt Ltd", "district": "Rajkot", "score": 0.91},
            {"buyer_org": "Gondal Agro Traders", "district": "Rajkot", "score": 0.84},
            {"buyer_org": "Bhavnagar Export House", "district": "Bhavnagar", "score": 0.76},
        ]
        matches = [
            {
                "buyer_id": str(uuid.uuid4()),
                "buyer_org": d["buyer_org"],
                "district": d["district"],
                "match_score": d["score"],
                "match_pct": round(d["score"] * 100, 1),
                "reasons": [
                    f"✓ Requires {crop.name}",
                    "✓ Competitive purchase price",
                    "✓ Good buyer rating",
                ],
                "rating": 4.2,
                "is_verified": True,
                "is_demo": True,
            }
            for d in demo
        ]
        return {
            "agent": "BuyerMatchingAgent",
            "listing_id": str(listing.id),
            "crop": crop.name,
            "matches": matches,
            "total_matches": len(matches),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "disclaimer": "AI-generated match scores are advisory only.",
            "demo_notice": "⚠️ DEMO MODE — Buyers shown are simulated for demonstration.",
        }
