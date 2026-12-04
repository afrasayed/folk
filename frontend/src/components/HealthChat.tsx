import { useEffect, useRef, useState } from "react";
import api from "../lib/api";
import { useI18n } from "../lib/i18n";

/* Human-health assistant (Remedies page). Separate from the folk-sign chat:
   own endpoint, own session id, no shared message history. The server keeps
   only the extracted details, in memory, for 30 minutes. */

type PlantCard = {
  id: string;
  name: string;
  english_name: string;
  local_names: string[];
  botanical: string;
  parts: string[];
  uses: string[];
  matched_uses: string[];
  source: string;
  cautions: { key: string; label: string }[];
  caution_note: string;
  line: string;
  reason: string;
};

type OtcCard = {
  id: string;
  name: string;
  note: string;
  label: string;
  pharmacist: string;
  pharmacist_first: string;
};

type Ending = { title: string; lines: string[]; warning: string; when_doctor: string; footer: string };

type Details = { medicines: string | null; allergies: string | null; for: string | null };

type Action = "edit_medicines" | "edit_allergies";

type Reply = {
  stage: string;
  reply: string;
  question: { key: string; text: string; options: string[] } | null;
  quick_replies: string[];
  plants: PlantCard[];
  notes: string[];
  emergency: { kind: string; numbers: string[] } | null;
  follow_up?: string;
  otc: OtcCard[];
  excluded: string[];
  ending: Ending | null;
  details: Details | null;
};

type Turn = { role: "user" } & { text: string } | ({ role: "assistant" } & Reply);

const LANGS = ["en", "hi", "kn"];

const OPENING: Record<string, string> = {
  en: "Namaste. What is bothering you, and who is it for: you, a child, or an elder?",
  hi: "नमस्ते। क्या तकलीफ़ है, और यह किसके लिए है: आपके, किसी बच्चे के, या किसी बुज़ुर्ग के लिए?",
  kn: "ನಮಸ್ಕಾರ. ಏನು ತೊಂದರೆ ಇದೆ, ಮತ್ತು ಇದು ಯಾರಿಗಾಗಿ: ನಿಮಗೆ, ಮಗುವಿಗೆ, ಅಥವಾ ಹಿರಿಯರಿಗೆ?",
};
const FOOTER: Record<string, string> = {
  en: "Traditional knowledge, for information only. Not medical advice. In an emergency call 108 or 112.",
  hi: "पारंपरिक ज्ञान, केवल जानकारी के लिए। यह चिकित्सा सलाह नहीं है। आपातकाल में 108 या 112 पर कॉल करें।",
  kn: "ಸಾಂಪ್ರದಾಯಿಕ ಜ್ಞಾನ, ಮಾಹಿತಿಗಾಗಿ ಮಾತ್ರ. ಇದು ವೈದ್ಯಕೀಯ ಸಲಹೆಯಲ್ಲ. ತುರ್ತು ಸಂದರ್ಭದಲ್ಲಿ 108 ಅಥವಾ 112 ಗೆ ಕರೆ ಮಾಡಿ.",
};
const START_OVER = ["Start over", "फिर से शुरू करें", "ಮತ್ತೆ ಪ್ರಾರಂಭಿಸಿ"];

function newSessionId(): string {
  const c: any = typeof crypto !== "undefined" ? crypto : null;
  if (c?.randomUUID) return c.randomUUID();
  return `s-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`;
}

function PlantView({ plant }: { plant: PlantCard }) {
  const { t } = useI18n();
  return (
    <div className="sign-card hc-plant">
      <div className="sign-head">
        <b>{plant.name}</b>
        {plant.botanical && <i className="tiny muted">{plant.botanical}</i>}
      </div>
      {plant.cautions.length > 0 && (
        <div className="row" style={{ gap: 6, flexWrap: "wrap" }}>
          {plant.cautions.map((c) => (
            <span key={c.key} className={`badge ${c.key === "endangered" ? "badge-amber" : "badge-red"}`}>
              ⚠ {c.label}
            </span>
          ))}
        </div>
      )}
      <p className="small">{plant.line}</p>
      <dl className="hc-facts small">
        {plant.local_names.length > 0 && (
          <>
            <dt>{t("Local names")}</dt>
            <dd>{plant.local_names.join(", ")}</dd>
          </>
        )}
        {plant.english_name && (
          <>
            <dt>{t("English name")}</dt>
            <dd>{plant.english_name}</dd>
          </>
        )}
        {plant.botanical && (
          <>
            <dt>{t("Botanical name")}</dt>
            <dd>
              <i>{plant.botanical}</i>
            </dd>
          </>
        )}
        {plant.parts.length > 0 && (
          <>
            <dt>{t("Part used")}</dt>
            <dd>{plant.parts.join(", ")}</dd>
          </>
        )}
        {plant.uses.length > 0 && (
          <>
            <dt>{t("Traditionally used for")}</dt>
            <dd>{plant.uses.join("; ")}</dd>
          </>
        )}
        <dt>{t("Source")}</dt>
        <dd>{plant.source}</dd>
      </dl>
      {plant.caution_note && <p className="tiny hc-caution">⚠ {plant.caution_note}</p>}
    </div>
  );
}

function OtcView({ item }: { item: OtcCard }) {
  return (
    <div className="sign-card hc-otc">
      <div className="tiny muted hc-otc-label">💊 {item.label}</div>
      <b>{item.name}</b>
      {item.note && <p className="small">{item.note}</p>}
      {item.pharmacist_first && <p className="small hc-caution">⚠ {item.pharmacist_first}</p>}
      <p className="tiny muted">{item.pharmacist}</p>
    </div>
  );
}

function EndingView({ ending }: { ending: Ending }) {
  return (
    <div className="hc-ending small">
      <b>{ending.title}</b>
      <ul>
        {ending.lines.map((l, k) => (
          <li key={k}>{l}</li>
        ))}
      </ul>
      <p className="hc-caution">⚠ {ending.warning}</p>
      <p>{ending.when_doctor}</p>
      <p className="tiny muted">{ending.footer}</p>
    </div>
  );
}

export default function HealthChat() {
  const { t, lang } = useI18n() as any;
  const language: string = LANGS.includes(lang) ? lang : "en";
  const [sessionId, setSessionId] = useState(newSessionId);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (turns.length) endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [turns, busy]);

  const startOver = async () => {
    const old = sessionId;
    setTurns([]);
    setInput("");
    setError(null);
    setSessionId(newSessionId());
    try {
      await api.healthChatReset({ session_id: old, language });
    } catch {
      /* the old session also expires by itself after 30 minutes */
    }
  };

  const ask = async (text: string, action?: Action) => {
    setError(null);
    setBusy(true);
    try {
      const res: Reply = await api.healthChat({ session_id: sessionId, message: text, language, action });
      setTurns((prev) => [
        ...prev,
        {
          role: "assistant",
          stage: res.stage,
          reply: res.reply,
          question: res.question ?? null,
          quick_replies: res.quick_replies ?? [],
          plants: res.plants ?? [],
          notes: res.notes ?? [],
          emergency: res.emergency ?? null,
          follow_up: res.follow_up ?? "",
          otc: res.otc ?? [],
          excluded: res.excluded ?? [],
          ending: res.ending ?? null,
          details: res.details ?? null,
        },
      ]);
    } catch (err: any) {
      setError(err?.detail || t("The health assistant could not answer. Try again."));
    } finally {
      setBusy(false);
    }
  };

  const send = async (raw: string) => {
    const text = raw.trim();
    if (!text || busy) return;
    if (START_OVER.includes(text)) {
      void startOver();
      return;
    }
    setTurns((prev) => [...prev, { role: "user", text }]);
    setInput("");
    await ask(text);
  };

  /* "Change" on a details chip: the server asks that question again and
     re-runs every filter once it is answered. */
  const change = (action: Action) => {
    if (busy) return;
    void ask("", action);
  };

  const last = [...turns].reverse().find((x) => x.role === "assistant") as (Reply & { role: "assistant" }) | undefined;
  const withDetails = [...turns]
    .reverse()
    .find((x): x is Reply & { role: "assistant" } => x.role === "assistant" && !!x.details && !x.emergency);
  const details: Details | undefined = withDetails?.details ?? undefined;

  return (
    <div className="chat hc">
      <div className="row-between hc-head">
        <div>
          <b>🩺 {t("Health assistant")}</b>
          <div className="tiny muted">{t("For people's health only. Separate from the folk-sign chat.")}</div>
        </div>
        <button type="button" className="btn btn-ghost" onClick={() => void startOver()} disabled={busy}>
          ↺ {t("Start over")}
        </button>
      </div>

      <div className="chat-list" aria-live="polite">
        <div className="chat-msg assistant">
          <div className="chat-bubble">{OPENING[language]}</div>
        </div>
        {turns.map((turn, i) =>
          turn.role === "user" ? (
            <div key={i} className="chat-msg user">
              <div className="chat-bubble">{turn.text}</div>
            </div>
          ) : (
            <div key={i} className="chat-msg assistant">
              {turn.emergency ? (
                <div className="banner banner-error hc-emergency" role="alert">
                  <strong>{turn.reply}</strong>
                  <div className="row" style={{ gap: 8, marginTop: 8, flexWrap: "wrap" }}>
                    {turn.emergency.numbers.map((n) => (
                      <a key={n} className="btn btn-danger" href={`tel:${n}`}>
                        📞 {n}
                      </a>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="chat-bubble">{turn.reply}</div>
              )}
              {turn.excluded.length > 0 && (
                <ul className="hc-notes hc-excluded small">
                  {turn.excluded.map((n, k) => (
                    <li key={k}>{n}</li>
                  ))}
                </ul>
              )}
              {turn.plants.map((p) => (
                <PlantView key={p.id} plant={p} />
              ))}
              {turn.otc.map((o) => (
                <OtcView key={o.id} item={o} />
              ))}
              {turn.notes.length > 0 && (
                <ul className="hc-notes small">
                  {turn.notes.map((n, k) => (
                    <li key={k}>{n}</li>
                  ))}
                </ul>
              )}
              {turn.ending && <EndingView ending={turn.ending} />}
              {turn.follow_up && <div className="chat-bubble chat-followup">{turn.follow_up}</div>}
            </div>
          ),
        )}
        {busy && (
          <div className="chat-msg assistant">
            <div className="chat-bubble">
              <span className="chat-typing" aria-hidden="true">
                <span />
                <span />
                <span />
              </span>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {details && (details.medicines || details.allergies) && (
        <div className="hc-details row" aria-label={t("What I took into account")}>
          {details.medicines && (
            <span className="rm-chip hc-detail">
              {details.medicines}
              <button type="button" className="btn-link tiny" disabled={busy} onClick={() => change("edit_medicines")}>
                {t("Change")}
              </button>
            </span>
          )}
          {details.allergies && (
            <span className="rm-chip hc-detail">
              {details.allergies}
              <button type="button" className="btn-link tiny" disabled={busy} onClick={() => change("edit_allergies")}>
                {t("Change")}
              </button>
            </span>
          )}
          {details.for && <span className="rm-chip hc-detail">{details.for}</span>}
        </div>
      )}

      {last && last.quick_replies.length > 0 && (
        <div className="chat-related">
          {last.quick_replies.map((q) => (
            <button key={q} type="button" className="rm-chip" disabled={busy} onClick={() => void send(q)}>
              {q}
            </button>
          ))}
        </div>
      )}

      {error && (
        <div className="banner banner-error small" role="alert">
          {error}
        </div>
      )}

      <form
        className="chat-input"
        onSubmit={(e) => {
          e.preventDefault();
          void send(input);
        }}
      >
        <input
          className="input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={t("Describe the problem, or answer the question…")}
          aria-label={t("Message")}
          maxLength={1000}
        />
        <button type="submit" className="btn btn-lime" disabled={busy || !input.trim()}>
          {t("Send")}
        </button>
      </form>
      <div className="hc-footer small" role="note">
        {FOOTER[language]}
      </div>
    </div>
  );
}
