# MANDISETU — Backend API Specification

**Base URL:** `/api` (FastAPI)  
**Authentication:** Bearer Token (`Authorization: Bearer <token>`) signed via HMAC-SHA256 (`backend/app/core/security.py`), with role claims (`farmer`, `fpo_admin`, `buyer`, `admin`).  
**Rate Limiting:** Global sliding-window rate limiter (`check_rate_limit`).

---

## 1. Auth & Farmer Profile (Existing — Extended)

| Method | Endpoint | Purpose | Auth | Request / Query Inputs | Expected Response | DB Tables | Validation / Errors |
|---|---|---|---|---|---|---|---|
| `POST` | `/api/auth/register` | Register user with role | Public | `username`, `password`, `role` (`farmer`/`fpo_admin`/`buyer`), `name`, `state`, `district`, `preferred_language` | `AuthResponse` (`token`, `username`, `role`, `client_id`, `name`, `district`) | `users`, `farmer_profiles` (or `buyer_profiles`) | `409` duplicate username; `422` invalid role |
| `POST` | `/api/auth/login` | Login & issue role token | Public | `username`, `password` | `AuthResponse` (includes `role`) | `users`, `farmer_profiles`, `buyer_profiles` | `401` invalid credentials |
| `POST` | `/api/auth/logout` | Revoke bearer token | Bearer | Header token | `{"logged_out": true}` | `revoked_tokens` | Graceful no-op if missing |
| `GET` | `/api/farmer/profile` | Get farmer profile | Optional/Owner | `client_id` | `FarmerProfileResponse` (includes `state`) | `farmer_profiles`, `farms` | `403` if owned by another user |
| `PUT` | `/api/farmer/profile` | Update farmer profile | Optional/Owner | `FarmerProfileUpdate` (`state`, `district`, `preferred_language`, etc.) | `FarmerProfileResponse` | `farmer_profiles`, `farms` | `403` ownership check |
| `GET/PUT` | `/api/farmer/preferences` | Language/voice/offline prefs | Public | `client_id`, `language` (`te`/`hi`/`en`), `voice_enabled` | Preferences JSON | `user_preferences` | Reuse existing |
| `GET` | `/api/farmer/dashboard` | Farmer selling summary | `farmer` / `client_id` | `client_id` | Produce count, open requests, pending offers, active orders, FPO status | `produce_listings`, `selling_requests`, `buyer_offers`, `selling_orders`, `fpo_members` | `403` if unauthorized |

---

## 2. Market Intelligence, Net Realization & Gemini Advisor (Extended + New)

| Method | Endpoint | Purpose | Auth | Request / Query Inputs | Expected Response | DB Tables | Validation / Errors |
|---|---|---|---|---|---|---|---|
| `GET` | `/api/markets` | Supported states, districts, commodities, grades | Public | Optional `state` | `{states, districts, commodities, grades}` | `markets` | Reuse & extend existing |
| `GET` | `/api/markets/prices` | Live/cached/sample mandi prices | Public | `state`, `district`, `market`, `crop`, `grade`, `include_sample` | `MarketPricesResponse` (`available`, `is_sample`, `items`, `source`) | `cached_market_records`, `markets` | Never mix sample & live; DB cache fallback on API fail |
| `POST` | `/api/markets/net-realization` | Deterministic single-option calculation | Public | `modal_price_per_qtl`, `quantity_qtl`, `distance_km`, `cost_per_km_per_qtl`, `handling_cost_per_qtl`, `mandi_fee_pct`, `commission_pct`, `other_expenses` | `NetRealizationResult` (`gross_value`, `transport_cost`, `handling_cost`, `market_charges`, `total_expenses`, `net_realization`, `net_per_quintal`, `cost_per_quintal`) | None (pure math) | `422` if `quantity_qtl <= 0` or negative costs |
| `POST` | `/api/markets/compare` | Compare & rank markets + verified buyers by net realization | Public | `client_id`, `commodity`, `grade`, `quantity_qtl`, `origin_district`, `include_sample`, optional `cost_overrides` | `MarketComparisonResponse` (`comparison_id`, `ranked_options[]`, `best_option`, `highest_headline_option`) | `markets`, `cached_market_records`, `transport_cost_rules`, `buyer_demands`, `market_comparisons` | `422` invalid quantity; `200` with empty/unavailable notice if no price records |
| `POST` | `/api/markets/ai-advice` | Grounded Gemini explanation of comparison results | Public | `comparison_id` (or inline comparison JSON), `language` (`te`/`hi`/`en`), `district`, `commodity` | `AiMarketAdviceResponse` (`advice`, `provider`, `is_fallback`, `disclaimer`, `sources`) | `market_comparisons`, `ai_market_insights` | Never invents prices; returns deterministic fallback if Gemini key missing |
| `GET` | `/api/assistant/suggestions` | Market-focused prompt suggestions & voice capabilities | Public | `language` (`te`/`hi`/`en`) | `{language, suggestions, voice}` | None | Reuse & extend `assistant.py` |
| `POST` | `/api/assistant/voice/tts` | Synthesize speech (Sarvam/Browser fallback) | Public | `text`, `language` (`te`/`hi`/`en`) | `VoiceTTSResponse` | None | Reuse `voice_service.py` |

---

## 3. Produce Listings & FPO Collective Selling (New)

| Method | Endpoint | Purpose | Auth | Request / Query Inputs | Expected Response | DB Tables | Validation / Errors |
|---|---|---|---|---|---|---|---|
| `POST` | `/api/produce` | Register farmer's available produce | `farmer` | `commodity`, `variety`, `grade`, `quantity_qtl`, `expected_price_per_qtl`, `district` | `ProduceListingItem` | `produce_listings`, `farmer_profiles` | `quantity_qtl > 0` |
| `GET` | `/api/produce` | List produce (own or open marketplace) | Authenticated | `mine_only`, `commodity`, `grade`, `district` | `list[ProduceListingItem]` | `produce_listings` | Farmers see own or public; buyers see `available` |
| `POST` | `/api/fpo` | Register a new FPO | `fpo_admin` | `name`, `registration_number`, `state`, `district`, `commission_pct` | `FpoItem` | `fpos` | `409` duplicate registration_number |
| `GET` | `/api/fpo` | List FPOs by state/district | Public | `state`, `district` | `list[FpoItem]` | `fpos` | — |
| `POST` | `/api/fpo/{fpo_id}/join` | Farmer requests to join FPO | `farmer` | `fpo_id` | `FpoMemberItem` (`status="pending"`) | `fpo_members` | `409` if already a member |
| `PATCH` | `/api/fpo/{fpo_id}/members/{member_id}` | Approve/reject farmer membership | `fpo_admin` (owner) | `status` (`active` | `rejected`) | `FpoMemberItem` | `fpo_members`, `fpos` | `403` if not this FPO's admin |
| `POST` | `/api/fpo/{fpo_id}/lots` | Create aggregated lot from member produce | `fpo_admin` (owner) | `commodity`, `grade`, `produce_listing_ids[]`, `target_price_per_qtl` | `AggregatedLotDetail` | `aggregated_lots`, `produce_listings` | All listings must match `commodity` & `grade` and belong to active members |
| `GET` | `/api/fpo/{fpo_id}/lots` | List FPO aggregated lots | Authenticated | `fpo_id` | `list[AggregatedLotDetail]` | `aggregated_lots`, `produce_listings` | — |
| `POST` | `/api/fpo/orders/{order_id}/distribute` | Compute & record proceeds distribution | `fpo_admin` (owner) | `order_id` | `list[ProceedsDistributionItem]` | `fpo_proceeds_distributions`, `selling_orders`, `produce_listings` | Order must be `delivered`/`completed` or `paid`; sum of `share_pct == 100%` |

---

## 4. Verified Buyer Marketplace (New)

| Method | Endpoint | Purpose | Auth | Request / Query Inputs | Expected Response | DB Tables | Validation / Errors |
|---|---|---|---|---|---|---|---|
| `POST` | `/api/buyers/profile` | Create/update buyer profile & verification docs | `buyer` | `business_name`, `buyer_type`, `license_or_gst`, `state`, `district` | `BuyerProfileItem` (`verification_status="pending"`) | `buyer_profiles` | Resets to `pending` if license changes |
| `GET` | `/api/buyers/demands` | List buyer demand listings | Public | `commodity`, `grade`, `district`, `verified_only` | `list[BuyerDemandItem]` (includes `verification_status`, `is_demo`) | `buyer_demands`, `buyer_profiles` | Never label `is_demo=True` or `pending` as verified |
| `POST` | `/api/buyers/demands` | Publish a buyer demand | `buyer` (verified) | `commodity`, `grade`, `required_quantity_qtl`, `offered_price_per_qtl`, `delivery_location`, `valid_until` | `BuyerDemandItem` | `buyer_demands`, `buyer_profiles` | `403` if `verification_status != "verified"` |

---

## 5. Selling Requests, Offers, Orders & Transactions (New)

| Method | Endpoint | Purpose | Auth | Request / Query Inputs | Expected Response | DB Tables | Validation / Errors |
|---|---|---|---|---|---|---|---|
| `POST` | `/api/orders/requests` | Create selling request (farmer or FPO lot) | `farmer` / `fpo_admin` | `produce_listing_id` or `aggregated_lot_id`, `target_buyer_id` (opt), `asking_price_per_qtl` | `SellingRequestItem` | `selling_requests` | Owner check on listing/lot |
| `GET` | `/api/orders/requests` | List selling requests | Authenticated | `mine_only`, `commodity`, `status` | `list[SellingRequestItem]` | `selling_requests` | Buyers see `open` requests |
| `POST` | `/api/orders/requests/{id}/offers` | Buyer submits an offer | `buyer` (verified) | `offered_price_per_qtl`, `quantity_qtl`, `transport_borne_by`, `notes` | `BuyerOfferItem` | `buyer_offers`, `selling_requests` | `403` if buyer unverified; `400` if request closed |
| `POST` | `/api/orders/offers/{offer_id}/accept` | Accept offer → create selling order | `farmer` / `fpo_admin` (owner) | `offer_id` | `SellingOrderItem` | `buyer_offers`, `selling_requests`, `selling_orders`, `transactions` | Atomically rejects competing pending offers |
| `POST` | `/api/orders/offers/{offer_id}/reject` | Reject buyer offer | `farmer` / `fpo_admin` (owner) | `offer_id` | `BuyerOfferItem` | `buyer_offers` | `403` owner check |
| `GET` | `/api/orders` | List selling orders for current user | Authenticated | `status` | `list[SellingOrderItem]` | `selling_orders`, `delivery_tracking`, `transactions` | Scoped to buyer, farmer, or FPO admin |
| `PATCH` | `/api/orders/{order_id}/delivery` | Update dispatch / transit / delivery | `farmer` / `fpo_admin` / `buyer` (party to order) | `status` (`dispatched`\|`in_transit`\|`delivered`\|`completed`), `vehicle_no`, `remarks` | `SellingOrderItem` | `selling_orders`, `delivery_tracking` | Enforces valid state transitions |
| `PATCH` | `/api/orders/{order_id}/payment` | Update transaction payment status | `buyer` / `admin` | `payment_status` (`pending`\|`escrow`\|`paid`\|`failed`), `payment_method`, `reference_no` | `TransactionItem` | `transactions`, `selling_orders` | `403` if not order's buyer or admin |

---

## 6. Platform Admin Governance (New)

| Method | Endpoint | Purpose | Auth | Request / Query Inputs | Expected Response | DB Tables | Validation / Errors |
|---|---|---|---|---|---|---|---|
| `GET` | `/api/admin/verifications` | List pending buyer & FPO verifications | `admin` | `status` (`pending`\|`verified`\|`rejected`) | `{buyers[], fpos[]}` | `buyer_profiles`, `fpos` | `403` if `role != "admin"` |
| `PATCH` | `/api/admin/buyers/{buyer_id}/verify` | Approve or reject buyer | `admin` | `status` (`verified`\|`rejected`), `notes` | `BuyerProfileItem` | `buyer_profiles` | Sets `verified_by_admin_id` & `verified_at` |
| `PATCH` | `/api/admin/fpos/{fpo_id}/verify` | Approve or reject FPO | `admin` | `status` (`verified`\|`rejected`) | `FpoItem` | `fpos` | `403` if `role != "admin"` |
| `GET` | `/api/admin/monitoring` | Market cache freshness, demo flags & transaction overview | `admin` | — | `{market_cache_count, latest_fetch, demo_buyers_count, total_orders, disputed_orders}` | `cached_market_records`, `buyer_profiles`, `selling_orders` | `403` if `role != "admin"` |
