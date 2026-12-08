import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  Camera,
  CloudSun,
  IndianRupee,
  Landmark,
  LayoutDashboard,
  MessageSquare,
  Sprout,
  Wheat,
} from 'lucide-react';
import { useApp } from '../context/useApp';

export default function Landing() {
  const { language, district, t } = useApp();
  const hi = language !== 'en';

  const features = [
    {
      to: '/assistant',
      icon: MessageSquare,
      title: t.nav.assistant,
      desc: hi
        ? 'हिन्दी और सरल भाषा में फसल, सिंचाई व कीट से जुड़े सवाल पूछें।'
        : 'Ask farming questions in Hindi or English via text or voice.',
    },
    {
      to: '/diagnosis',
      icon: Camera,
      title: t.nav.diagnosis,
      desc: hi
        ? 'फसल की फोटो और लक्षण भेजकर संभावित समस्या व सुरक्षित कदम जानें।'
        : 'Upload a crop photo and symptoms for cautious guidance.',
    },
    {
      to: '/recommendations',
      icon: Wheat,
      title: t.nav.recommendations,
      desc: hi
        ? 'आपके जिले, मिट्टी और सिंचाई के अनुसार 6-चरणीय खेती सलाह।'
        : 'Context-aware irrigation, sowing, and nutrient guidance.',
    },
    {
      to: '/weather',
      icon: CloudSun,
      title: t.nav.weather,
      desc: hi
        ? `${district} का लाइव मौसम, बारिश और 3 दिन का पूर्वानुमान।`
        : `Live weather, rainfall, and 3-day forecast for ${district}.`,
    },
    {
      to: '/markets',
      icon: IndianRupee,
      title: t.nav.markets,
      desc: hi
        ? 'मंडी भाव की जानकारी और फसल बेचने से पहले जांच सूची।'
        : 'Check mandi price availability by state, district, and crop.',
    },
    {
      to: '/schemes',
      icon: Landmark,
      title: t.nav.schemes,
      desc: hi
        ? 'बिहार DBT, पीएम-किसान और मृदा स्वास्थ्य कार्ड की आधिकारिक जानकारी।'
        : 'Verified Bihar DBT, PM-KISAN, and Soil Health Card portals.',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Hero + Quick Start Grid */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-stretch">
        <div className="lg:col-span-2 bg-white rounded-2xl border border-stone-200 p-6 sm:p-8 flex flex-col justify-between gap-5">
          <div className="space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-green-50 border border-green-200 text-green-800 text-xs font-bold">
              <Sprout className="w-4 h-4" />
              <span>{t.brand} • Market Intelligence</span>
            </div>

            <h1 className="text-2xl sm:text-4xl font-bold text-slate-900 leading-tight">
              {language === 'te'
                ? 'మండిసేతు — మీ పంటకు అసలైన నికర ఆదాయం తెలుసుకోండి'
                : hi
                  ? 'मंडीसेतु — बेचने से पहले अपनी फसल की असली शुद्ध कमाई जानें'
                  : 'MANDISETU — Know Your Real Net Return Before You Sell'}
            </h1>

            <p className="text-sm sm:text-base text-slate-600 leading-relaxed max-w-2xl">
              {language === 'te'
                ? 'మండి ధరలను పోల్చండి, రవాణా మరియు ఇతర ఖర్చుల తర్వాత నికర ఆదాయాన్ని లెక్కించండి, AI సలహాలు పొందండి మరియు ధృవీకరించబడిన కొనుగోలుదారులతో కనెక్ట్ అవ్వండి।'
                : hi
                  ? 'मंडी भाव की तुलना करें, परिवहन व खर्च के बाद शुद्ध प्राप्ति की गणना करें, Gemini AI सलाह पाएं और सत्यापित खरीदारों से जुड़ें।'
                  : 'Compare mandi prices, calculate deterministic net realization after transport and handling, get grounded Gemini AI insights, and connect with verified buyers.'}
            </p>
          </div>

          <div className="flex flex-wrap gap-3">
            <Link
              to="/compare"
              className="inline-flex items-center justify-center gap-2 px-5 h-12 rounded-xl bg-green-700 text-white font-bold text-sm hover:bg-green-800 transition-colors"
            >
              <span>{t.nav.compare}</span>
              <ArrowRight className="w-4 h-4" />
            </Link>

            <Link
              to="/dashboard"
              className="inline-flex items-center justify-center gap-2 px-5 h-12 rounded-xl border border-stone-300 bg-white text-slate-800 font-bold text-sm hover:bg-stone-50 transition-colors"
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>{hi ? 'किसान डैशबोर्ड खोलें' : 'Open Farmer Dashboard'}</span>
            </Link>
          </div>
        </div>

        {/* Quick Knowledge & Profile Panel */}
        <div className="bg-green-800 text-white rounded-2xl p-6 flex flex-col justify-between gap-4">
          <div className="space-y-2">
            <div className="text-xs font-bold uppercase tracking-wide text-green-200">
              {hi ? 'त्वरित मार्गदर्शिका' : 'Bihar Farming Hub'}
            </div>
            <h2 className="text-xl font-bold leading-snug">
              {hi ? 'सत्यापित कृषि ज्ञान केंद्र' : 'Verified Knowledge Centre'}
            </h2>
            <p className="text-sm text-green-100 leading-relaxed">
              {hi
                ? 'धान, गेहूं, मक्का, दलहन, सिंचाई और अनाज भंडारण के व्यावहारिक कदम ऑफ़लाइन भी पढ़ें।'
                : 'Browse verified Bihar guides on Paddy, Wheat, Maize, Pulses, Irrigation, and Storage—cached for offline access.'}
            </p>
          </div>

          <Link
            to="/knowledge"
            className="inline-flex items-center justify-center gap-2 px-4 h-11 rounded-xl bg-white text-green-900 font-bold text-sm hover:bg-green-50 transition-colors"
          >
            <BookOpen className="w-4 h-4" />
            <span>{t.nav.knowledge}</span>
          </Link>
        </div>
      </section>

      {/* Feature Cards Grid */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {features.map((card) => {
          const Icon = card.icon;
          return (
            <Link
              key={card.to}
              to={card.to}
              className="bg-white rounded-xl border border-stone-200 p-5 hover:border-green-500 hover:shadow-xs transition-all flex items-start gap-3.5"
            >
              <div className="w-11 h-11 rounded-xl bg-green-50 border border-green-200 text-green-700 flex items-center justify-center shrink-0">
                <Icon className="w-5 h-5" />
              </div>
              <div className="min-w-0">
                <h3 className="font-bold text-base text-slate-900">{card.title}</h3>
                <p className="text-sm text-slate-600 mt-1 leading-relaxed">{card.desc}</p>
              </div>
            </Link>
          );
        })}
      </section>
    </div>
  );
}
