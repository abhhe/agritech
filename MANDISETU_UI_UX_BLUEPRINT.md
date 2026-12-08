# MANDISETU — UI/UX & Navigation Blueprint

**Design Philosophy:** Mobile-first, high-contrast, clutter-free, accessible to farmers with limited digital literacy, and fully localized in **Telugu (`te`)**, **Hindi (`hi`)**, and **English (`en`)**.  
**UI Foundation Reused:** React 19 + Tailwind CSS v4 + Lucide icons + `Layout.tsx` (sticky top header, offline banner, language switcher, 5-item mobile bottom nav).

---

## 1. Role-Based Navigation Hierarchy

### 1.1 Farmer Navigation (`role === 'farmer'` or Guest)
- **Desktop Nav:** `Home` (`/`), `Dashboard` (`/dashboard`), `Market Prices` (`/markets`), `Compare & Net Return` (`/compare`), `Buyers` (`/buyers`), `FPO Collective` (`/fpo`), `Orders` (`/orders`), `Profile` (`/profile`)
- **Mobile Bottom Nav (5 items):** `Home`, `Prices`, `Compare`, `Orders`, `Profile`

### 1.2 FPO Administrator Navigation (`role === 'fpo_admin'`)
- **Desktop Nav:** `FPO Hub` (`/fpo`), `Lot Aggregation` (`/fpo?tab=lots`), `Compare Markets` (`/compare`), `Buyer Marketplace` (`/buyers`), `Bulk Orders` (`/orders`), `Profile` (`/profile`)
- **Mobile Bottom Nav (5 items):** `FPO Hub`, `Lots`, `Compare`, `Orders`, `Profile`

### 1.3 Buyer Navigation (`role === 'buyer'`)
- **Desktop Nav:** `Marketplace` (`/buyers`), `My Demands` (`/buyers?tab=demands`), `Open Requests` (`/orders?tab=requests`), `My Orders` (`/orders`), `Verification` (`/profile`)
- **Mobile Bottom Nav (5 items):** `Market`, `Demands`, `Requests`, `Orders`, `Profile`

### 1.4 Platform Administrator Navigation (`role === 'admin'`)
- **Desktop Nav:** `Verification Queue` (`/admin`), `Market Health` (`/admin?tab=markets`), `Transactions` (`/orders`), `Profile` (`/profile`)
- **Mobile Bottom Nav (5 items):** `Verify`, `Markets`, `Orders`, `Settings`, `Profile`

> **Excluded from Primary Navigation:** `/diagnosis`, `/recommendations`, `/knowledge`, `/weather`, `/schemes` remain mounted in `App.tsx` for backward compatibility but are removed from the main nav bars.

---

## 2. Wireframe-Level Page Specifications

### Page 1: Landing (`/`) — Rebranded `Landing.tsx`
- **Top Hero:** MANDISETU badge, simple headline ("Know Your Real Crop Profit Before You Sell"), 3-step visual strip (`1. Check Prices` → `2. Calculate Net Return` → `3. Sell Direct or via FPO`).
- **Primary CTAs:** `Compare Markets Now` (`/compare`), `Check Live Mandi Prices` (`/markets`), `Login / Register` (`/profile`).
- **Language Picker:** Prominent `తెలుగు | हिन्दी | English` pills above the fold.

### Page 2: Farmer Dashboard (`/dashboard`) — Refactored `Dashboard.tsx`
- **Header:** Greeting + District selector + FPO Membership badge.
- **4 Actionable Summary Cards (no decorative clutter):**
  1. *My Registered Produce* (count + "Register Produce" button)
  2. *Active Selling Requests & Offers* (pending offers count)
  3. *Active Orders* (latest status pill)
  4. *Quick Market Comparison* (one-tap shortcut for farmer's `primary_crop`)

### Page 3: Market Price Intelligence (`/markets`) — Extended `MandiPrices.tsx`
- **Filter Bar:** State, District, Commodity, Grade (`All`, `FAQ`, `Grade A`, `Grade B`).
- **Data Provenance Banner:** Clearly displays `Live AGMARKNET` (green), `Cached AGMARKNET` (blue), or `DEMO SAMPLE DATA — NOT LIVE` (amber) with `price_date` and `source`.
- **Price Cards:** Market Name, Commodity + Grade, Modal Price (large bold `₹/Quintal`), Min–Max range, and a `"Calculate Net Return →"` button that pre-fills `/compare`.

### Page 4: Market Comparison, Net Realization & Gemini Advisor (`/compare`) — New `MarketComparison.tsx`
- **Left / Top Input Panel:** Commodity, Grade, Quantity (Quintals), Origin District, plus expandable "Adjust Transport & Mandi Costs" (defaults populated deterministically).
- **Ranked Comparison Cards (Sorted by Net Realization):**
  - **Rank #1 Badge:** `"Best Net Return"` (highlighted green border).
  - **Breakdown Table per Option:** Gross Value (`₹`) − Transport (`₹`) − Handling (`₹`) − Mandi Fees (`₹`) = **Net Realization (`₹`)** and **Net per Quintal (`₹/qtl`)**.
  - **Explicit Warning if Highest Headline Price ≠ Best Net Return** (e.g., *"Distant mandi offers ₹100/qtl more, but ₹180/qtl extra transport reduces your net return"*).
- **Gemini AI Market Advisor Panel:**
  - `"Explain These Results (AI)"` button + Voice Read-Aloud (`Volume2` icon).
  - Displays plain-language explanation in `te`/`hi`/`en` with **non-guarantee disclaimer**.

### Page 5: Buyer Marketplace (`/buyers`) — New `BuyerMarketplace.tsx`
- **Verification Filter:** Toggle `"Verified Buyers Only"` (default ON).
- **Buyer Demand Cards:** Business Name, Buyer Type, **Verification Badge** (`Verified` green shield vs. `Demo / Unverified` amber warning), Commodity & Grade, Required Qty, Offered Price (`₹/qtl`), Delivery Location, `"Send Selling Request"` CTA.

### Page 6: FPO Hub & Collective Selling (`/fpo`) — New `FpoHub.tsx`
- **Farmer View:** Browse local FPOs, `"Join FPO"` button, contribute registered produce into an open `Aggregated Lot`, view personal share & payout status.
- **FPO Admin View:** Member approval list, `"Create Bulk Lot"` (groups by commodity + grade), `"Publish Bulk Selling Request"`, and `"Distribute Proceeds"` button showing per-farmer share breakdown.

### Page 7: Orders & Transactions (`/orders`) — New `OrdersTransactions.tsx`
- **Tabs:** `Selling Requests & Offers` | `Active Orders` | `Transaction History`.
- **Offer Card:** Buyer Name (with verification badge), Offered Price, Transport Borne By, `"Accept Offer"` / `"Reject"` buttons.
- **Order Stepper:** Visual 4-step progress bar (`Confirmed` → `Dispatched` → `Delivered` → `Paid`) with vehicle number, delivery confirmation button, and payment reference number.

### Page 8: Admin Verification & Monitoring (`/admin`) — New `AdminVerification.tsx`
- **Verification Queue:** Pending Buyers & FPOs with GST/License number, district, and `Approve` / `Reject` actions.
- **System Health:** AGMARKNET last fetch timestamp, cached record count, demo buyer count, and disputed orders list.
