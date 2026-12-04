import { useEffect, useState } from "react";
import HealthChat from "../components/HealthChat";
import { Badge, Banner, Card, Empty, Field, Spinner, useAsync } from "../components/ui";
import api from "../lib/api";
import { useI18n } from "../lib/i18n";

/* Remedies: type or pick a health problem and get safe home-care steps with
   how to use each one. Serious problems get "see a doctor" only. Traditional
   plant records are shown as history, never with doses or preparation. */

const QUICK = [
  { key: "fever", label: "Fever" },
  { key: "bronchial_cough", label: "Cough" },
  { key: "headache_migraine", label: "Headache" },
  { key: "diarrhoea_dysentery", label: "Loose motions" },
  { key: "aches", label: "Body aches" },
  { key: "toothache", label: "Toothache" },
  { key: "ulcers_wounds", label: "Cuts & wounds" },
  { key: "skin_eruptions_infections", label: "Skin rash" },
];

const CHIP_TONE: Record<string, string> = {
  supported: "badge-green",
  partly_supported: "badge-amber",
  not_supported: "badge-red",
  not_yet_tested: "badge-gray",
  unsafe_or_risky: "badge-red",
  seek_care: "badge-clay",
};

function SourceLink({ citation, url }: { citation: string; url?: string | null }) {
  if (url) {
    return (
      <a href={url} target="_blank" rel="noreferrer noopener">
        {citation}
      </a>
    );
  }
  return <>{citation}</>;
}

function CareBlock({ care }: { care: any }) {
  const { t } = useI18n();
  if (!care) return null;
  if (care.kind === "doctor_only") {
    return (
      <div className="rm-doctor">
        <div className="rm-doctor-icon" aria-hidden="true">✚</div>
        <div>
          <strong>{t("See a doctor for this problem")}</strong>
          <p className="small" style={{ margin: "4px 0 0" }}>{care.message}</p>
        </div>
      </div>
    );
  }
  return (
    <div className="stack" style={{ gap: 16 }}>
      <div>
        <h3 className="fl-group-title">{t("What to do at home")}</h3>
        <ol className="rm-steps">
          {care.steps.map((s: string, i: number) => (
            <li key={i}>
              <span className="rm-step-n">{i + 1}</span>
              <span>{s}</span>
            </li>
          ))}
        </ol>
      </div>

      {care.remedies.length > 0 && (
        <div>
          <h3 className="fl-group-title">{t("Home remedies and how to use them")}</h3>
          <div className="rm-remedies">
            {care.remedies.map((r: any, i: number) => (
              <div key={i} className="rm-remedy">
                <div className="rm-remedy-name">{r.name}</div>
                <div className="small">
                  <span className="rm-how">{t("How to use")}:</span> {r.how}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {care.doctor_if && (
        <div className="fl-redflags">
          <strong>{t("See a doctor if")}</strong>
          <p className="small" style={{ margin: "4px 0 0" }}>{care.doctor_if}</p>
        </div>
      )}
      {care.authority && <div className="tiny muted">{t("Based on")}: {care.authority}</div>}
    </div>
  );
}

function PlantRecords({ section }: { section: any }) {
  const { t } = useI18n();
  if (section.records_only_hidden) return null;
  const items = [...section.described, ...section.other];
  if (items.length === 0 && !section.hidden_count) return null;
  return (
    <details className="fl-details">
      <summary>
        {t("Traditional plant records")} ({items.length}) · {t("history only, not instructions")}
      </summary>
      <div className="stack" style={{ gap: 10, marginTop: 10 }}>
        <div className="tiny muted">
          {t(
            "These plants were recorded in old books and folk sources for this problem. They are not tested, and no amounts or preparation are given. Do not use them instead of the steps above or a doctor's advice.",
          )}
        </div>
        {items.map((item: any) => (
          <div key={item.id} className="fl-record">
            {item.override && item.safety_warning && (
              <Banner kind="error">
                <strong>{t("Safety warning")}:</strong> {item.safety_warning}
              </Banner>
            )}
            <div className="fl-record-title">{item.title}</div>
            {item.subtitle && <div className="tiny muted">{item.subtitle}</div>}
            {item.chips?.length > 0 && (
              <div className="row" style={{ gap: 6 }}>
                {item.chips.map((c: any, i: number) => (
                  <Badge key={i} tone={CHIP_TONE[c.tone] ?? "badge-gray"}>
                    {c.label}
                  </Badge>
                ))}
              </div>
            )}
            {item.partly_supported_note && <div className="tiny muted">{item.partly_supported_note}</div>}
            <div className="small">
              {t("Part used")}: {item.part} · {t("Recorded for")}: {item.recorded_for}
            </div>
            {item.evidence_note && (
              <div className="small">
                <strong>{t("Evidence note")}:</strong> {item.evidence_note}
              </div>
            )}
            {item.source_line && <div className="tiny muted">{t("Source")}: {item.source_line}</div>}
            {item.sources?.length > 0 && (
              <div className="tiny muted">
                {t("Sources")}:{" "}
                {item.sources.map((s: any, i: number) => (
                  <span key={i}>
                    {i > 0 && "; "}
                    <SourceLink citation={s.citation} url={s.url} />
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
        {section.hidden_count > 0 && (
          <div className="tiny muted">
            {section.hidden_count === 1
              ? t("1 record is hidden because the plant is documented as hazardous or could not be identified.")
              : t("{n} records are hidden because the plant is documented as hazardous or could not be identified.", {
                  n: section.hidden_count,
                })}
          </div>
        )}
      </div>
    </details>
  );
}

function ProblemResult({ section }: { section: any }) {
  const { t } = useI18n();
  return (
    <Card>
      <div className="stack" style={{ gap: 16 }}>
        {section.high_risk_banner && (
          <Banner kind="error">
            <strong>{section.high_risk_banner}</strong>
          </Banner>
        )}
        <h2 className="fl-problem-title">{section.label}</h2>

        {section.red_flags.length > 0 && (
          <div className="fl-redflags">
            <strong>{t("Get medical help now if")}</strong>
            <ul>
              {section.red_flags.map((f: string, i: number) => (
                <li key={i}>{f}</li>
              ))}
            </ul>
          </div>
        )}

        <CareBlock care={section.care} />
        <PlantRecords section={section} />
      </div>
    </Card>
  );
}

export default function Remedies() {
  const { t } = useI18n();
  const [tab, setTab] = useState<"remedies" | "assistant">("remedies");
  const meta = useAsync(() => api.folklensProblems(), []);
  const [query, setQuery] = useState("");
  const [submitted, setSubmitted] = useState("");
  const [problem, setProblem] = useState("");

  // Search as you type, after a short pause.
  useEffect(() => {
    const id = setTimeout(() => setSubmitted(query.trim()), 350);
    return () => clearTimeout(id);
  }, [query]);

  const results = useAsync(
    () => api.folklensRemedySearch({ q: submitted, problem, region: "All" }),
    [submitted, problem],
  );
  const res = results.data;

  const pick = (key: string) => {
    setQuery("");
    setSubmitted("");
    setProblem(key);
  };

  return (
    <div className="stack" style={{ gap: 20 }}>
      <section className="hero hero-v2 fl-hero">
        <div className="hero-ghost" aria-hidden="true">
          remedies
        </div>
        <div className="hero-grid">
          <div>
            <span className="eyebrow">{t("Remedies")} · {t("home care")}</span>
            <h1>
              {t("Feeling unwell?")} <span>{t("Start here.")}</span>
            </h1>
            <p>
              {t(
                "Type or choose a problem to see simple home-care steps and how to use each remedy, with clear signs for when to see a doctor.",
              )}
            </p>
          </div>
        </div>
      </section>

      <div className="tabs" role="tablist" aria-label={t("Remedies")}>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "remedies"}
          className={`tab ${tab === "remedies" ? "active" : ""}`}
          onClick={() => setTab("remedies")}
        >
          {t("Home remedies")}
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "assistant"}
          className={`tab ${tab === "assistant" ? "active" : ""}`}
          onClick={() => setTab("assistant")}
        >
          🩺 {t("Health assistant")}
        </button>
      </div>

      {tab === "assistant" ? (
        <Card>
          <HealthChat />
        </Card>
      ) : (
      <>
      <Banner kind="warn">
        <strong>{t("Not a substitute for a doctor.")}</strong>{" "}
        {t("For anything serious, or if you are unsure, visit your nearest health centre. In an emergency call 108.")}
      </Banner>

      <Card>
        <div className="fl-filters">
          <Field label={t("Type your problem")}>
            <input
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                if (e.target.value) setProblem("");
              }}
              placeholder={t("e.g. fever, cough, headache, loose motions…")}
            />
          </Field>
          <Field label={t("Or choose from the list")}>
            <select
              value={problem}
              onChange={(e) => {
                setQuery("");
                setSubmitted("");
                setProblem(e.target.value);
              }}
            >
              <option value="">{t("(select a problem)")}</option>
              {(meta.data?.problems ?? []).map((p: any) => (
                <option key={p.key} value={p.key}>
                  {p.label}
                </option>
              ))}
            </select>
          </Field>
        </div>
        <div className="rm-quick">
          {QUICK.map((q) => (
            <button
              key={q.key}
              type="button"
              className={`rm-chip ${problem === q.key && !submitted ? "active" : ""}`}
              onClick={() => pick(q.key)}
            >
              {t(q.label)}
            </button>
          ))}
        </div>
      </Card>

      {results.loading && !res && <Spinner label={t("Looking up remedies…")} />}
      {results.error && <Banner kind="error">{results.error}</Banner>}
      {res && (
        <div className="stack" style={{ gap: 14 }}>
          {res.prompt && (
            <Card>
              <Empty title={t("What is troubling you?")}>
                {t("Type a problem above or tap one of the common problems.")}
              </Empty>
            </Card>
          )}
          {res.warning && (
            <Banner kind="warn">
              <strong>{t("We don't have advice for this problem yet. Please see a doctor.")}</strong>
              {res.available_problems && (
                <div className="tiny" style={{ marginTop: 6 }}>
                  {t("Problems we cover")}: {res.available_problems.join(", ")}
                </div>
              )}
            </Banner>
          )}
          {res.info && (
            <Banner kind="info">
              {t("Showing results for")} <strong>{res.sections.map((s: any) => s.label).join(", ")}</strong>
            </Banner>
          )}
          {res.sections.map((s: any) => (
            <ProblemResult key={s.problem} section={s} />
          ))}
        </div>
      )}
      </>
      )}
    </div>
  );
}
