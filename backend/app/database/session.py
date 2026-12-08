from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import get_settings

settings = get_settings()

connect_args = (
    {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def _run_additive_migrations() -> None:
    """Safely add new P0 columns to existing SQLite/Postgres tables without dropping data."""
    alter_statements = [
        "ALTER TABLE users ADD COLUMN role VARCHAR(24) DEFAULT 'farmer'",
        "ALTER TABLE users ADD COLUMN phone VARCHAR(20) DEFAULT ''",
        "ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT 1",
        "ALTER TABLE farmer_profiles ADD COLUMN state VARCHAR(64) DEFAULT 'Bihar'",
        "ALTER TABLE cached_market_records ADD COLUMN market_id INTEGER",
        "ALTER TABLE cached_market_records ADD COLUMN variety VARCHAR(80) DEFAULT ''",
        "ALTER TABLE cached_market_records ADD COLUMN grade VARCHAR(40) DEFAULT 'FAQ'",
    ]
    with engine.begin() as conn:
        for stmt in alter_statements:
            try:
                conn.execute(text(stmt))
            except Exception:
                pass


def _seed_reference_markets() -> None:
    """Seed reference market metadata and transport cost rules (no fabricated prices)."""
    from app.models.entities import Market, TransportCostRule

    db = SessionLocal()
    try:
        if db.query(Market).count() == 0:
            seed_markets = [
                Market(name="Patna City Mandi", state="Bihar", district="Patna", market_type="Local Haat", mandi_fee_pct=1.0, handling_charge_per_qtl=25.0),
                Market(name="Sasaram Market", state="Bihar", district="Rohtas", market_type="Local Haat", mandi_fee_pct=1.0, handling_charge_per_qtl=22.0),
                Market(name="Gulabbagh Market", state="Bihar", district="Purnia", market_type="Regional Hub", mandi_fee_pct=1.2, handling_charge_per_qtl=25.0),
                Market(name="Muzaffarpur Market", state="Bihar", district="Muzaffarpur", market_type="Regional Hub", mandi_fee_pct=1.0, handling_charge_per_qtl=28.0),
            ]
            db.add_all(seed_markets)
            db.flush()

            rules = [
                TransportCostRule(origin_district="Patna", market_id=seed_markets[0].id, distance_km=12.0, cost_per_km_per_qtl=0.45, base_loading_cost=150.0),
                TransportCostRule(origin_district="Patna", market_id=seed_markets[1].id, distance_km=155.0, cost_per_km_per_qtl=0.45, base_loading_cost=250.0),
                TransportCostRule(origin_district="Patna", market_id=seed_markets[2].id, distance_km=305.0, cost_per_km_per_qtl=0.45, base_loading_cost=300.0),
                TransportCostRule(origin_district="Patna", market_id=seed_markets[3].id, distance_km=75.0, cost_per_km_per_qtl=0.45, base_loading_cost=200.0),
            ]
            db.add_all(rules)
            db.commit()

        from app.core.security import hash_password
        from app.models.entities import (
            BuyerDemand,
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

        if db.query(BuyerProfile).count() == 0:
            demo_u1 = db.query(User).filter(User.username == "demo_buyer_patna").first()
            if not demo_u1:
                demo_u1 = User(
                    username="demo_buyer_patna",
                    password_hash=hash_password("demo1234"),
                    role="buyer",
                )
                db.add(demo_u1)
                db.flush()
            demo_bp1 = BuyerProfile(
                user_id=demo_u1.id,
                business_name="Patna Agro Mills (Demo Sample)",
                buyer_type="Processor",
                license_or_gst="DEMO-10PATNA001",
                state="Bihar",
                district="Patna",
                verification_status="pending",
                is_demo=True,
            )
            db.add(demo_bp1)
            db.flush()
            db.add_all([
                BuyerDemand(
                    buyer_id=demo_bp1.id,
                    commodity="Paddy",
                    grade="FAQ",
                    required_quantity_qtl=100.0,
                    offered_price_per_qtl=2260.0,
                    delivery_location="Patna Mill Gate",
                    valid_until="Demo Reference",
                    status="open",
                ),
                BuyerDemand(
                    buyer_id=demo_bp1.id,
                    commodity="Wheat",
                    grade="Grade A",
                    required_quantity_qtl=80.0,
                    offered_price_per_qtl=2420.0,
                    delivery_location="Patna Mill Gate",
                    valid_until="Demo Reference",
                    status="open",
                ),
            ])
            db.commit()

        # Seed Demo Farmer & Demo Admin for hackathon walkthrough
        if not db.query(User).filter(User.username == "demo_farmer").first():
            df_user = User(
                username="demo_farmer",
                password_hash=hash_password("demo1234"),
                role="farmer",
            )
            db.add(df_user)
            db.flush()
            df_prof = FarmerProfile(
                client_id=f"user-{df_user.id}-demo_farmer",
                user_id=df_user.id,
                name="Ramesh (Demo Farmer)",
                preferred_language="hi",
                village="Bihta",
                district="Patna",
                state="Bihar",
                primary_crop="Paddy",
                crops_grown="Paddy, Wheat",
            )
            db.add(df_prof)
            db.flush()

            p1 = ProduceListing(
                farmer_profile_id=df_prof.id,
                commodity="Paddy",
                variety="Sona Masuri",
                grade="FAQ",
                quantity_qtl=25.0,
                expected_price_per_qtl=2250.0,
                district="Patna",
                status="available",
            )
            p2 = ProduceListing(
                farmer_profile_id=df_prof.id,
                commodity="Wheat",
                variety="HD-2967",
                grade="Grade A",
                quantity_qtl=15.0,
                expected_price_per_qtl=2400.0,
                district="Patna",
                status="available",
            )
            db.add_all([p1, p2])
            db.flush()

            demo_buyer = db.query(BuyerProfile).first()
            if demo_buyer:
                sr_open = SellingRequest(
                    seller_type="farmer",
                    farmer_profile_id=df_prof.id,
                    produce_listing_id=p1.id,
                    target_buyer_id=demo_buyer.id,
                    commodity="Paddy",
                    grade="FAQ",
                    quantity_qtl=25.0,
                    asking_price_per_qtl=2250.0,
                    status="offer_received",
                )
                sr_done = SellingRequest(
                    seller_type="farmer",
                    farmer_profile_id=df_prof.id,
                    produce_listing_id=p2.id,
                    target_buyer_id=demo_buyer.id,
                    commodity="Wheat",
                    grade="Grade A",
                    quantity_qtl=15.0,
                    asking_price_per_qtl=2400.0,
                    status="accepted",
                )
                db.add_all([sr_open, sr_done])
                db.flush()

                off_pending = BuyerOffer(
                    selling_request_id=sr_open.id,
                    buyer_id=demo_buyer.id,
                    offered_price_per_qtl=2260.0,
                    quantity_qtl=25.0,
                    transport_borne_by="buyer",
                    notes="Demo offer — click Accept to test order creation",
                    status="pending",
                )
                off_acc = BuyerOffer(
                    selling_request_id=sr_done.id,
                    buyer_id=demo_buyer.id,
                    offered_price_per_qtl=2420.0,
                    quantity_qtl=15.0,
                    transport_borne_by="buyer",
                    notes="Demo accepted offer",
                    status="accepted",
                )
                db.add_all([off_pending, off_acc])
                db.flush()

                ord_demo = SellingOrder(
                    order_number="MS-DEMO-101",
                    selling_request_id=sr_done.id,
                    accepted_offer_id=off_acc.id,
                    buyer_id=demo_buyer.id,
                    seller_type="farmer",
                    farmer_profile_id=df_prof.id,
                    agreed_price_per_qtl=2420.0,
                    quantity_qtl=15.0,
                    gross_amount=36300.0,
                    deductions_amount=0.0,
                    net_payable=36300.0,
                    order_status="dispatched",
                )
                db.add(ord_demo)
                db.flush()
                db.add(
                    DeliveryTracking(
                        order_id=ord_demo.id,
                        status="dispatched",
                        vehicle_no="BR01-DEMO-01",
                        remarks="Demo order in transit",
                    )
                )
                db.add(
                    Transaction(
                        order_id=ord_demo.id,
                        payer_buyer_id=demo_buyer.id,
                        amount=36300.0,
                        payment_status="pending",
                    )
                )
            db.commit()

        if not db.query(User).filter(User.username == "demo_admin").first():
            adm = User(
                username="demo_admin",
                password_hash=hash_password("demo1234"),
                role="admin",
            )
            db.add(adm)
            db.commit()
    finally:
        db.close()


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    _run_additive_migrations()
    _seed_reference_markets()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
