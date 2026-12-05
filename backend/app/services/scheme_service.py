"""Government Schemes Service (Bihar & Central official portals)."""

from app.schemas.market_schemes_knowledge import SchemeItem, SchemesResponse

SCHEMES: list[SchemeItem] = [
    SchemeItem(
        id="bihar-dbt-input",
        name="Bihar Krishi Input Anudan / DBT Portal",
        name_hi="बिहार कृषि इनपुट अनुदान / डीबीटी पोर्टल",
        category="State Subsidy",
        description="Direct Benefit Transfer portal for Bihar farmers for seed subsidy, diesel subsidy, and crop loss grants.",
        description_hi="बिहार के किसानों को बीज अनुदान, डीजल अनुदान और फसल क्षति सहायता सीधे बैंक खाते में पाने का आधिकारिक पोर्टल।",
        eligibility="Registered farmers of Bihar with Farmer Registration ID (DBT). Verify current notification on portal.",
        eligibility_hi="डीबीटी पोर्टल पर पंजीकृत बिहार के किसान। वर्तमान अधिसूचना पोर्टल पर जांचें।",
        benefits="Direct bank transfer subsidies for seeds, diesel irrigation, and notified crop damage.",
        benefits_hi="बीज, डीजल सिंचाई और अधिसूचित फसल क्षति के लिए सीधे बैंक खाते में अनुदान।",
        required_documents=["Aadhaar Card", "Bank Passbook", "Land Possession Certificate (LPC) / Receipt", "Mobile Number"],
        application_steps=[
            "Visit dbtagriculture.bihar.gov.in and complete Farmer Registration.",
            "Select the active scheme (Diesel Anudan / Input Anudan / Seed).",
            "Upload land receipt and submit OTP-verified application.",
        ],
        application_steps_hi=[
            "dbtagriculture.bihar.gov.in पर जाएं और किसान पंजीकरण पूरा करें।",
            "सक्रिय योजना (डीजल अनुदान / इनपुट अनुदान / बीज) चुनें।",
            "जमीन की रसीद अपलोड करें और OTP से आवेदन जमा करें।",
        ],
        official_website="https://dbtagriculture.bihar.gov.in/",
        last_verified="2026-12-05",
    ),
    SchemeItem(
        id="pm-kisan",
        name="PM-KISAN Samman Nidhi",
        name_hi="पीएम-किसान सम्मान निधि",
        category="Income Support",
        description="Central income support scheme for eligible landholding farmer families.",
        description_hi="पात्र भूमिधारक किसान परिवारों के लिए केंद्र सरकार की आर्थिक सहायता योजना।",
        eligibility="Landholding farmer families subject to official PM-KISAN exclusion criteria.",
        eligibility_hi="आधिकारिक पीएम-किसान पात्रता एवं अपवर्जन नियमों के अनुसार भूमिधारक किसान परिवार।",
        benefits="Rs. 6,000 per year in three equal installments of Rs. 2,000 via DBT.",
        benefits_hi="तीन समान किस्तों (₹2,000 प्रत्येक) में प्रति वर्ष ₹6,000 सीधे बैंक खाते में।",
        required_documents=["Aadhaar Card", "Bank Account (e-KYC completed)", "Land Records"],
        application_steps=[
            "Visit pmkisan.gov.in -> New Farmer Registration (or visit local CSC).",
            "Complete Aadhaar e-KYC and verify land seeding status.",
        ],
        application_steps_hi=[
            "pmkisan.gov.in पर जाएं या नजदीकी CSC केंद्र से नया किसान पंजीकरण करें।",
            "आधार e-KYC और भूमि सत्यापन पूरा करें।",
        ],
        official_website="https://pmkisan.gov.in/",
        last_verified="2026-12-05",
    ),
    SchemeItem(
        id="soil-health-card",
        name="Soil Health Card (Mitti Bihar / SHC)",
        name_hi="मृदा स्वास्थ्य कार्ड (मिट्टी बिहार)",
        category="Soil Health",
        description="Soil nutrient testing (N, P, K, pH, micronutrients) and crop-wise fertilizer guidance.",
        description_hi="मिट्टी की जांच (एन, पी, के, पीएच, सूक्ष्म पोषक तत्व) और फसल के अनुसार खाद की सलाह।",
        eligibility="All farmers; samples can be submitted through local block agriculture office or KVK.",
        eligibility_hi="सभी किसान; प्रखंड कृषि कार्यालय या केवीके के माध्यम से मिट्टी का नमूना दे सकते हैं।",
        benefits="Free or subsidized soil testing report and balanced fertilizer recommendations.",
        benefits_hi="मिट्टी जांच रिपोर्ट और संतुलित खाद उपयोग की सिफारिश।",
        required_documents=["Aadhaar Card", "Farmer Registration ID", "Plot / Khata Details"],
        application_steps=[
            "Collect soil sample from 15 cm depth across your plot.",
            "Submit at block agriculture office or KVK soil lab; track on soilhealth.dac.gov.in.",
        ],
        application_steps_hi=[
            "खेत से 15 सेमी गहराई से मिट्टी का नमूना लें।",
            "प्रखंड कृषि कार्यालय या KVK लैब में जमा करें और soilhealth.dac.gov.in पर रिपोर्ट देखें।",
        ],
        official_website="https://soilhealth.dac.gov.in/",
        last_verified="2026-12-05",
    ),
    SchemeItem(
        id="bihar-fasal-sahayata",
        name="Bihar Rajya Fasal Sahayata Yojana",
        name_hi="बिहार राज्य फसल सहायता योजना",
        category="Crop Protection",
        description="State-level crop assistance scheme for Bihar farmers facing yield loss due to natural calamities.",
        description_hi="प्राकृतिक आपदा या उपज में कमी होने पर बिहार के किसानों को राज्य सरकार की फसल सहायता।",
        eligibility="Raiyat and Non-Raiyat farmers of Bihar cultivating notified Kharif/Rabi crops.",
        eligibility_hi="बिहार के रैयत और गैर-रैयत किसान जो अधिसूचित खरीफ/रबी फसल उगाते हैं।",
        benefits="Financial assistance per hectare based on notified crop yield reduction thresholds.",
        benefits_hi="अधिसूचित फसल की उपज में कमी के आधार पर प्रति हेक्टेयर आर्थिक सहायता।",
        required_documents=["Bihar DBT Registration", "Aadhaar Card", "Land / Self-Declaration Certificate"],
        application_steps=[
            "Apply during notified Kharif/Rabi window via Bihar Cooperative / DBT portal.",
            "Select sown crop and upload Raiyat/Non-Raiyat declaration.",
        ],
        application_steps_hi=[
            "निर्धारित खरीफ/रबी समय में बिहार सहकारिता / DBT पोर्टल से आवेदन करें।",
            "बोई गई फसल चुनें और रैयत/गैर-रैयत प्रमाणपत्र अपलोड करें।",
        ],
        official_website="https://dbtagriculture.bihar.gov.in/",
        last_verified="2026-12-05",
    ),
]


def list_schemes(category: str = "All", query: str = "") -> SchemesResponse:
    items = SCHEMES
    if category and category.lower() != "all":
        items = [s for s in items if s.category.lower() == category.lower()]
    if query.strip():
        q = query.strip().lower()
        items = [
            s
            for s in items
            if q in s.name.lower()
            or q in s.name_hi.lower()
            or q in s.description.lower()
            or q in s.description_hi.lower()
        ]
    return SchemesResponse(
        items=items,
        notice="Always verify current application windows and official eligibility rules on the linked government portals.",
    )


def get_scheme_by_id(scheme_id: str) -> SchemeItem | None:
    for s in SCHEMES:
        if s.id == scheme_id:
            return s
    return None
