# MANDISETU — Database Design Specification

**Database Engine:** SQLite (development/hackathon default via `DATABASE_URL`) / PostgreSQL (production), SQLAlchemy 2.0 ORM (`backend/app/database/session.py`).  
**Migration Strategy:** Additive schema evolution on `Base.metadata.create_all` for hackathon speed (with Alembic recommended for P2 production). **No existing tables or records will be dropped.**

---

## 1. Existing Tables Classification

| Table (`entities.py`) | Action | Details |
|---|---|---|
| `users` | **MODIFY** | Add `role` (`String(24)`, default `"farmer"`, indexed), `phone` (`String(20)`, default `""`), `is_active` (`Boolean`, default `True`). |
| `farmer_profiles` | **MODIFY** | Add `state` (`String(64)`, default `""`, indexed). Support `"te"`, `"hi"`, `"en"` in `preferred_language`. |
| `cached_market_records` | **MODIFY** | Add `market_id` (`ForeignKey("markets.id")`, nullable), `variety` (`String(80)`, default `""`), `grade` (`String(40)`, default `"FAQ"`, indexed). |
| `conversations`, `messages` | **RETAIN** | Reuse for Gemini AI Market Advisor chat history. |
| `user_preferences` | **RETAIN** | Reuse for `language`, `offline_sync_enabled`, `voice_enabled`. |
| `rate_limit_records`, `revoked_tokens` | **RETAIN** | Reuse for security & rate limiting. |
| `farms`, `crops`, `farming_sessions`, `crop_diagnoses`, `recommendations`, `saved_articles` | **RETAIN (Legacy)** | Keep untouched so existing tests and routes do not break. |

---

## 2. New Tables Schema Specification

### 2.1 Market Intelligence & Net Realization
1. **`markets`**
   - `id` (PK, Integer), `name` (String(120), indexed), `state` (String(64), indexed), `district` (String(80), indexed)
   - `market_type` (String(32): `APMC` | `Rythu Bazaar` | `Private` | `FPO Hub`)
   - `mandi_fee_pct` (Float, default `1.0`), `handling_charge_per_qtl` (Float, default `25.0`), `is_active` (Boolean, default `True`)
   - *Index:* `(state, district, name)`

2. **`transport_cost_rules`**
   - `id` (PK, Integer), `origin_district` (String(80), indexed), `market_id` (FK -> `markets.id`, indexed)
   - `distance_km` (Float), `cost_per_km_per_qtl` (Float, default `0.45`), `base_loading_cost` (Float, default `200.0`)

3. **`market_comparisons`**
   - `id` (PK, Integer), `client_id` (String(64), indexed), `commodity` (String(80)), `grade` (String(40)), `quantity_qtl` (Float), `origin_district` (String(80))
   - `inputs_json` (Text), `results_json` (Text), `best_option_label` (String(120)), `created_at` (DateTime UTC)

4. **`ai_market_insights`**
   - `id` (PK, Integer), `comparison_id` (FK -> `market_comparisons.id`, nullable, indexed), `client_id` (String(64), indexed)
   - `commodity` (String(80)), `district` (String(80)), `language` (String(16)), `insight_text` (Text)
   - `provider` (String(64)), `is_fallback` (Boolean), `disclaimer` (Text), `created_at` (DateTime UTC)

### 2.2 FPO Management & Collective Selling
5. **`fpos`**
   - `id` (PK, Integer), `name` (String(160), unique), `registration_number` (String(80), unique), `state` (String(64)), `district` (String(80), indexed)
   - `admin_user_id` (FK -> `users.id`, indexed), `commission_pct` (Float, default `2.0`), `verification_status` (String(24), default `"pending"`), `created_at` (DateTime UTC)

6. **`fpo_members`**
   - `id` (PK, Integer), `fpo_id` (FK -> `fpos.id`, indexed), `farmer_profile_id` (FK -> `farmer_profiles.id`, indexed)
   - `status` (String(24): `pending` | `active` | `rejected`), `joined_at` (DateTime UTC)
   - *Unique Constraint:* `(fpo_id, farmer_profile_id)`

7. **`aggregated_lots`**
   - `id` (PK, Integer), `fpo_id` (FK -> `fpos.id`, indexed), `commodity` (String(80), indexed), `grade` (String(40))
   - `total_quantity_qtl` (Float, default `0.0`), `target_price_per_qtl` (Float, nullable)
   - `status` (String(24): `collecting` | `open_for_bids` | `sold` | `settled`), `created_at` (DateTime UTC)

8. **`produce_listings`**
   - `id` (PK, Integer), `farmer_profile_id` (FK -> `farmer_profiles.id`, indexed), `aggregated_lot_id` (FK -> `aggregated_lots.id`, nullable, indexed)
   - `commodity` (String(80), indexed), `variety` (String(80), default `""`), `grade` (String(40), default `"FAQ"`)
   - `quantity_qtl` (Float), `expected_price_per_qtl` (Float, nullable), `district` (String(80), indexed)
   - `status` (String(24): `available` | `pooled` | `in_negotiation` | `sold`), `created_at` (DateTime UTC)

### 2.3 Verified Buyers, Requests, Offers, Orders & Transactions
9. **`buyer_profiles`**
   - `id` (PK, Integer), `user_id` (FK -> `users.id`, unique, indexed), `business_name` (String(160))
   - `buyer_type` (String(40): `Wholesaler` | `Processor` | `Exporter` | `Retailer`)
   - `license_or_gst` (String(80)), `state` (String(64)), `district` (String(80), indexed)
   - `verification_status` (String(24), default `"pending"`, indexed: `pending` | `verified` | `rejected`)
   - `verification_notes` (Text, default `""`), `is_demo` (Boolean, default `False`)
   - `verified_by_admin_id` (FK -> `users.id`, nullable), `verified_at` (DateTime UTC, nullable), `created_at` (DateTime UTC)

10. **`buyer_demands`**
    - `id` (PK, Integer), `buyer_id` (FK -> `buyer_profiles.id`, indexed), `commodity` (String(80), indexed), `grade` (String(40))
    - `required_quantity_qtl` (Float), `offered_price_per_qtl` (Float), `delivery_location` (String(120))
    - `valid_until` (String(32)), `status` (String(24), default `"open"`), `created_at` (DateTime UTC)

11. **`selling_requests`**
    - `id` (PK, Integer), `seller_type` (String(16): `farmer` | `fpo`)
    - `farmer_profile_id` (FK -> `farmer_profiles.id`, nullable, indexed), `aggregated_lot_id` (FK -> `aggregated_lots.id`, nullable, indexed)
    - `produce_listing_id` (FK -> `produce_listings.id`, nullable), `target_buyer_id` (FK -> `buyer_profiles.id`, nullable)
    - `commodity` (String(80), indexed), `grade` (String(40)), `quantity_qtl` (Float), `asking_price_per_qtl` (Float, nullable)
    - `status` (String(24), default `"open"`, indexed: `open` | `offer_received` | `accepted` | `cancelled`), `created_at` (DateTime UTC)

12. **`buyer_offers`**
    - `id` (PK, Integer), `selling_request_id` (FK -> `selling_requests.id`, indexed), `buyer_id` (FK -> `buyer_profiles.id`, indexed)
    - `offered_price_per_qtl` (Float), `quantity_qtl` (Float), `transport_borne_by` (String(16): `buyer` | `seller`)
    - `notes` (Text, default `""`), `status` (String(24), default `"pending"`: `pending` | `accepted` | `rejected` | `withdrawn`), `created_at` (DateTime UTC)

13. **`selling_orders`**
    - `id` (PK, Integer), `order_number` (String(32), unique, indexed)
    - `selling_request_id` (FK -> `selling_requests.id`, unique), `accepted_offer_id` (FK -> `buyer_offers.id`, unique)
    - `buyer_id` (FK -> `buyer_profiles.id`, indexed), `seller_type` (String(16)), `farmer_profile_id` (FK -> `farmer_profiles.id`, nullable, indexed), `aggregated_lot_id` (FK -> `aggregated_lots.id`, nullable)
    - `agreed_price_per_qtl` (Float), `quantity_qtl` (Float), `gross_amount` (Float), `deductions_amount` (Float, default `0.0`), `net_payable` (Float)
    - `order_status` (String(24), default `"confirmed"`, indexed: `confirmed` | `dispatched` | `in_transit` | `delivered` | `completed` | `disputed`), `created_at` (DateTime UTC)

14. **`delivery_tracking`**
    - `id` (PK, Integer), `order_id` (FK -> `selling_orders.id`, indexed), `status` (String(24)), `vehicle_no` (String(32), default `""`), `remarks` (Text, default `""`), `updated_at` (DateTime UTC)

15. **`transactions`**
    - `id` (PK, Integer), `order_id` (FK -> `selling_orders.id`, indexed), `payer_buyer_id` (FK -> `buyer_profiles.id`), `amount` (Float)
    - `payment_method` (String(32), default `"Bank Transfer"`), `payment_status` (String(24), default `"pending"`: `pending` | `escrow` | `paid` | `failed`)
    - `reference_no` (String(80), default `""`), `paid_at` (DateTime UTC, nullable), `created_at` (DateTime UTC)

16. **`fpo_proceeds_distributions`**
    - `id` (PK, Integer), `order_id` (FK -> `selling_orders.id`, indexed), `aggregated_lot_id` (FK -> `aggregated_lots.id`, indexed)
    - `farmer_profile_id` (FK -> `farmer_profiles.id`, indexed), `contributed_qty_qtl` (Float), `share_pct` (Float)
    - `gross_share` (Float), `fpo_commission` (Float), `net_payout` (Float), `payout_status` (String(24), default `"pending"`), `created_at` (DateTime UTC)

---

## 3. Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o| FARMER_PROFILES : "profile"
    USERS ||--o| BUYER_PROFILES : "buyer_account"
    USERS ||--o{ FPOS : "administers"
    MARKETS ||--o{ CACHED_MARKET_RECORDS : "has_prices"
    MARKETS ||--o{ TRANSPORT_COST_RULES : "route_cost"
    MARKET_COMPARISONS ||--o{ AI_MARKET_INSIGHTS : "explained_by"
    FPOS ||--o{ FPO_MEMBERS : "enrolls"
    FARMER_PROFILES ||--o{ FPO_MEMBERS : "joins"
    FPOS ||--o{ AGGREGATED_LOTS : "pools"
    FARMER_PROFILES ||--o{ PRODUCE_LISTINGS : "registers"
    AGGREGATED_LOTS ||--o{ PRODUCE_LISTINGS : "contains"
    BUYER_PROFILES ||--o{ BUYER_DEMANDS : "publishes"
    SELLING_REQUESTS ||--o{ BUYER_OFFERS : "receives"
    BUYER_PROFILES ||--o{ BUYER_OFFERS : "submits"
    SELLING_REQUESTS ||--o| SELLING_ORDERS : "creates"
    BUYER_OFFERS ||--o| SELLING_ORDERS : "accepted_in"
    SELLING_ORDERS ||--o{ DELIVERY_TRACKING : "logs"
    SELLING_ORDERS ||--o{ TRANSACTIONS : "settles"
    SELLING_ORDERS ||--o{ FPO_PROCEEDS_DISTRIBUTIONS : "splits"
```
