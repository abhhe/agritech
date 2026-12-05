import { useEffect, useState } from 'react';
import { Mic, Plus, Send, Trash2, Volume2, Wrench } from 'lucide-react';
import { FormattedText } from '../components/FormattedText';
import { useApp } from '../context/useApp';
import { api, type ConversationSummary } from '../services/api';
import { getDraft, saveDraft } from '../services/db';

interface ChatMsg {
  role: 'user' | 'assistant';
  content: string;
  follow_up_questions?: string[];
  next_actions?: string[];
  is_fallback?: boolean;
  tools_used?: string[];
  sources?: string[];
}

export default function Assistant() {
  const { clientId, district, language, isOnline, voiceEnabled, t } = useApp();
  const hi = language !== 'en';

  const [conversationId, setConversationId] = useState<number | null>(null);
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [input, setInput] = useState('');
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [sending, setSending] = useState(false);
  const [listening, setListening] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [aiConfigured, setAiConfigured] = useState<boolean | null>(null);

  useEffect(() => {
    getDraft('assistant_draft').then((d) => {
      if (d) setInput(d);
    });
  }, []);

  useEffect(() => {
    saveDraft('assistant_draft', input).catch(() => undefined);
  }, [input]);

  useEffect(() => {
    if (!isOnline) return;
    api.getStatus().then((s) => setAiConfigured(s.gemini_ai_configured)).catch(() => undefined);
    api.getSuggestions(language).then((r) => setSuggestions(r.suggestions)).catch(() => undefined);
    api.listConversations(clientId).then(setConversations).catch(() => undefined);
  }, [clientId, language, isOnline]);

  const loadConversation = async (id: number) => {
    try {
      const detail = await api.getConversation(id);
      setConversationId(detail.id);
      setMessages(
        detail.messages.map((m) => ({
          role: m.role,
          content: m.content,
          is_fallback: m.is_fallback,
          tools_used: m.tools_used ? m.tools_used.split(',').filter(Boolean) : [],
        }))
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load conversation.');
    }
  };

  const sendMessage = async (textOverride?: string) => {
    const clean = (textOverride ?? input).trim();
    if (!clean || sending) return;
    setError(null);

    if (!isOnline) {
      setError(
        hi
          ? 'आप ऑफ़लाइन हैं। लाइव AI सहायक के लिए इंटरनेट जरूरी है।'
          : 'You are offline. Remote AI chat requires an internet connection.'
      );
      return;
    }

    const optimistic: ChatMsg[] = [...messages, { role: 'user', content: clean }];
    setMessages(optimistic);
    if (!textOverride) setInput('');
    setSending(true);

    try {
      const res = await api.sendChat({
        client_id: clientId,
        conversation_id: conversationId,
        message: clean,
        language,
        district,
      });
      setConversationId(res.conversation_id);
      setMessages([
        ...optimistic,
        {
          role: 'assistant',
          content: res.reply,
          follow_up_questions: res.follow_up_questions,
          next_actions: res.next_actions,
          is_fallback: res.is_fallback,
          tools_used: res.tools_used,
          sources: res.sources,
        },
      ]);
      api.listConversations(clientId).then(setConversations).catch(() => undefined);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Chat request failed.');
    } finally {
      setSending(false);
    }
  };

  const handleVoiceInput = () => {
    setError(null);
    if (!voiceEnabled) {
      setError(hi ? 'सेटिंग्स में वॉइस बंद है।' : 'Voice is disabled in Settings.');
      return;
    }
    const SpeechRec =
      (window as unknown as Record<string, unknown>).SpeechRecognition ||
      (window as unknown as Record<string, unknown>).webkitSpeechRecognition;

    if (!SpeechRec) {
      setError(
        hi
          ? 'इस ब्राउज़र में वॉइस इनपुट उपलब्ध नहीं है। कृपया टाइप करें।'
          : 'Voice input is not supported in this browser. Please type your question.'
      );
      return;
    }

    const recognition = new (SpeechRec as new () => {
      lang: string;
      interimResults: boolean;
      onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
      onerror: (e: { error?: string }) => void;
      onend: () => void;
      start: () => void;
    })();
    recognition.lang = language === 'en' ? 'en-IN' : 'hi-IN';
    recognition.interimResults = false;
    setListening(true);

    recognition.onresult = (e) => {
      const text = e.results[0]?.[0]?.transcript || '';
      if (text) setInput(text);
    };
    recognition.onerror = (e) => {
      setListening(false);
      setError(
        e?.error === 'not-allowed'
          ? 'Microphone permission denied. Please allow mic access.'
          : 'Voice capture failed. Please type your question.'
      );
    };
    recognition.onend = () => setListening(false);
    try {
      recognition.start();
    } catch {
      setListening(false);
    }
  };

  const speakText = async (text: string) => {
    if (!('speechSynthesis' in window)) {
      setError('Text-to-speech is not supported in this browser.');
      return;
    }
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = language === 'en' ? 'en-US' : 'hi-IN';
    window.speechSynthesis.speak(u);
  };

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{t.nav.assistant}</h1>
          <p className="text-sm text-slate-600 mt-0.5">
            {hi
              ? 'फसल, सिंचाई, रोग, मौसम और योजनाओं के बारे में सरल भाषा में पूछें।'
              : 'Ask practical farming questions in simple Hindi, English, or regional dialects.'}
          </p>
        </div>

        <div className="flex items-center gap-2 self-start">
          <button
            type="button"
            onClick={() => {
              setConversationId(null);
              setMessages([]);
              setError(null);
            }}
            className="inline-flex items-center gap-1.5 px-4 h-10 rounded-xl border border-stone-300 bg-white text-sm font-semibold hover:bg-stone-50 cursor-pointer"
          >
            <Plus className="w-4 h-4" />
            <span>{hi ? 'नई बातचीत' : 'New Chat'}</span>
          </button>

          <button
            type="button"
            onClick={async () => {
              if (conversationId !== null && isOnline) {
                await api.deleteConversation(conversationId).catch(() => undefined);
                setConversations((prev) => prev.filter((c) => c.id !== conversationId));
              }
              setConversationId(null);
              setMessages([]);
              setInput('');
              setError(null);
              saveDraft('assistant_draft', '').catch(() => undefined);
            }}
            className="inline-flex items-center gap-1.5 px-3.5 h-10 rounded-xl border border-red-200 bg-red-50 text-red-700 text-sm font-semibold hover:bg-red-100 cursor-pointer"
          >
            <Trash2 className="w-4 h-4" />
            <span>{hi ? 'साफ करें' : 'Clear'}</span>
          </button>
        </div>
      </div>

      {aiConfigured === false && (
        <div className="bg-amber-50 border border-amber-200 text-amber-900 rounded-xl px-4 py-2.5 text-xs sm:text-sm font-medium">
          {hi
            ? 'सूचना: GEMINI_API_KEY सेट नहीं है। अभी सत्यापित संदर्भ-आधारित फ़ॉलबैक उत्तर दिखाए जा रहे हैं।'
            : 'Notice: GEMINI_API_KEY is not configured. Using verified reference-grounded fallback responses.'}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        {/* Conversation History Sidebar */}
        <div className="bg-white rounded-2xl border border-stone-200 p-4 space-y-2 lg:col-span-1">
          <h2 className="text-xs font-bold uppercase text-slate-500">
            {hi ? 'पिछली बातचीत' : 'Past Conversations'}
          </h2>
          {conversations.length === 0 ? (
            <p className="text-xs text-slate-400">
              {hi ? 'कोई पिछली बातचीत नहीं' : 'No saved chats yet.'}
            </p>
          ) : (
            <div className="space-y-1.5 max-h-56 overflow-y-auto">
              {conversations.map((c) => (
                <button
                  key={c.id}
                  type="button"
                  onClick={() => loadConversation(c.id)}
                  className={`w-full text-left text-xs px-3 py-2 rounded-lg truncate cursor-pointer ${
                    conversationId === c.id
                      ? 'bg-green-50 text-green-900 font-semibold border border-green-200'
                      : 'hover:bg-stone-100 text-slate-700'
                  }`}
                >
                  {c.title}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Chat Area */}
        <div className="lg:col-span-3 space-y-3">
          {suggestions.length > 0 && messages.length === 0 && (
            <div className="bg-white rounded-2xl border border-stone-200 p-4">
              <div className="text-xs font-bold uppercase text-slate-500 mb-2">
                {hi ? 'सुझाए गए सवाल' : 'Suggested Questions'}
              </div>
              <div className="flex flex-wrap gap-2">
                {suggestions.map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => sendMessage(q)}
                    className="text-left text-xs sm:text-sm px-3 py-2 rounded-xl bg-green-50 hover:bg-green-100 text-green-900 border border-green-200 cursor-pointer"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="bg-white rounded-2xl border border-stone-200 p-4 min-h-[320px] max-h-[480px] overflow-y-auto space-y-3">
            {messages.length === 0 ? (
              <p className="text-center text-slate-400 text-sm py-16">
                {hi ? 'अपना सवाल नीचे लिखें या ऊपर से चुनें।' : 'Type your question below or pick a suggestion.'}
              </p>
            ) : (
              messages.map((m, idx) => (
                <div
                  key={idx}
                  className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[88%] rounded-2xl px-4 py-3 text-sm ${
                      m.role === 'user'
                        ? 'bg-green-700 text-white whitespace-pre-line'
                        : 'bg-stone-50 text-slate-900 border border-stone-200'
                    }`}
                  >
                    {m.role === 'assistant' ? (
                      <FormattedText text={m.content} />
                    ) : (
                      <p>{m.content}</p>
                    )}

                    {m.follow_up_questions && m.follow_up_questions.length > 0 && (
                      <div className="mt-2 pt-2 border-t border-stone-200 text-xs text-slate-700 space-y-1">
                        <strong>{hi ? 'कृपया स्पष्ट करें:' : 'To help better, please share:'}</strong>
                        <ul className="list-disc pl-4">
                          {m.follow_up_questions.map((fq) => (
                            <li key={fq}>{fq}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {m.role === 'assistant' && (
                      <div className="mt-2 pt-2 border-t border-stone-200 flex items-center justify-between gap-2 flex-wrap text-[11px]">
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <span className="font-semibold text-amber-800">
                            {m.is_fallback ? 'Reference Fallback' : 'Gemini AI'}
                          </span>
                          {m.tools_used && m.tools_used.length > 0 && (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-100 text-green-800 font-semibold">
                              <Wrench className="w-3 h-3" />
                              {m.tools_used.join(', ')}
                            </span>
                          )}
                        </div>
                        <button
                          type="button"
                          onClick={() => speakText(m.content)}
                          className="inline-flex items-center gap-1 text-green-800 font-semibold hover:underline cursor-pointer"
                        >
                          <Volume2 className="w-3.5 h-3.5" />
                          <span>{hi ? 'सुनें' : 'Listen'}</span>
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
            {sending && (
              <div className="flex justify-start">
                <div className="rounded-2xl px-4 py-3 text-sm bg-stone-100 text-slate-600 border border-stone-200">
                  {hi ? 'किसान साथी AI सोच रहा है...' : 'Kisan Saathi AI is thinking...'}
                </div>
              </div>
            )}
          </div>

          {error && (
            <div role="alert" aria-live="polite" className="bg-red-50 border border-red-200 text-red-800 rounded-xl px-4 py-2 text-sm">
              {error}
            </div>
          )}

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex items-center gap-2 bg-white p-2 rounded-2xl border border-stone-300"
          >
            <button
              type="button"
              onClick={handleVoiceInput}
              className={`h-11 px-3 rounded-xl flex items-center gap-1.5 text-xs font-semibold cursor-pointer ${
                listening ? 'bg-red-100 text-red-800' : 'bg-stone-100 text-slate-800 hover:bg-stone-200'
              }`}
              aria-label="Voice Input"
            >
              <Mic className="w-4 h-4" />
              <span className="hidden sm:inline">{listening ? '...' : hi ? 'बोलें' : 'Speak'}</span>
            </button>

            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={hi ? 'अपना खेती का सवाल लिखें...' : 'Type your farming question...'}
              className="flex-1 h-11 px-2 text-sm sm:text-base bg-transparent focus:outline-none"
            />

            <button
              type="submit"
              disabled={sending || !input.trim()}
              className="h-11 px-5 rounded-xl bg-green-700 text-white font-semibold text-sm flex items-center gap-1.5 hover:bg-green-800 disabled:opacity-50 cursor-pointer"
            >
              <Send className="w-4 h-4" />
              <span>{sending ? '...' : hi ? 'भेजें' : 'Send'}</span>
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
