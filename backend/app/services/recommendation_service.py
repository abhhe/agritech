"""Smart Farming Recommendations Service.

Generates structured recommendations for:
Irrigation, Sowing, Crop Care, Nutrient Management, Weather Precautions, Harvest Preparation.
Never fabricates precise irrigation quantities without sufficient crop, soil, weather, and area info.
"""

from app.schemas.recommendations import (
    RecommendationCard,
    SmartRecommendationRequest,
    SmartRecommendationResponse,
)
from app.services.weather_service import get_weather_for_district

NORTH_FLOOD = {"Darbhanga", "Madhubani", "Saharsa", "Supaul", "Purnia", "Katihar", "East Champaran", "West Champaran"}
SOUTH_DROUGHT = {"Gaya", "Nawada", "Aurangabad", "Rohtas", "Jehanabad", "Jamui", "Nalanda"}


async def generate_smart_recommendations(
    req: SmartRecommendationRequest,
) -> SmartRecommendationResponse:
    weather = await get_weather_for_district(req.district)
    hi = req.language == "hi"
    has_full_irrigation_context = bool(
        req.crop and req.soil_type and req.land_area_acres and weather.available
    )

    if req.district in NORTH_FLOOD:
        zone_note = (
            f"{req.district} (उत्तर बिहार): बाढ़ जोखिम क्षेत्र — जल निकासी और ऊंची नर्सरी पर ध्यान दें।"
            if hi
            else f"{req.district} (North Bihar): Flood-prone zone — prioritize drainage and raised beds."
        )
    elif req.district in SOUTH_DROUGHT:
        zone_note = (
            f"{req.district} (दक्षिण बिहार): कम वर्षा/सूखा संवेदनशील क्षेत्र — मल्चिंग व नमी संरक्षण अपनाएं।"
            if hi
            else f"{req.district} (South Bihar): Drought-sensitive zone — prioritize mulching and moisture conservation."
        )
    else:
        zone_note = (
            f"{req.district}: बिहार जलोढ़ मैदानी क्षेत्र।"
            if hi
            else f"{req.district}: Bihar alluvial plains agro-climatic zone."
        )

    if has_full_irrigation_context:
        upcoming_rain = sum(f.rain_mm for f in weather.forecast)
        irr_what = (
            f"अगले 3 दिनों में {upcoming_rain:.1f} मिमी बारिश का अनुमान है। {req.crop} ({req.growth_stage}) में जरूरत अनुसार हल्की सिंचाई तय करें।"
            if hi
            else f"3-day forecast rain is {upcoming_rain:.1f} mm. Plan light irrigation for {req.crop} ({req.growth_stage}) only if topsoil is dry."
        )
        irr_conf = "Medium (Based on live Open-Meteo + farmer soil/area inputs)"
    else:
        irr_what = (
            "सटीक पानी की मात्रा बताने के लिए मिट्टी का प्रकार, खेत का क्षेत्रफल (एकड़) और लाइव मौसम डेटा आवश्यक है। अभी केवल सामान्य नमी जांच की सलाह है।"
            if hi
            else "Precise irrigation volume cannot be computed without complete soil type, land area, and live weather data. Check root-zone moisture manually before irrigating."
        )
        irr_conf = "Low / Incomplete Context (Precise volume withheld honestly)"

    cards: list[RecommendationCard] = [
        RecommendationCard(
            category="Irrigation",
            title="सिंचाई मार्गदर्शन" if hi else "Irrigation Guidance",
            what_to_do=irr_what,
            why_it_matters="सही समय पर सिंचाई से जड़ें स्वस्थ रहती हैं और पानी/डीजल की बचत होती है।"
            if hi
            else "Timely irrigation protects root health and avoids wasting water or diesel.",
            when_to_do="सुबह या शाम के समय" if hi else "Early morning or evening",
            precautions="जलभराव न होने दें।" if hi else "Avoid waterlogging in heavy soils.",
            data_source=weather.source,
            confidence_note=irr_conf,
        ),
        RecommendationCard(
            category="Sowing",
            title="बुवाई और किस्म" if hi else "Sowing & Variety Care",
            what_to_do=(
                f"{req.crop} ({req.variety or 'स्थानीय प्रमाणित किस्म'}) के लिए सही दूरी और बीज उपचार अपनाएं।"
                if hi
                else f"Use certified seed and recommended spacing for {req.crop} ({req.variety or 'local recommended variety'})."
            ),
            why_it_matters="स्वस्थ बीज और सही दूरी से शुरुआती रोग कम होते हैं।"
            if hi
            else "Certified seeds and proper spacing reduce early-stage disease risk.",
            when_to_do=req.sowing_date or ("मौसम अनुसार सही समय पर" if hi else "At recommended seasonal window"),
            precautions="प्रमाणित बीज ही उपयोग करें।" if hi else "Verify germination and seed source.",
            data_source="BAU Sabour / ICAR Bihar Crop Practices",
            confidence_note="Medium (General Bihar agronomy rule)",
        ),
        RecommendationCard(
            category="Crop Care",
            title="फसल सुरक्षा" if hi else "Crop Care & Monitoring",
            what_to_do=(
                f"{req.growth_stage} अवस्था में सप्ताह में एक बार पत्तियों और तने की जांच करें।"
                if hi
                else f"Inspect leaves and stems weekly during {req.growth_stage} stage."
            ),
            why_it_matters="शुरुआती लक्षण पकड़ने से फसल नुकसान रोका जा सकता है।"
            if hi
            else "Early detection prevents widespread yield loss.",
            when_to_do="सप्ताह में एक बार" if hi else "Weekly field walk",
            precautions="बिना KVK सलाह के कोई भी रसायन न छिड़कें।"
            if hi
            else "Consult a local KVK expert before applying any chemical spray.",
            data_source="ICAR-NCIPM IPM Guidelines",
            confidence_note="High (Standard safe scouting practice)",
        ),
        RecommendationCard(
            category="Nutrient Management",
            title="पोषक तत्व प्रबंधन" if hi else "Nutrient Management",
            what_to_do=(
                "मृदा स्वास्थ्य कार्ड (Soil Health Card) के अनुसार संतुलित N, P, K और जिंक का उपयोग करें।"
                if hi
                else "Apply balanced N, P, K and Zinc guided by your Soil Health Card."
            ),
            why_it_matters="अंदाजे से अधिक यूरिया डालने से कीट व रोग बढ़ते हैं।"
            if hi
            else "Excess nitrogen increases pest susceptibility and input cost.",
            when_to_do="फसल अवस्था के अनुसार किस्तों में" if hi else "Split doses by growth stage",
            precautions="सटीक खाद मात्रा के लिए मिट्टी जांच रिपोर्ट देखें।"
            if hi
            else "Do not guess fertilizer quantities without a soil test.",
            data_source="Central Soil Testing Lab (biharsoilhealth.in)",
            confidence_note="Medium (Requires Soil Health Card for exact doses)",
        ),
        RecommendationCard(
            category="Weather Precautions",
            title="मौसम सावधानी" if hi else "Weather Precautions",
            what_to_do=(
                weather.warnings[0]
                if weather.warnings
                else (
                    "तेज हवा या बारिश से पहले छिड़काव न करें।"
                    if hi
                    else "Avoid foliar spraying before rain or during high winds."
                )
            ),
            why_it_matters="बारिश में दवा धुल जाती है और खर्च बेकार जाता है।"
            if hi
            else "Rain washes off sprays and wastes input cost.",
            when_to_do="छिड़काव से पहले" if hi else "Before any field spray",
            precautions="लाइव मौसम उपलब्ध न होने पर स्थानीय आकाशवाणी/मौसम केंद्र देखें।"
            if hi
            else "If live weather is unavailable, verify local IMD updates.",
            data_source=weather.source,
            confidence_note="High" if weather.available else "Low (Live weather unavailable)",
        ),
        RecommendationCard(
            category="Harvest Preparation",
            title="कटाई और भंडारण तैयारी" if hi else "Harvest Preparation",
            what_to_do=(
                "80-85% पकने पर कटाई की योजना बनाएं और साफ तिरपाल पर सुखाएं।"
                if hi
                else "Plan harvest at 80-85% physiological maturity and dry on clean tarpaulin."
            ),
            why_it_matters="सही नमी स्तर से मंडी और PACS में बेहतर भाव मिलता है।"
            if hi
            else "Proper moisture level improves grain quality and market price.",
            when_to_do="परिपक्वता के समय" if hi else "At crop maturity",
            precautions="गीली जमीन पर अनाज न सुखाएं।" if hi else "Avoid drying grain directly on bare soil.",
            data_source="ICAR Post-Harvest Guide",
            confidence_note="High (Standard post-harvest practice)",
        ),
    ]

    return SmartRecommendationResponse(
        district=req.district,
        crop=req.crop,
        agro_zone_note=zone_note,
        recommendations=cards,
        ai_summary=(
            f"{req.district} में {req.crop} ({req.growth_stage}) के लिए 6-चरणीय सलाह तैयार है।"
            if hi
            else f"6-part farming recommendation prepared for {req.crop} ({req.growth_stage}) in {req.district}."
        ),
        is_ai_fallback=True,
    )
