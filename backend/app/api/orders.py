from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import get_current_user, require_role
from app.database.session import get_db
from app.models.entities import (
    BuyerOffer,
    BuyerProfile,
    DeliveryTracking,
    FarmerProfile,
    ProduceListing,
    SellingOrder,
    SellingRequest,
    Transaction,
    User,
)
from app.schemas.trade import (
    BuyerOfferCreate,
    BuyerOfferItem,
    DeliveryUpdate,
    PaymentUpdate,
    SellingRequestCreate,
    SellingRequestItem,
)

router = APIRouter(prefix="/orders", tags=["orders_and_transactions"])

VALID_DELIVERY_TRANSITIONS = {
    "confirmed": {"dispatched"},
    "dispatched": {"in_transit", "delivered"},
    "in_transit": {"delivered"},
    "delivered": {"completed"},
}


@router.post("/requests", response_model=SellingRequestItem)
def create_selling_request(
    payload: SellingRequestCreate,
    user: User = Depends(require_role("farmer", "fpo_admin")),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
    if not profile:
        raise HTTPException(status_code=400, detail="Farmer profile not found.")
    if payload.produce_listing_id is not None:
        listing = (
            db.query(ProduceListing)
            .filter(ProduceListing.id == payload.produce_listing_id)
            .first()
        )
        if not listing or listing.farmer_profile_id != profile.id:
            raise HTTPException(status_code=403, detail="Produce listing not owned by you.")
    if payload.target_buyer_id is not None:
        target_buyer = (
            db.query(BuyerProfile)
            .filter(BuyerProfile.id == payload.target_buyer_id)
            .first()
        )
        if not target_buyer:
            raise HTTPException(status_code=404, detail="Target buyer not found.")
        if target_buyer.verification_status != "verified":
            raise HTTPException(status_code=400, detail="Target buyer is not verified.")

    req = SellingRequest(
        seller_type="farmer" if user.role == "farmer" else "fpo",
        farmer_profile_id=profile.id,
        produce_listing_id=payload.produce_listing_id,
        target_buyer_id=payload.target_buyer_id,
        commodity=payload.commodity,
        grade=payload.grade,
        quantity_qtl=payload.quantity_qtl,
        asking_price_per_qtl=payload.asking_price_per_qtl,
        status="open",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.get("/requests", response_model=list[SellingRequestItem])
def list_selling_requests(
    mine_only: bool = False,
    commodity: str = "All",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(SellingRequest)
    if mine_only or user.role == "farmer":
        profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        if not profile:
            return []
        q = q.filter(SellingRequest.farmer_profile_id == profile.id)
    else:
        q = q.filter(SellingRequest.status.in_(["open", "offer_received"]))

    if commodity and commodity.lower() != "all":
        q = q.filter(SellingRequest.commodity.ilike(commodity))
    return q.order_by(SellingRequest.id.desc()).limit(50).all()


@router.post("/requests/{request_id}/offers", response_model=BuyerOfferItem)
def submit_buyer_offer(
    request_id: int,
    payload: BuyerOfferCreate,
    user: User = Depends(require_role("buyer")),
    db: Session = Depends(get_db),
):
    bp = db.query(BuyerProfile).filter(BuyerProfile.user_id == user.id).first()
    if not bp or bp.verification_status != "verified":
        raise HTTPException(
            status_code=403,
            detail="Only admin-verified buyers can submit offers.",
        )

    sr = db.query(SellingRequest).filter(SellingRequest.id == request_id).first()
    if not sr or sr.status not in ("open", "offer_received"):
        raise HTTPException(status_code=400, detail="Selling request is not open for offers.")

    offer = BuyerOffer(
        selling_request_id=sr.id,
        buyer_id=bp.id,
        offered_price_per_qtl=payload.offered_price_per_qtl,
        quantity_qtl=payload.quantity_qtl,
        transport_borne_by=payload.transport_borne_by,
        notes=payload.notes,
        status="pending",
    )
    sr.status = "offer_received"
    db.add(offer)
    db.commit()
    db.refresh(offer)
    return BuyerOfferItem(
        id=offer.id,
        selling_request_id=offer.selling_request_id,
        buyer_id=bp.id,
        buyer_name=bp.business_name,
        buyer_verification_status=bp.verification_status,
        offered_price_per_qtl=offer.offered_price_per_qtl,
        quantity_qtl=offer.quantity_qtl,
        transport_borne_by=offer.transport_borne_by,
        notes=offer.notes,
        status=offer.status,
        created_at=offer.created_at,
    )


@router.get("/requests/{request_id}/offers", response_model=list[BuyerOfferItem])
def list_offers_for_request(
    request_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sr = db.query(SellingRequest).filter(SellingRequest.id == request_id).first()
    if not sr:
        raise HTTPException(status_code=404, detail="Selling request not found.")
    if user.role == "farmer":
        profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        if not profile or sr.farmer_profile_id != profile.id:
            raise HTTPException(status_code=403, detail="Not authorized to view offers for this request.")

    rows = (
        db.query(BuyerOffer, BuyerProfile)
        .join(BuyerProfile, BuyerOffer.buyer_id == BuyerProfile.id)
        .filter(BuyerOffer.selling_request_id == request_id)
        .order_by(BuyerOffer.id.desc())
        .all()
    )
    return [
        BuyerOfferItem(
            id=o.id,
            selling_request_id=o.selling_request_id,
            buyer_id=b.id,
            buyer_name=b.business_name,
            buyer_verification_status=b.verification_status,
            offered_price_per_qtl=o.offered_price_per_qtl,
            quantity_qtl=o.quantity_qtl,
            transport_borne_by=o.transport_borne_by,
            notes=o.notes,
            status=o.status,
            created_at=o.created_at,
        )
        for o, b in rows
    ]


@router.post("/offers/{offer_id}/accept")
def accept_buyer_offer(
    offer_id: int,
    user: User = Depends(require_role("farmer", "fpo_admin")),
    db: Session = Depends(get_db),
):
    offer = db.query(BuyerOffer).filter(BuyerOffer.id == offer_id).first()
    if not offer or offer.status != "pending":
        raise HTTPException(status_code=400, detail="Offer not available to accept.")

    sr = db.query(SellingRequest).filter(SellingRequest.id == offer.selling_request_id).first()
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
    if not sr or not profile or sr.farmer_profile_id != profile.id:
        raise HTTPException(status_code=403, detail="Only the request owner can accept this offer.")

    offer.status = "accepted"
    sr.status = "accepted"
    # Reject other pending offers
    db.query(BuyerOffer).filter(
        BuyerOffer.selling_request_id == sr.id,
        BuyerOffer.id != offer.id,
        BuyerOffer.status == "pending",
    ).update({"status": "rejected"}, synchronize_session=False)

    gross = round(offer.offered_price_per_qtl * offer.quantity_qtl, 2)
    order = SellingOrder(
        order_number=f"MS-{sr.id}-{offer.id}",
        selling_request_id=sr.id,
        accepted_offer_id=offer.id,
        buyer_id=offer.buyer_id,
        seller_type=sr.seller_type,
        farmer_profile_id=sr.farmer_profile_id,
        agreed_price_per_qtl=offer.offered_price_per_qtl,
        quantity_qtl=offer.quantity_qtl,
        gross_amount=gross,
        deductions_amount=0.0,
        net_payable=gross,
        order_status="confirmed",
    )
    db.add(order)
    db.flush()
    db.add(DeliveryTracking(order_id=order.id, status="confirmed", remarks="Order confirmed by farmer"))
    db.add(
        Transaction(
            order_id=order.id,
            payer_buyer_id=offer.buyer_id,
            amount=order.net_payable,
            payment_status="pending",
        )
    )
    db.commit()
    db.refresh(order)
    return {
        "order_id": order.id,
        "order_number": order.order_number,
        "order_status": order.order_status,
        "net_payable": order.net_payable,
    }


@router.post("/offers/{offer_id}/reject")
def reject_buyer_offer(
    offer_id: int,
    user: User = Depends(require_role("farmer", "fpo_admin")),
    db: Session = Depends(get_db),
):
    offer = db.query(BuyerOffer).filter(BuyerOffer.id == offer_id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found.")
    sr = db.query(SellingRequest).filter(SellingRequest.id == offer.selling_request_id).first()
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
    if not sr or not profile or sr.farmer_profile_id != profile.id:
        raise HTTPException(status_code=403, detail="Not authorized.")
    offer.status = "rejected"
    db.commit()
    return {"id": offer.id, "status": offer.status}


@router.get("")
def list_orders(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(SellingOrder)
    if user.role == "farmer":
        profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        if not profile:
            return []
        q = q.filter(SellingOrder.farmer_profile_id == profile.id)
    elif user.role == "buyer":
        bp = db.query(BuyerProfile).filter(BuyerProfile.user_id == user.id).first()
        if not bp:
            return []
        q = q.filter(SellingOrder.buyer_id == bp.id)

    orders = q.order_by(SellingOrder.id.desc()).limit(50).all()
    results = []
    for o in orders:
        tx = db.query(Transaction).filter(Transaction.order_id == o.id).first()
        buyer = db.query(BuyerProfile).filter(BuyerProfile.id == o.buyer_id).first()
        tracking = (
            db.query(DeliveryTracking)
            .filter(DeliveryTracking.order_id == o.id)
            .order_by(DeliveryTracking.id.asc())
            .all()
        )
        results.append(
            {
                "id": o.id,
                "order_number": o.order_number,
                "buyer_name": buyer.business_name if buyer else "Buyer",
                "agreed_price_per_qtl": o.agreed_price_per_qtl,
                "quantity_qtl": o.quantity_qtl,
                "net_payable": o.net_payable,
                "order_status": o.order_status,
                "payment_status": tx.payment_status if tx else "pending",
                "payment_reference": tx.reference_no if tx else "",
                "tracking": [
                    {
                        "status": t.status,
                        "vehicle_no": t.vehicle_no,
                        "remarks": t.remarks,
                        "updated_at": t.updated_at,
                    }
                    for t in tracking
                ],
                "created_at": o.created_at,
            }
        )
    return results


@router.patch("/{order_id}/delivery")
def update_order_delivery(
    order_id: int,
    payload: DeliveryUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.query(SellingOrder).filter(SellingOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")

    allowed = False
    if user.role == "admin":
        allowed = True
    elif user.role == "farmer":
        prof = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        allowed = bool(prof and order.farmer_profile_id == prof.id)
    elif user.role == "buyer":
        bp = db.query(BuyerProfile).filter(BuyerProfile.user_id == user.id).first()
        allowed = bool(bp and order.buyer_id == bp.id)
    if not allowed:
        raise HTTPException(status_code=403, detail="Not authorized to update this order.")

    valid_next = VALID_DELIVERY_TRANSITIONS.get(order.order_status, set())
    if payload.status not in valid_next:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid transition from '{order.order_status}' to '{payload.status}'.",
        )

    order.order_status = payload.status
    db.add(
        DeliveryTracking(
            order_id=order.id,
            status=payload.status,
            vehicle_no=payload.vehicle_no,
            remarks=payload.remarks,
        )
    )
    db.commit()
    return {"order_id": order.id, "order_status": order.order_status}


@router.patch("/{order_id}/payment")
def update_order_payment(
    order_id: int,
    payload: PaymentUpdate,
    user: User = Depends(require_role("buyer", "admin")),
    db: Session = Depends(get_db),
):
    order = db.query(SellingOrder).filter(SellingOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    if user.role == "buyer":
        bp = db.query(BuyerProfile).filter(BuyerProfile.user_id == user.id).first()
        if not bp or order.buyer_id != bp.id:
            raise HTTPException(status_code=403, detail="Not authorized to update payment for this order.")

    tx = db.query(Transaction).filter(Transaction.order_id == order.id).first()
    if not tx:
        tx = Transaction(order_id=order.id, payer_buyer_id=order.buyer_id, amount=order.net_payable)
        db.add(tx)
    tx.payment_status = payload.payment_status
    tx.payment_method = payload.payment_method
    tx.reference_no = payload.reference_no
    if payload.payment_status == "paid":
        tx.paid_at = datetime.now(timezone.utc)
    db.commit()
    return {
        "order_id": order.id,
        "payment_status": tx.payment_status,
        "reference_no": tx.reference_no,
    }
