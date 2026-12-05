"""Farming Knowledge Centre Service (Bihar-focused verified guidance)."""

from app.schemas.market_schemes_knowledge import KnowledgeArticle, KnowledgeListResponse

CATEGORIES = [
    "Paddy",
    "Wheat",
    "Maize",
    "Pulses",
    "Vegetables",
    "Irrigation",
    "Soil health",
    "Crop protection",
    "Harvesting",
    "Storage",
]

ARTICLES: list[KnowledgeArticle] = [
    KnowledgeArticle(
        id="paddy-kharif-bihar",
        category="Paddy",
        title="Kharif Paddy Cultivation & Flood Resilience in Bihar",
        title_hi="बिहार में खरीफ धान की खेती और बाढ़ प्रबंधन",
        summary="Practical steps for nursery preparation, transplanting, and managing Khaira (zinc deficiency) in Bihar.",
        summary_hi="बिहार में धान की नर्सरी, रोपाई और खैरा रोग (जिंक की कमी) से बचाव के व्यावहारिक कदम।",
        steps=[
            "Prepare raised nursery beds in flood-prone North Bihar districts.",
            "Transplant 21-25 day old seedlings at proper spacing.",
            "Maintain 2-5 cm standing water during active tillering.",
            "Monitor leaves for pale yellow patches with brown spots (Khaira); consult KVK for zinc sulphate guidance.",
        ],
        steps_hi=[
            "बाढ़ प्रभावित उत्तर बिहार जिलों में ऊंची नर्सरी क्यारी बनाएं।",
            "21-25 दिन के स्वस्थ पौध की उचित दूरी पर रोपाई करें।",
            "कल्ले निकलते समय खेत में 2-5 सेमी पानी बनाए रखें।",
            "पत्तियों पर पीले-भूरे धब्बे (खैरा) दिखें तो जिंक की सही मात्रा के लिए KVK से सलाह लें।",
        ],
        bihar_note="Recommended for Rohtas, Kaimur, East Champaran, Darbhanga, and Purnia.",
        bihar_note_hi="रोहतास, कैमूर, पूर्वी चंपारण, दरभंगा और पूर्णिया के लिए विशेष रूप से उपयोगी।",
        related_topics=["Irrigation", "Crop protection", "Soil health"],
        source="ICAR / BAU Sabour Package of Practices",
    ),
    KnowledgeArticle(
        id="wheat-rabi-cri",
        category="Wheat",
        title="Rabi Wheat Sowing & Critical CRI Irrigation",
        title_hi="रबी गेहूं की बुवाई और CRI सिंचाई प्रबंधन",
        summary="Timely sowing and Crown Root Initiation (CRI) irrigation at 21 days boost Bihar wheat yields.",
        summary_hi="समय पर बुवाई और बुवाई के 21 दिन बाद पहली सिंचाई (CRI) से गेहूं की अच्छी उपज मिलती है।",
        steps=[
            "Complete sowing between mid-November and early December.",
            "Use zero-tillage sowing after paddy harvest to conserve residual soil moisture.",
            "Give first irrigation at 21 days (CRI stage).",
            "Inspect leaves in January-February for yellow powdery stripes (Yellow Rust).",
        ],
        steps_hi=[
            "मध्य नवंबर से दिसंबर के पहले सप्ताह के बीच बुवाई पूरी करें।",
            "धान कटाई के बाद जीरो-टिलेज से बुवाई कर खेत की नमी बचाएं।",
            "बुवाई के 21 दिन बाद पहली मुख्य सिंचाई (ताज मूल अवस्था) जरूर करें।",
            "जनवरी-फरवरी में पत्तियों पर पीले पाउडर (पीला रतुआ) की जांच करें।",
        ],
        bihar_note="Zero-tillage is widely adopted in Rohtas, Buxar, and Patna.",
        bihar_note_hi="रोहतास, बक्सर और पटना में जीरो-टिलेज तकनीक अत्यंत सफल रही है।",
        related_topics=["Irrigation", "Soil health", "Harvesting"],
        source="BAU Sabour / ICAR Wheat Advisory",
    ),
    KnowledgeArticle(
        id="maize-bihar-belt",
        category="Maize",
        title="Winter & Kharif Maize Management in Bihar",
        title_hi="बिहार में रबी व खरीफ मक्का की देखभाल",
        summary="Drainage and blight monitoring are key in Bihar's Seemanchal and Kosi maize belt.",
        summary_hi="सीमांचल और कोसी मक्का क्षेत्र में जल निकासी और पत्ती झुलसा की निगरानी सबसे जरूरी है।",
        steps=[
            "Ensure field drainage channels so rainwater does not stagnate.",
            "Avoid excess nitrogen application in a single dose.",
            "Check lower leaves for elongated tan lesions (Maydis Leaf Blight).",
        ],
        steps_hi=[
            "खेत में पानी न ठहरने दें—जल निकासी की नाली बनाएं।",
            "एक साथ अधिक यूरिया न डालें, किस्तों में प्रयोग करें।",
            "निचली पत्तियों पर लंबे भूरे धब्बों (पत्ती झुलसा) की जांच करते रहें।",
        ],
        bihar_note="Major belt: Katihar, Purnia, Khagaria, Samastipur, Begusarai.",
        bihar_note_hi="प्रमुख क्षेत्र: कटिहार, पूर्णिया, खगड़िया, समस्तीपुर, बेगूसराय।",
        related_topics=["Crop protection", "Storage"],
        source="ICAR-IIMR Maize Guide",
    ),
    KnowledgeArticle(
        id="pulses-tal-zaid",
        category="Pulses",
        title="Rabi Pulses (Gram/Masoor) & Zaid Moong",
        title_hi="रबी दलहन (चना/मसूर) और गरमा मूंग",
        summary="Low-water pulse cropping for South Bihar Tal lands and summer Zaid window.",
        summary_hi="दक्षिण बिहार के टाल क्षेत्र और गर्मी (जायद) के लिए कम पानी वाली दलहन खेती।",
        steps=[
            "Sow Gram/Masoor in residual moisture in Tal/Bhangar soils.",
            "Avoid over-irrigation to prevent root wilt.",
            "Grow 60-65 day Zaid Moong between wheat harvest and paddy sowing if irrigation is available.",
        ],
        steps_hi=[
            "टाल/भांगर मिट्टी में बची हुई नमी पर चना और मसूर की बुवाई करें।",
            "अधिक सिंचाई से बचें ताकि उकठा रोग न लगे।",
            "सिंचाई सुविधा होने पर गेहूं और धान के बीच 60-65 दिन की गरमा मूंग उगाएं।",
        ],
        bihar_note="Suited to Patna (Mokama Tal), Nalanda, Gaya, and Nawada.",
        bihar_note_hi="पटना (मोकामा टाल), नालंदा, गया और नवादा के लिए उपयुक्त।",
        related_topics=["Soil health", "Harvesting"],
        source="Bihar Department of Agriculture Crop Calendar",
    ),
    KnowledgeArticle(
        id="vegetables-litchi-horticulture",
        category="Vegetables",
        title="Seasonal Vegetables & Kitchen/Market Gardening",
        title_hi="मौसमी सब्जियां और बाजार के लिए खेती",
        summary="Fast-turnaround vegetable care (Potato, Tomato, Cucurbits) for smallholders.",
        summary_hi="छोटे किसानों के लिए आलू, टमाटर और लत्ती वाली सब्जियों की देखभाल।",
        steps=[
            "Use raised beds for Potato and Tomato to prevent root rot.",
            "Inspect Tomato leaves for early blight spots after humid nights.",
            "Harvest vegetables early morning for better freshness at local haats.",
        ],
        steps_hi=[
            "आलू और टमाटर की खेती उठी हुई मेड़ों पर करें ताकि जड़ न सड़े।",
            "नमी वाली रातों के बाद टमाटर की पत्तियों पर झुलसा रोग की जांच करें।",
            "स्थानीय हाट में ताजा उपज बेचने के लिए सुबह-सुबह तुड़ाई करें।",
        ],
        bihar_note="Nalanda and Vaishali are major vegetable-producing districts.",
        bihar_note_hi="नालंदा और वैशाली बिहार के प्रमुख सब्जी उत्पादक जिले हैं।",
        related_topics=["Crop protection", "Storage"],
        source="Bihar Horticulture Extension Guide",
    ),
    KnowledgeArticle(
        id="irrigation-scheduling",
        category="Irrigation",
        title="Smart Irrigation Scheduling & Moisture Conservation",
        title_hi="सही समय पर सिंचाई और नमी संरक्षण",
        summary="Save diesel/electricity and protect roots by matching irrigation to crop stage and rainfall.",
        summary_hi="फसल की अवस्था और बारिश के अनुसार सिंचाई कर डीजल/बिजली बचाएं।",
        steps=[
            "Check 3-day rainfall forecast before starting pump or canal irrigation.",
            "Irrigate during early morning or evening to reduce evaporation loss.",
            "Use straw mulching in South Bihar drought-prone plots.",
        ],
        steps_hi=[
            "पंप या नहर से सिंचाई करने से पहले 3 दिन का बारिश का अनुमान देखें।",
            "वाष्पीकरण से पानी बचाने के लिए सुबह या शाम को सिंचाई करें।",
            "सूखा प्रभावित दक्षिण बिहार में पुआल/पराली से मल्चिंग करें।",
        ],
        bihar_note="Ahar-Pyne and Sone Canal scheduling are critical in South Bihar.",
        bihar_note_hi="दक्षिण बिहार में आहर-पईन और सोन नहर सिंचाई प्रबंधन अत्यंत उपयोगी है।",
        related_topics=["Wheat", "Paddy", "Soil health"],
        source="ICAR Water Management Advisory",
    ),
    KnowledgeArticle(
        id="soil-health-card-bihar",
        category="Soil health",
        title="Understanding Your Bihar Soil Health Card",
        title_hi="बिहार मृदा स्वास्थ्य कार्ड को कैसे समझें",
        summary="How to sample soil and balance N, P, K, pH, and Zinc based on lab tests.",
        summary_hi="मिट्टी का नमूना लेने और लैब रिपोर्ट के अनुसार संतुलित खाद डालने का तरीका।",
        steps=[
            "Collect soil from 15 cm depth at 5-6 spots in your field and mix.",
            "Submit sample to your block agriculture office or KVK soil lab.",
            "Apply fertilizers according to N, P, K, and Zinc status instead of guessing.",
        ],
        steps_hi=[
            "खेत के 5-6 स्थानों से 15 सेमी गहराई की मिट्टी लेकर मिलाएं।",
            "नमूना प्रखंड कृषि कार्यालय या KVK मिट्टी जांच लैब में जमा करें।",
            "अंदाजे की बजाय रिपोर्ट में दिए N, P, K और जिंक स्तर के अनुसार खाद डालें।",
        ],
        bihar_note="Track reports at biharsoilhealth.in or soilhealth.dac.gov.in.",
        bihar_note_hi="रिपोर्ट biharsoilhealth.in या soilhealth.dac.gov.in पर देखें।",
        related_topics=["Paddy", "Wheat", "Pulses"],
        source="Central Soil Testing Lab (biharsoilhealth.in)",
    ),
    KnowledgeArticle(
        id="crop-protection-ipm",
        category="Crop protection",
        title="Safe Integrated Pest Management (IPM)",
        title_hi="सुरक्षित समेकित कीट एवं रोग प्रबंधन (IPM)",
        summary="Inspect fields regularly and consult KVK experts before using chemical sprays.",
        summary_hi="नियमित खेत निरीक्षण करें और रासायनिक छिड़काव से पहले KVK विशेषज्ञ से सलाह लें।",
        steps=[
            "Walk across the field weekly to spot early leaf spots or pests.",
            "Remove heavily diseased leaves and keep bunds weed-free.",
            "Avoid spraying right before rain or during high winds.",
            "Always confirm exact chemical name and dosage with a KVK expert.",
        ],
        steps_hi=[
            "हर सप्ताह खेत में घूमकर पत्तियों पर शुरुआती धब्बे या कीट देखें।",
            "अधिक रोगग्रस्त पत्तियों को हटाएं और मेड़ों को खरपतवार मुक्त रखें।",
            "बारिश से ठीक पहले या तेज हवा में छिड़काव न करें।",
            "किसी भी दवा की सटीक मात्रा के लिए KVK विशेषज्ञ से पुष्टि जरूर करें।",
        ],
        bihar_note="Litchi Stink Bug and Paddy Blast require timely KVK-guided action.",
        bihar_note_hi="लीची स्टिंक बग और धान के झुलसा रोग में समय पर KVK सलाह जरूरी है।",
        related_topics=["Paddy", "Vegetables", "Irrigation"],
        source="ICAR-NCIPM Safe Crop Protection Guidelines",
    ),
    KnowledgeArticle(
        id="harvesting-readiness",
        category="Harvesting",
        title="Harvesting at Right Maturity to Reduce Grain Loss",
        title_hi="सही समय पर कटाई और नुकसान से बचाव",
        summary="Harvesting too early or too late reduces grain weight and market price.",
        summary_hi="बहुत जल्दी या देरी से कटाई करने पर दाने का वजन और बाजार भाव दोनों घटते हैं।",
        steps=[
            "Harvest paddy when 80-85% of grains turn golden straw-colored.",
            "Avoid harvesting during wet/rainy weather.",
            "Dry harvested produce on clean tarpaulin rather than bare soil.",
        ],
        steps_hi=[
            "जब 80-85% धान की बालियां सुनहरी हो जाएं तब कटाई करें।",
            "बारिश या गीले मौसम में कटाई करने से बचें।",
            "कटी फसल को सीधी मिट्टी के बजाय साफ तिरपाल पर सुखाएं।",
        ],
        bihar_note="Proper drying helps meet PACS MSP moisture standards.",
        bihar_note_hi="अच्छी तरह सुखाने से PACS MSP खरीद में नमी की समस्या नहीं आती।",
        related_topics=["Storage", "Wheat", "Paddy"],
        source="ICAR Post-Harvest Management Guide",
    ),
    KnowledgeArticle(
        id="storage-safe-grain",
        category="Storage",
        title="Safe Grain Storage & Moisture Control",
        title_hi="अनाज का सुरक्षित भंडारण और नमी नियंत्रण",
        summary="Prevent insect damage and mold during humid Bihar monsoon months.",
        summary_hi="बिहार के नमी वाले मानसून में अनाज को घुन और फफूंद से बचाने के उपाय।",
        steps=[
            "Sun-dry grains thoroughly until crisp before bagging.",
            "Clean storage bins/rooms and seal cracks before filling.",
            "Keep sacks on wooden planks/dunnage away from damp walls and floors.",
        ],
        steps_hi=[
            "बोरे में भरने से पहले अनाज को धूप में अच्छी तरह सुखाएं।",
            "भंडारण कक्ष या कोठी को साफ करें और दरारें बंद करें।",
            "बोरियों को सीधी गीली जमीन या दीवार से दूर लकड़ी के तख्तों पर रखें।",
        ],
        bihar_note="Essential during humid July-September monsoon storage in Bihar.",
        bihar_note_hi="जुलाई-सितंबर की नमी में अनाज को सुरक्षित रखने के लिए अत्यंत आवश्यक।",
        related_topics=["Harvesting", "Maize", "Pulses"],
        source="ICAR-CIPHET Grain Storage Guidelines",
    ),
]


def list_articles(category: str = "All", query: str = "") -> KnowledgeListResponse:
    items = ARTICLES
    if category and category.lower() != "all":
        items = [a for a in items if a.category.lower() == category.lower()]
    if query.strip():
        q = query.strip().lower()
        items = [
            a
            for a in items
            if q in a.title.lower()
            or q in a.title_hi.lower()
            or q in a.summary.lower()
            or q in a.summary_hi.lower()
            or q in a.category.lower()
        ]
    return KnowledgeListResponse(items=items, categories=CATEGORIES)


def get_article(article_id: str) -> KnowledgeArticle | None:
    for a in ARTICLES:
        if a.id == article_id:
            return a
    return None
