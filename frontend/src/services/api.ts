function normalizeApiBase(raw?: string): string {
  const base = (raw || 'http://localhost:8000/api').trim().replace(/\/+$/, '');
  return base.endsWith('/api') ? base : `${base}/api`;
}

const API_BASE = normalizeApiBase(import.meta.env.VITE_API_BASE_URL);

export interface SystemStatus {
  app: string;
  database: string;
  gemini_ai_configured: boolean;
  gemini_model: string;
  weather_mode: string;
  market_mode: string;
  agmarknet_configured: boolean;
  voice_provider: string;
}

export interface AuthResponse {
  token: string;
  username: string;
  role?: string;
  client_id: string;
  name: string;
  district: string;
}

export interface ChatResponse {
  conversation_id: number;
  reply: string;
  follow_up_questions: string[];
  next_actions: string[];
  language: string;
  provider: string;
  is_fallback: boolean;
  sources: string[];
  tools_used: string[];
  notice: string | null;
}

export interface ConversationSummary {
  id: number;
  title: string;
  language: string;
  updated_at: string;
}

export interface ConversationDetail {
  id: number;
  title: string;
  language: string;
  messages: Array<{
    id: number;
    role: 'user' | 'assistant';
    content: string;
    language: string;
    is_fallback: boolean;
    tools_used: string;
    created_at: string;
  }>;
}

export interface DiagnosisResponse {
  crop: string;
  possible_problem: string;
  confidence_or_uncertainty: string;
  supporting_symptoms: string[];
  alternative_causes: string[];
  immediate_safe_actions: string[];
  prevention_recommendations: string[];
  expert_confirmation_needed: boolean;
  is_multimodal_ai: boolean;
  provider: string;
  disclaimer: string;
}

export interface DiagnosisHistoryItem {
  id: number;
  crop: string;
  growth_stage: string;
  symptoms: string;
  filename: string;
  possible_problem: string;
  uncertainty_note: string;
  expert_needed: boolean;
  is_fallback: boolean;
  created_at: string;
}

export interface RecommendationCard {
  category: string;
  title: string;
  what_to_do: string;
  why_it_matters: string;
  when_to_do: string;
  precautions: string;
  data_source: string;
  confidence_note: string;
}

export interface SmartRecommendationResponse {
  district: string;
  crop: string;
  agro_zone_note: string;
  recommendations: RecommendationCard[];
  ai_summary: string | null;
  is_ai_fallback: boolean;
}

export interface SavedRecommendationItem extends RecommendationCard {
  id: number;
  district: string;
  crop: string;
  season: string;
  created_at: string;
}

export interface WeatherResponse {
  available: boolean;
  location: string;
  temperature_c: number | null;
  humidity_pct: number | null;
  rainfall_mm: number | null;
  wind_kmh: number | null;
  condition: string | null;
  warnings: string[];
  forecast: Array<{
    date: string;
    day_label: string;
    temp_max_c: number;
    temp_min_c: number;
    rain_mm: number;
    condition: string;
  }>;
  source: string;
  last_updated: string;
  error_message: string | null;
}

export interface MarketPriceItem {
  state: string;
  district: string;
  market_name: string;
  commodity: string;
  commodity_hi: string;
  variety?: string;
  grade?: string;
  min_price: number;
  max_price: number;
  modal_price: number;
  unit: string;
  price_date: string;
  source: string;
  is_sample: boolean;
}

export interface MarketPricesResponse {
  available: boolean;
  is_sample: boolean;
  items: MarketPriceItem[];
  source: string;
  error_message: string | null;
}

export interface SchemeItem {
  id: string;
  name: string;
  name_hi: string;
  category: string;
  description: string;
  description_hi: string;
  eligibility: string;
  eligibility_hi: string;
  benefits: string;
  benefits_hi: string;
  required_documents: string[];
  application_steps: string[];
  application_steps_hi: string[];
  official_website: string;
  last_verified: string;
}

export interface KnowledgeArticle {
  id: string;
  category: string;
  title: string;
  title_hi: string;
  summary: string;
  summary_hi: string;
  steps: string[];
  steps_hi: string[];
  bihar_note: string;
  bihar_note_hi: string;
  related_topics: string[];
  source: string;
  is_verified_guidance: boolean;
}

function getAuthHeaders(): Record<string, string> {
  const token = localStorage.getItem('kisan_auth_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const headers = {
    ...getAuthHeaders(),
    ...(options?.headers as Record<string, string> | undefined),
  };
  const timeoutSignal =
    typeof AbortSignal !== 'undefined' && 'timeout' in AbortSignal
      ? AbortSignal.timeout(25000)
      : undefined;
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    signal: options?.signal ?? timeoutSignal,
  });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = await res.json();
      detail = err.detail || detail;
    } catch {
      // ignore
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getStatus: () => request<SystemStatus>('/status'),
  register: (payload: {
    username: string;
    password: string;
    role?: string;
    name: string;
    state?: string;
    district: string;
    village: string;
    preferred_language: string;
  }) =>
    request<AuthResponse>('/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  login: (payload: { username: string; password: string }) =>
    request<AuthResponse>('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  logout: () => request('/auth/logout', { method: 'POST' }),
  getProfile: (clientId: string) =>
    request(`/farmer/profile?client_id=${encodeURIComponent(clientId)}`),
  upsertProfile: (payload: Record<string, unknown>) =>
    request('/farmer/profile', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  updatePreferences: (payload: {
    client_id: string;
    language: string;
    offline_sync_enabled: boolean;
    voice_enabled: boolean;
  }) =>
    request('/farmer/preferences', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getSuggestions: (language: string) =>
    request<{ language: string; suggestions: string[] }>(
      `/assistant/suggestions?language=${encodeURIComponent(language)}`
    ),
  sendChat: (payload: {
    client_id: string;
    conversation_id?: number | null;
    message: string;
    language: string;
    district: string;
    crop?: string;
  }) =>
    request<ChatResponse>('/assistant/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  listConversations: (clientId: string) =>
    request<ConversationSummary[]>(
      `/assistant/conversations?client_id=${encodeURIComponent(clientId)}`
    ),
  getConversation: (id: number) =>
    request<ConversationDetail>(`/assistant/conversations/${id}`),
  deleteConversation: (id: number) =>
    request(`/assistant/conversations/${id}`, { method: 'DELETE' }),
  synthesizeSpeech: (text: string, language: string) =>
    request<{
      provider: string;
      use_browser_fallback: boolean;
      audio_base64: string | null;
      mime_type: string;
    }>('/assistant/voice/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language }),
    }),
  analyzeDiagnosis: (payload: {
    crop: string;
    symptoms: string;
    growthStage: string;
    clientId: string;
    file: File;
  }) => {
    const form = new FormData();
    form.append('crop', payload.crop);
    form.append('symptoms', payload.symptoms);
    form.append('growth_stage', payload.growthStage);
    form.append('client_id', payload.clientId);
    form.append('image', payload.file);
    return request<DiagnosisResponse>('/diagnosis/analyze', {
      method: 'POST',
      body: form,
    });
  },
  getDiagnosisHistory: (clientId: string) =>
    request<DiagnosisHistoryItem[]>(
      `/diagnosis/history?client_id=${encodeURIComponent(clientId)}`
    ),
  generateRecommendations: (payload: Record<string, unknown>) =>
    request<SmartRecommendationResponse>('/recommendations/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  listSavedRecommendations: (clientId: string) =>
    request<SavedRecommendationItem[]>(
      `/recommendations?client_id=${encodeURIComponent(clientId)}`
    ),
  saveRecommendation: (payload: Record<string, unknown>) =>
    request<SavedRecommendationItem>('/recommendations/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  deleteRecommendation: (id: number) =>
    request(`/recommendations/${id}`, { method: 'DELETE' }),
  getWeather: (district: string) =>
    request<WeatherResponse>(`/weather?district=${encodeURIComponent(district)}`),
  getMarketPrices: (params: {
    state: string;
    district: string;
    market: string;
    crop: string;
    grade?: string;
    include_sample: boolean;
  }) =>
    request<MarketPricesResponse>(
      `/markets/prices?state=${encodeURIComponent(params.state)}&district=${encodeURIComponent(
        params.district
      )}&market=${encodeURIComponent(params.market)}&crop=${encodeURIComponent(
        params.crop
      )}&grade=${encodeURIComponent(params.grade || 'All')}&include_sample=${params.include_sample}`
    ),
  compareMarkets: (payload: Record<string, unknown>) =>
    request<{
      comparison_id: number | null;
      commodity: string;
      grade: string;
      quantity_qtl: number;
      origin_district: string;
      available: boolean;
      contains_sample_data: boolean;
      ranked_options: Array<{
        rank: number;
        option_type: string;
        market_name: string;
        district: string;
        commodity: string;
        grade: string;
        unit: string;
        price_date: string;
        source: string;
        is_sample: boolean;
        is_verified_buyer: boolean;
        delta_vs_best: number;
        calculation: {
          modal_price_per_qtl: number;
          quantity_qtl: number;
          gross_value: number;
          transport_cost: number;
          handling_cost: number;
          market_charges: number;
          other_expenses: number;
          total_expenses: number;
          net_realization: number;
          net_per_quintal: number;
          cost_per_quintal: number;
          transport_source: string;
          disclaimer: string;
        };
      }>;
      best_option: unknown;
      highest_headline_option: unknown;
      headline_vs_net_note: string | null;
      notice: string | null;
    }>('/markets/compare', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getAiMarketAdvice: (payload: Record<string, unknown>) =>
    request<{
      advice: string;
      provider: string;
      is_fallback: boolean;
      sources: string[];
      disclaimer: string;
    }>('/markets/ai-advice', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getFarmerDashboard: (clientId: string) =>
    request<{
      produce_count: number;
      open_requests: number;
      pending_offers: number;
      active_orders: number;
    }>(`/farmer/dashboard?client_id=${encodeURIComponent(clientId)}`),
  createProduce: (payload: Record<string, unknown>) =>
    request<Record<string, unknown>>('/produce', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  listProduce: (mineOnly = true) =>
    request<Array<Record<string, unknown>>>(`/produce?mine_only=${mineOnly}`),
  upsertBuyerProfile: (payload: Record<string, unknown>) =>
    request<Record<string, unknown>>('/buyers/profile', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getMyBuyerProfile: () =>
    request<Record<string, unknown> | null>('/buyers/profile/me'),
  listBuyerDemands: (verifiedOnly = false) =>
    request<Array<Record<string, unknown>>>(`/buyers/demands?verified_only=${verifiedOnly}`),
  createBuyerDemand: (payload: Record<string, unknown>) =>
    request<Record<string, unknown>>('/buyers/demands', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  createSellingRequest: (payload: Record<string, unknown>) =>
    request<Record<string, unknown>>('/orders/requests', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  listSellingRequests: (mineOnly = false) =>
    request<Array<Record<string, unknown>>>(`/orders/requests?mine_only=${mineOnly}`),
  submitBuyerOffer: (requestId: number, payload: Record<string, unknown>) =>
    request<Record<string, unknown>>(`/orders/requests/${requestId}/offers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  listOffersForRequest: (requestId: number) =>
    request<Array<Record<string, unknown>>>(`/orders/requests/${requestId}/offers`),
  acceptOffer: (offerId: number) =>
    request<Record<string, unknown>>(`/orders/offers/${offerId}/accept`, { method: 'POST' }),
  rejectOffer: (offerId: number) =>
    request<Record<string, unknown>>(`/orders/offers/${offerId}/reject`, { method: 'POST' }),
  listOrders: () => request<Array<Record<string, unknown>>>('/orders'),
  updateOrderDelivery: (orderId: number, payload: Record<string, unknown>) =>
    request<Record<string, unknown>>(`/orders/${orderId}/delivery`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  updateOrderPayment: (orderId: number, payload: Record<string, unknown>) =>
    request<Record<string, unknown>>(`/orders/${orderId}/payment`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  listBuyerVerifications: (status = 'pending') =>
    request<Array<Record<string, unknown>>>(`/admin/verifications?status=${encodeURIComponent(status)}`),
  verifyBuyer: (buyerId: number, payload: { status: 'verified' | 'rejected'; notes: string }) =>
    request<Record<string, unknown>>(`/admin/buyers/${buyerId}/verify`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getAdminMonitoring: () => request<Record<string, unknown>>('/admin/monitoring'),
  getMarketSellingGuidance: (payload: {
    district: string;
    crop: string;
    language: string;
  }) =>
    request<{
      guidance: string;
      provider: string;
      is_fallback: boolean;
      notice: string | null;
    }>('/markets/selling-guidance', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getSchemes: (category = 'All', q = '') =>
    request<{ items: SchemeItem[]; notice: string }>(
      `/schemes?category=${encodeURIComponent(category)}&q=${encodeURIComponent(q)}`
    ),
  getKnowledge: (category = 'All', q = '') =>
    request<{ items: KnowledgeArticle[]; categories: string[] }>(
      `/knowledge?category=${encodeURIComponent(category)}&q=${encodeURIComponent(q)}`
    ),
  saveArticle: (payload: {
    client_id: string;
    article_id: string;
    title: string;
    category: string;
  }) =>
    request('/knowledge/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
};
