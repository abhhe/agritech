"""Bihar Agricultural RAG Service.

Uses pure-Python TF-IDF cosine vector search over curated Bihar agricultural
knowledge (ICAR, BAU Sabour, KVK, Bihar DBT, Soil Health Card).
Includes a minimum similarity score guardrail (RAG_MIN_SCORE) so weak matches
are rejected rather than hallucinated.
Easy to swap for FAISS / ChromaDB + dense embeddings when scaling.
"""

from dataclasses import dataclass
import math
import re
from collections import Counter

from app.core.config import get_settings


@dataclass
class KnowledgeChunk:
    id: str
    title: str
    tags: tuple[str, ...]
    content_en: str
    content_hi: str
    source: str


BIHAR_KNOWLEDGE_BASE: list[KnowledgeChunk] = [
    KnowledgeChunk(
        id="paddy-kharif",
        title="Bihar Paddy (Dhan) Kharif Management",
        tags=("paddy", "rice", "dhan", "धान", "kharif", "खरीफ", "khaira", "blast", "blight", "sowing", "rohtas", "kaimur"),
        content_en=(
            "Kharif paddy in Bihar (Rohtas, Kaimur, Aurangabad, East Champaran, Purnia): maintain 2-5 cm standing water "
            "during active tillering and panicle initiation. Watch for Khaira disease (zinc deficiency—pale leaves with "
            "rusty brown spots) and Rice Blast in humid weather. Contact your local KVK for exact zinc sulphate or fungicide dosage."
        ),
        content_hi=(
            "बिहार में खरीफ धान (रोहतास, कैमूर, औरंगाबाद, पूर्वी चंपारण, पूर्णिया): कल्ले निकलते समय खेत में 2-5 सेमी पानी रखें। "
            "नमी वाले मौसम में खैरा रोग (जिंक की कमी—पीली पत्तियों पर भूरे धब्बे) और झुलसा रोग (ब्लास्ट) पर नजर रखें। "
            "सटीक मात्रा के लिए नजदीकी कृषि विज्ञान केंद्र (KVK) से सलाह लें।"
        ),
        source="Reference: ICAR / BAU Sabour Bihar Kharif Paddy Guide",
    ),
    KnowledgeChunk(
        id="wheat-rabi",
        title="Bihar Wheat (Gehun) Rabi & CRI Irrigation",
        tags=("wheat", "gehun", "गेहूं", "rabi", "रबी", "rust", "smut", "irrigation", "सिंचाई", "cri", "sowing"),
        content_en=(
            "Rabi wheat sowing in Bihar is optimal from mid-November to early December (zero-tillage saves moisture after paddy). "
            "The first critical irrigation (Crown Root Initiation - CRI stage) is 21 days after sowing. Monitor leaves for Yellow/Stripe Rust."
        ),
        content_hi=(
            "बिहार में रबी गेहूं की बुवाई मध्य नवंबर से दिसंबर के पहले सप्ताह तक उत्तम रहती है (धान के बाद जीरो-टिलेज से नमी बचती है)। "
            "पहली महत्वपूर्ण सिंचाई (ताज मूल अवस्था - CRI) बुवाई के 21 दिन बाद करें। पत्तियों पर पीला रतुआ रोग की जांच करते रहें।"
        ),
        source="Reference: BAU Sabour / ICAR Rabi Wheat Advisory",
    ),
    KnowledgeChunk(
        id="maize-bihar",
        title="Bihar Maize (Makka) Belt Advisory",
        tags=("maize", "corn", "makka", "मक्का", "katihar", "purnia", "khagaria", "begusarai", "stalk rot", "blight"),
        content_en=(
            "Bihar (Katihar, Purnia, Khagaria, Samastipur, Begusarai) is a leading winter/spring maize belt. "
            "Avoid waterlogging by maintaining field drainage to prevent Stalk Rot, and inspect lower leaves for Maydis Leaf Blight."
        ),
        content_hi=(
            "बिहार (कटिहार, पूर्णिया, खगड़िया, समस्तीपुर, बेगूसराय) रबी और बसंत मक्का का प्रमुख क्षेत्र है। "
            "तना सड़न से बचने के लिए खेत में जलभराव न होने दें और निचली पत्तियों पर पत्ती झुलसा रोग की जांच करें।"
        ),
        source="Reference: ICAR-IIMR / Bihar Maize Package of Practices",
    ),
    KnowledgeChunk(
        id="pulses-zaid-rabi",
        title="Bihar Pulses (Masoor, Gram, Moong)",
        tags=("pulses", "dal", "masoor", "gram", "chana", "moong", "zaid", "गरमा", "चना", "मसूर", "मूंग"),
        content_en=(
            "Rabi pulses (Gram/Chana, Masoor) thrive in South Bihar Tal and Bhangar soils with residual moisture. "
            "Zaid/Garma Moong (March-June) is ideal between wheat harvest and Kharif paddy where tubewell/canal irrigation is available."
        ),
        content_hi=(
            "दक्षिण बिहार की टाल और भांगर मिट्टी में रबी दलहन (चना, मसूर) कम सिंचाई में अच्छा होता है। "
            "गेहूं कटाई और खरीफ धान के बीच (मार्च-जून) सिंचाई सुविधा होने पर गरमा मूंग की खेती लाभदायक है।"
        ),
        source="Reference: Bihar Department of Agriculture Crop Calendar",
    ),
    KnowledgeChunk(
        id="litchi-muzaffarpur",
        title="Muzaffarpur & Vaishali Shahi Litchi Care",
        tags=("litchi", "लीची", "muzaffarpur", "मुजफ्फरपुर", "vaishali", "stink bug", "fruit", "cracking", "blight"),
        content_en=(
            "For GI-tagged Shahi Litchi in Muzaffarpur and Vaishali: monitor tender shoots and panicles for Litchi Stink Bug "
            "and maintain light, regular irrigation during fruit growth to minimize fruit cracking. Consult NRC Litchi / KVK for spray schedules."
        ),
        content_hi=(
            "मुजफ्फरपुर और वैशाली की शाही लीची में मंजर और नई कोपलों पर लीची स्टिंक बग कीट की निगरानी करें। "
            "फल बनते समय हल्की और नियमित सिंचाई रखें ताकि फल न फटें। छिड़काव समय के लिए एनआरसी लीची या केवीके से संपर्क करें।"
        ),
        source="Reference: ICAR-NRC Litchi Muzaffarpur Advisory",
    ),
    KnowledgeChunk(
        id="bihar-soils",
        title="Bihar 5 Major Soil Types",
        tags=("soil", "मिट्टी", "khadar", "bhangar", "terai", "tal", "piedmont", "alluvial", "ph", "खादर", "भांगर"),
        content_en=(
            "Bihar has 5 major soil types: (1) Young Alluvium (Khadar) in flood-prone North Bihar, (2) Old Alluvium (Bhangar) in uplands, "
            "(3) Terai soil along the Nepal border (moist, slightly acidic), (4) Piedmont Swamp soil in NW West Champaran, and "
            "(5) Red & Yellow / Tal soils in South Bihar. Get a Soil Health Card at biharsoilhealth.in before applying fertilizers."
        ),
        content_hi=(
            "बिहार में 5 प्रमुख मिट्टी प्रकार हैं: (1) नवीन जलोढ़ (खादर - उत्तर बिहार), (2) पुरानी जलोढ़ (भांगर), "
            "(3) तराई मिट्टी (नेपाल सीमा के पास), (4) पीडमोंट दलदली मिट्टी (पश्चिम चंपारण), और (5) लाल-पीली / टाल मिट्टी (दक्षिण बिहार)। "
            "खाद डालने से पहले biharsoilhealth.in पर मिट्टी जांच कार्ड बनवाएं।"
        ),
        source="Reference: Central Soil Testing Lab (biharsoilhealth.in)",
    ),
    KnowledgeChunk(
        id="flood-drought-zones",
        title="North Bihar Flood vs South Bihar Drought Strategy",
        tags=("flood", "drought", "बाढ़", "सूखा", "darbhanga", "madhubani", "saharsa", "supaul", "gaya", "nawada", "aurangabad", "ahar", "pyne"),
        content_en=(
            "North Bihar (Darbhanga, Madhubani, Saharsa, Supaul, Purnia) faces monsoon flood risks from Kosi, Gandak, and Bagmati rivers—use "
            "submergence-tolerant paddy varieties and raised nursery beds. South Bihar (Gaya, Nawada, Aurangabad, Rohtas) faces drought risk—use "
            "mulching, zero-tillage, and Ahar-Pyne / Sone canal water scheduling."
        ),
        content_hi=(
            "उत्तर बिहार (दरभंगा, मधुबनी, सहरसा, सुपौल, पूर्णिया) में कोसी, गंडक और बागमती से बाढ़ का खतरा रहता है—जलमग्न सहनशील धान किस्में और ऊंची नर्सरी अपनाएं। "
            "दक्षिण बिहार (गया, नवादा, औरंगाबाद, रोहतास) में सूखे के जोखिम के लिए मल्चिंग, जीरो-टिलेज और आहर-पईन / नहर सिंचाई प्रबंधन करें।"
        ),
        source="Reference: BAMETI / Bihar Agro-Climatic Resilience Guide",
    ),
    KnowledgeChunk(
        id="bihar-market-apmc",
        title="Bihar Market & Selling Context",
        tags=("market", "mandi", "sell", "price", "मंडी", "बाजार", "बेचना", "भाव", "apmc", "enam", "fpo", "haat"),
        content_en=(
            "Bihar repealed the APMC Act in 2006, so farmers sell through local haats, PACS procurement centers, FPOs, or private buyers, "
            "and e-NAM coverage is limited. Compare prices across nearby markets, check moisture content before grain sale, and verify PACS MSP procurement dates."
        ),
        content_hi=(
            "बिहार में 2006 में APMC अधिनियम समाप्त होने के बाद किसान स्थानीय हाट, पैक्स (PACS) खरीद केंद्र, एफपीओ या निजी खरीदारों को उपज बेचते हैं। "
            "बेचने से पहले नजदीकी बाजारों के भाव की तुलना करें, अनाज की नमी जांचें और सरकारी समर्थन मूल्य (MSP) पर पैक्स खरीद की तारीख पता करें।"
        ),
        source="Reference: Bihar Agricultural Marketing & PACS Context",
    ),
]


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[\w\u0900-\u097F]+", text.lower())


class BiharRAGRetriever:
    """Pure-Python TF-IDF cosine similarity retriever."""

    def __init__(self, chunks: list[KnowledgeChunk]) -> None:
        self.chunks = chunks
        self.doc_tokens: list[Counter[str]] = []
        df: Counter[str] = Counter()

        for c in chunks:
            full_text = f"{c.title} {' '.join(c.tags)} {c.content_en} {c.content_hi}"
            counts = Counter(_tokenize(full_text))
            self.doc_tokens.append(counts)
            for term in counts:
                df[term] += 1

        n_docs = len(chunks)
        self.idf: dict[str, float] = {
            term: math.log((n_docs + 1) / (freq + 1)) + 1.0
            for term, freq in df.items()
        }
        self.doc_vectors: list[dict[str, float]] = [
            self._tfidf(counts) for counts in self.doc_tokens
        ]

    def _tfidf(self, counts: Counter[str]) -> dict[str, float]:
        vec = {t: tf * self.idf.get(t, 1.0) for t, tf in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, query: str, language: str = "en", top_k: int = 3) -> list[dict[str, str | float]]:
        settings = get_settings()
        q_vec = self._tfidf(Counter(_tokenize(query)))
        if not q_vec:
            return []

        scored: list[tuple[float, KnowledgeChunk]] = []
        for idx, d_vec in enumerate(self.doc_vectors):
            sim = sum(val * d_vec.get(term, 0.0) for term, val in q_vec.items())
            if sim >= settings.RAG_MIN_SCORE:
                scored.append((sim, self.chunks[idx]))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "id": c.id,
                "title": c.title,
                "text": c.content_hi if language == "hi" else c.content_en,
                "source": c.source,
                "score": round(score, 3),
            }
            for score, c in scored[:top_k]
        ]


_retriever = BiharRAGRetriever(BIHAR_KNOWLEDGE_BASE)


def retrieve_context(query: str, language: str = "en", top_k: int = 3) -> list[dict[str, str | float]]:
    return _retriever.search(query=query, language=language, top_k=top_k)
