"""Deterministic Net Realization & Market Comparison Engine.

All financial math runs deterministically in Python. Never delegates math to an LLM.
"""

import json
from sqlalchemy.orm import Session

from app.models.entities import (
    BuyerDemand,
    BuyerProfile,
    Market,
    MarketComparison,
    TransportCostRule,
)
from app.schemas.mandisetu_market import (
    MarketCompareRequest,
    MarketComparisonResponse,
    MarketOptionResult,
    NetRealizationRequest,
    NetRealizationResult,
)
from app.services.market_service import fetch_market_prices

DISCLAIMER = (
    "Estimated calculation only based on entered quantities, reference/reported prices, "
    "and transport/mandi assumptions. Not a guaranteed selling price or profit."
)


def calculate_net_realization(
    req: NetRealizationRequest,
    transport_source: str = "User-entered / Reference default",
) -> NetRealizationResult:
    gross = round(req.modal_price_per_qtl * req.quantity_qtl, 2)
    if req.custom_transport_cost is not None:
        transport = round(req.custom_transport_cost, 2)
    else:
        transport = round(
            (req.distance_km * req.cost_per_km_per_qtl * req.quantity_qtl)
            + req.base_loading_cost,
            2,
        )
    handling = round(req.handling_cost_per_qtl * req.quantity_qtl, 2)
    charges = round(gross * ((req.mandi_fee_pct + req.commission_pct) / 100.0), 2)
    other = round(req.other_expenses, 2)
    total_exp = round(transport + handling + charges + other, 2)
    net = round(gross - total_exp, 2)
    net_per_qtl = round(net / req.quantity_qtl, 2)
    cost_per_qtl = round(total_exp / req.quantity_qtl, 2)

    return NetRealizationResult(
        modal_price_per_qtl=round(req.modal_price_per_qtl, 2),
        quantity_qtl=round(req.quantity_qtl, 2),
        gross_value=gross,
        transport_cost=transport,
        handling_cost=handling,
        market_charges=charges,
        other_expenses=other,
        total_expenses=total_exp,
        net_realization=net,
        net_per_quintal=net_per_qtl,
        cost_per_quintal=cost_per_qtl,
        transport_source=transport_source,
        disclaimer=DISCLAIMER,
    )


def _lookup_market_and_transport(
    db: Session, origin_district: str, market_name: str, target_district: str
) -> tuple[float, float, float, float, float, str]:
    """Return (distance_km, cost_per_km_qtl, base_loading, handling_qtl, mandi_fee_pct, source_note)."""
    market = (
        db.query(Market)
        .filter(Market.district.ilike(target_district))
        .first()
    )
    handling = market.handling_charge_per_qtl if market else 25.0
    mandi_fee = market.mandi_fee_pct if market else 1.0

    if market:
        rule = (
            db.query(TransportCostRule)
            .filter(
                TransportCostRule.origin_district.ilike(origin_district),
                TransportCostRule.market_id == market.id,
            )
            .first()
        )
        if rule:
            return (
                rule.distance_km,
                rule.cost_per_km_per_qtl,
                rule.base_loading_cost,
                handling,
                mandi_fee,
                f"Reference route estimate ({origin_district} -> {target_district}, ~{rule.distance_km:.0f} km)",
            )

    same_district = origin_district.strip().lower() == target_district.strip().lower()
    est_km = 15.0 if same_district else 120.0
    base_load = 150.0 if same_district else 250.0
    return (
        est_km,
        0.45,
        base_load,
        handling,
        mandi_fee,
        f"Estimated distance (~{est_km:.0f} km; adjust with your actual transport quote)",
    )


async def compare_selling_options(
    db: Session, req: MarketCompareRequest
) -> MarketComparisonResponse:
    prices_resp = await fetch_market_prices(
        db=db,
        state=req.state,
        district="All",
        market="All",
        crop=req.commodity,
        grade=req.grade,
        include_sample=req.include_sample,
    )

    options: list[MarketOptionResult] = []
    contains_sample = bool(prices_resp.is_sample)

    for item in prices_resp.items:
        if item.modal_price <= 0:
            continue
        dist_km, rate_km, base_load, handling_qtl, mandi_fee, t_src = (
            _lookup_market_and_transport(
                db, req.origin_district, item.market_name, item.district
            )
        )
        custom_t = (
            round(req.custom_transport_per_qtl * req.quantity_qtl, 2)
            if req.custom_transport_per_qtl is not None
            else None
        )
        if custom_t is not None:
            t_src = "Farmer-entered transport cost"
        handling_used = (
            req.custom_handling_per_qtl
            if req.custom_handling_per_qtl is not None
            else handling_qtl
        )
        calc = calculate_net_realization(
            NetRealizationRequest(
                modal_price_per_qtl=float(item.modal_price),
                quantity_qtl=req.quantity_qtl,
                distance_km=dist_km,
                cost_per_km_per_qtl=rate_km,
                base_loading_cost=base_load,
                custom_transport_cost=custom_t,
                handling_cost_per_qtl=handling_used,
                mandi_fee_pct=mandi_fee,
                commission_pct=0.0,
                other_expenses=req.other_expenses,
            ),
            transport_source=t_src,
        )
        options.append(
            MarketOptionResult(
                rank=0,
                option_type="mandi",
                market_name=item.market_name,
                district=item.district,
                commodity=item.commodity,
                grade=item.grade,
                unit=item.unit,
                price_date=item.price_date,
                source=item.source,
                is_sample=item.is_sample,
                is_verified_buyer=False,
                calculation=calc,
            )
        )

    # Also include verified buyer demands matching commodity
    demands_q = (
        db.query(BuyerDemand, BuyerProfile)
        .join(BuyerProfile, BuyerDemand.buyer_id == BuyerProfile.id)
        .filter(
            BuyerDemand.status == "open",
            BuyerDemand.commodity.ilike(req.commodity),
            BuyerProfile.verification_status == "verified",
        )
    )
    if req.grade and req.grade.lower() != "all":
        demands_q = demands_q.filter(BuyerDemand.grade.ilike(req.grade))

    for demand, buyer in demands_q.all():
        dist_km, rate_km, base_load, _, _, t_src = _lookup_market_and_transport(
            db, req.origin_district, buyer.business_name, buyer.district
        )
        custom_t = (
            round(req.custom_transport_per_qtl * req.quantity_qtl, 2)
            if req.custom_transport_per_qtl is not None
            else None
        )
        calc = calculate_net_realization(
            NetRealizationRequest(
                modal_price_per_qtl=demand.offered_price_per_qtl,
                quantity_qtl=req.quantity_qtl,
                distance_km=dist_km,
                cost_per_km_per_qtl=rate_km,
                base_loading_cost=base_load,
                custom_transport_cost=custom_t,
                handling_cost_per_qtl=(
                    req.custom_handling_per_qtl
                    if req.custom_handling_per_qtl is not None
                    else 15.0
                ),
                mandi_fee_pct=0.0,
                commission_pct=0.0,
                other_expenses=req.other_expenses,
            ),
            transport_source=t_src,
        )
        options.append(
            MarketOptionResult(
                rank=0,
                option_type="verified_buyer",
                market_name=f"{buyer.business_name} ({buyer.buyer_type})",
                district=buyer.district,
                commodity=demand.commodity,
                grade=demand.grade,
                unit="Rs/Quintal",
                price_date=demand.valid_until or "Open Demand",
                source="Verified Buyer Demand (MANDISETU)",
                is_sample=bool(buyer.is_demo),
                is_verified_buyer=True,
                calculation=calc,
            )
        )

    if not options:
        return MarketComparisonResponse(
            commodity=req.commodity,
            grade=req.grade,
            quantity_qtl=req.quantity_qtl,
            origin_district=req.origin_district,
            available=False,
            contains_sample_data=False,
            notice=prices_resp.error_message
            or "No live market prices or verified buyer demands found for this selection. Enable Sample Demo Data only for demonstration.",
        )

    options.sort(key=lambda o: o.calculation.net_realization, reverse=True)
    best_net = options[0].calculation.net_realization
    for idx, opt in enumerate(options, start=1):
        opt.rank = idx
        opt.delta_vs_best = round(opt.calculation.net_realization - best_net, 2)

    highest_headline = max(
        options, key=lambda o: o.calculation.modal_price_per_qtl
    )
    best_opt = options[0]
    headline_note = None
    if highest_headline.market_name != best_opt.market_name:
        diff = round(
            best_opt.calculation.net_realization
            - highest_headline.calculation.net_realization,
            2,
        )
        headline_note = (
            f"{highest_headline.market_name} has the highest headline price "
            f"(₹{highest_headline.calculation.modal_price_per_qtl:.0f}/qtl), but "
            f"{best_opt.market_name} yields ₹{diff:.0f} higher estimated net realization "
            f"after transport and market charges."
        )

    comp = MarketComparison(
        client_id=req.client_id,
        commodity=req.commodity,
        grade=req.grade,
        quantity_qtl=req.quantity_qtl,
        origin_district=req.origin_district,
        inputs_json=req.model_dump_json(),
        results_json=json.dumps([o.model_dump() for o in options]),
        best_option_label=best_opt.market_name,
    )
    db.add(comp)
    db.commit()
    db.refresh(comp)

    return MarketComparisonResponse(
        comparison_id=comp.id,
        commodity=req.commodity,
        grade=req.grade,
        quantity_qtl=req.quantity_qtl,
        origin_district=req.origin_district,
        available=True,
        contains_sample_data=contains_sample,
        ranked_options=options,
        best_option=best_opt,
        highest_headline_option=highest_headline,
        headline_vs_net_note=headline_note,
        notice=(
            "Includes Sample Demonstration Data (Not Live AGMARKNET)"
            if contains_sample
            else None
        ),
    )
