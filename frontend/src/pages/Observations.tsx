import { useState } from "react";
import { Link } from "react-router-dom";
import {
  Badge,
  Banner,
  Card,
  Empty,
  Spinner,
  Stat,
  useAsync,
  useToast,
} from "../components/ui";
import AdvisoryCard from "../components/AdvisoryCard";
import OccurrenceChoice from "../components/OccurrenceChoice";
import api from "../lib/api";
import { fmtDateShort, fmtDateTime, num } from "../lib/format";
import { statusLabel, statusTone, useI18n } from "../lib/i18n";
import { useStore } from "../lib/store";

export default function Observations() {
  const { farmer } = useStore();
  const { t, lang } = useI18n();
  const toast = useToast();
  const [tab, setTab] = useState("all");
  const [busy, setBusy] = useState<string | null>(null);
  const [solutions, setSolutions] = useState<Record<string, any>>({});
  const [solutionErrors, setSolutionErrors] = useState<Record<string, string>>({});
  const [solutionBusy, setSolutionBusy] = useState<string | null>(null);
  const [reporting, setReporting] = useState<string | null>(null);

  const data = useAsync(() => api.observations(farmer.id, true), [farmer.id]);
  const rows = data.data?.observations ?? [];
  const summary = data.data?.summary;

  const filtered = rows.filter((obs: any) => {
    if (tab === "mine") return obs.source_kind === "farmer";
    if (tab === "demo") return obs.source_kind === "demo_historical";
    if (tab === "pending") return obs.evaluation_status === "pending";
    return true;
  });

  const loadDemo = async () => {
    setBusy("demo");
    try {
      const res = await api.loadDemo(farmer.id, false);
      if (res.result.status === "exists") {
        toast("The demo historical set is already loaded.");
      } else {
        toast(`${res.result.created} labelled demo observations created and evaluated.`);
      }
      await data.reload();
    } catch (err: any) {
      toast(err?.detail || "Could not load the demo set", "error");
    } finally {
      setBusy(null);
    }
  };

  const evaluateNow = async (id: string) => {
    setBusy(id);
    try {
      await api.evaluateObservation(id);
      toast("Evaluation re-run with the latest weather data.");
      await data.reload();
    } catch (err: any) {
      toast(err?.detail || "Evaluation failed", "error");
    } finally {
      setBusy(null);
    }
  };

  const deleteObservation = async (id: string) => {
    if (!window.confirm("Delete this observation permanently? This cannot be undone.")) {
      return;
    }
    setBusy(`delete:${id}`);
    try {
      await api.deleteObservation(id);
      toast("Observation deleted");
      setSolutions((prev) => {
        const next = { ...prev };
        delete next[id];
        return next;
      });
      setSolutionErrors((prev) => {
        const next = { ...prev };
        delete next[id];
        return next;
      });
      await data.reload();
    } catch (err: any) {
      toast(err?.detail || "Could not delete the observation", "error");
    } finally {
      setBusy(null);
    }
  };

  const getSolution = async (id: string) => {
    setSolutionBusy(id);
    setSolutionErrors((prev) => {
      const next = { ...prev };
      delete next[id];
      return next;
    });
    try {
      const res = await api.advisory(id);
      setSolutions((prev) => ({ ...prev, [id]: res }));
    } catch (err: any) {
      setSolutionErrors((prev) => ({
        ...prev,
        [id]: err?.detail || "Could not prepare a solution for this observation",
      }));
    } finally {
      setSolutionBusy(null);
    }
  };

  const reportOccurrence = async (id: string, occurred: boolean | null) => {
    setReporting(id);
    try {
      await api.reportOccurrence(id, occurred);
      toast(
        occurred === null
          ? "Your report was cleared"
          : occurred
            ? "Marked as: it happened"
            : "Marked as: it did not happen",
      );
      await data.reload();
    } catch (err: any) {
      toast(err?.detail || "Could not save your report", "error");
    } finally {
      setReporting(null);
    }
  };

  return (
    <div className="stack" style={{ gap: 18 }}>
      <div className="row-between">
        <div>
          <h1>{t("Observations")}</h1>
          <div className="small muted">
            {t(
              "Original words, the confirmed interpretation, and the measured outcome of each prediction.",
            )}
          </div>
        </div>
        <div className="row">
          <Link className="btn btn-primary" to="/observe">
            ✎ {t("New observation")}
          </Link>
          <button className="btn" onClick={loadDemo} disabled={busy === "demo"}>
            {busy === "demo" ? <span className="spinner" /> : "◇"} {t("Load demo historical set")}
          </button>
        </div>
      </div>

      <Banner kind="demo">
        {data.data?.demo_banner ??
          "Records marked 'historical demo' are generated for this walkthrough and evaluated against real archived weather. They are never shown as real farmer evidence."}
      </Banner>

      <div className="grid grid-4">
        <Stat label={t("All records")} value={summary?.total ?? "…"} />
        <Stat label={t("Your observations")} value={summary?.farmer_records ?? "…"} />
        <Stat label={t("Demo historical")} value={summary?.demo_records ?? "…"} />
        <Stat label={t("Pending evaluation")} value={summary?.pending ?? "…"} />
      </div>

      <div className="row">
        <div className="tabs">
          {[
            { key: "all", label: `${t("All")} (${rows.length})` },
            { key: "mine", label: `${t("Mine")} (${summary?.farmer_records ?? 0})` },
            { key: "demo", label: `${t("Demo")} (${summary?.demo_records ?? 0})` },
            { key: "pending", label: `${t("Pending")} (${summary?.pending ?? 0})` },
          ].map((t) => (
            <button
              key={t.key}
              className={`tab ${tab === t.key ? "active" : ""}`}
              onClick={() => setTab(t.key)}
              type="button"
            >
              {t.label}
            </button>
          ))}
        </div>
        <span className="spacer" />
        <button className="btn btn-sm" onClick={() => data.reload()}>
          ↻ {t("Refresh")}
        </button>
      </div>

      {data.loading && <Spinner label={t("Loading observations…")} />}
      {data.error && <Banner kind="error">{data.error}</Banner>}

      {!data.loading && filtered.length === 0 && (
        <Card>
          <Empty
            title={t("No observations in this view")}
            action={
              <Link className="btn btn-primary" to="/observe">
                {t("Record your first observation")}
              </Link>
            }
          >
            {t("Voice or text, confirmed by you before it is stored.")}
          </Empty>
        </Card>
      )}

      <div className="stack" style={{ gap: 12 }}>
        {filtered.map((obs: any) => {
          const outcome = obs.outcome;
          return (
            <div key={obs.id} className="stack" style={{ gap: 10 }}>
            <Card className="card">
              <div className="row-between" style={{ alignItems: "flex-start" }}>
                <div className="row" style={{ gap: 6 }}>
                  <Badge tone={statusTone(obs.evaluation_status)}>
                    {statusLabel(lang, obs.evaluation_status)}
                  </Badge>
                  <Badge tone={obs.source_kind === "farmer" ? "badge-green" : "badge-purple"}>
                    {obs.source_kind === "farmer" ? t("Your record") : t("Historical demo")}
                  </Badge>
                  <Badge tone="badge-gray">{obs.input_mode}</Badge>
                  {obs.structure?.category && (
                    <Badge tone="badge-blue">{obs.structure.category}</Badge>
                  )}
                </div>
                <span className="tiny muted">{fmtDateTime(obs.observed_at)}</span>
              </div>

              <div className="transcript" style={{ marginTop: 10, fontSize: 16 }}>
                {obs.original_text}
              </div>
              {obs.language !== "en" && obs.original_text_en && (
                <div className="small muted" style={{ marginTop: 6 }}>
                  <span style={{ fontWeight: 600 }}>(English)</span> {obs.original_text_en}
                </div>
              )}

              <div className="grid grid-2" style={{ marginTop: 12 }}>
                <div>
                  <div className="label">{t("Confirmed interpretation")}</div>
                  <div className="small" style={{ fontWeight: 600, marginTop: 4 }}>
                    {obs.structure?.indicator_name ?? "—"}
                  </div>
                  <div className="small muted">
                    {obs.structure?.behaviour ?? "No structured fields"}
                  </div>
                  <div className="tiny" style={{ marginTop: 6 }}>
                    Prediction: {obs.structure?.prediction_statement ?? "—"}
                  </div>
                  <div className="tiny muted" style={{ marginTop: 4 }}>
                    Window {obs.structure?.prediction_window_hours}h · provider{" "}
                    {obs.structure?.ai_provider} ·{" "}
                    {obs.structure?.edited_by_farmer ? "edited by farmer" : "confirmed as extracted"}
                  </div>
                  {obs.structure?.hypothesis && (
                    <div className="tiny muted" style={{ marginTop: 4 }}>
                      Belief: {obs.structure.hypothesis}
                    </div>
                  )}
                </div>

                <div>
                  <div className="label">{t("Measured outcome")}</div>
                  {outcome ? (
                    <div style={{ marginTop: 4 }}>
                      <div className="row" style={{ gap: 6 }}>
                        <Badge
                          tone={
                            outcome.event_occurred === true
                              ? "badge-green"
                              : outcome.event_occurred === false
                                ? "badge-red"
                                : "badge-amber"
                          }
                        >
                          {outcome.event_occurred === true
                            ? t("Predicted event occurred")
                            : outcome.event_occurred === false
                              ? t("Did not occur")
                              : t("Not scored")}
                        </Badge>
                        <Badge tone="badge-gray">
                          {outcome.verification_status.replace(/_/g, " ")}
                        </Badge>
                      </div>
                      <div className="small" style={{ marginTop: 6 }}>
                        Rule: {outcome.metric_label} {outcome.operator} {num(outcome.threshold, 1)}{" "}
                        within the window
                      </div>
                      <div className="small">
                        Measured:{" "}
                        {outcome.measured_value === null ? "—" : num(outcome.measured_value, 2)}
                        {outcome.measured_value !== null &&
                          ` ${
                            obs.structure?.expected_unit ??
                            (outcome.metric.includes("rainfall") ? "mm" : "°C")
                          }`}
                      </div>
                      <div className="tiny muted" style={{ marginTop: 4 }}>
                        Source: {outcome.data_source || "—"} · {outcome.days_observed}/
                        {outcome.days_expected} days with data
                      </div>
                      {outcome.missing_reason && (
                        <div className="tiny" style={{ marginTop: 4, color: "var(--amber)" }}>
                          {outcome.missing_reason}
                        </div>
                      )}
                      <div className="tiny muted" style={{ marginTop: 4 }}>
                        Evaluated {fmtDateTime(outcome.evaluated_at)}
                      </div>
                    </div>
                  ) : (
                    <div className="small muted" style={{ marginTop: 4 }}>
                      Evaluation starts after the prediction window closes
                      {obs.evaluation_due_at ? ` (${fmtDateTime(obs.evaluation_due_at)})` : ""}.
                    </div>
                  )}
                  {obs.evaluation_status === "pending" && (
                    <button
                      className="btn btn-sm"
                      style={{ marginTop: 8 }}
                      onClick={() => evaluateNow(obs.id)}
                      disabled={busy === obs.id}
                    >
                      {busy === obs.id ? <span className="spinner" /> : t("Evaluate now")}
                    </button>
                  )}
                </div>
              </div>

              <div className="row tiny muted" style={{ marginTop: 10, gap: 14 }}>
                <span>{fmtDateShort(obs.observed_at)}</span>
                {obs.audio_retained && <span>audio retained</span>}
                {obs.district && <span>{obs.district}</span>}
                {obs.structure?.requires_pest_verification && <span>pest claim: verified records only</span>}
                {obs.source_kind === "demo_historical" && <span>dataset {obs.dataset_tag}</span>}
              </div>

              <div style={{ marginTop: 12 }}>
                <OccurrenceChoice
                  label={t("Did this happen? (your report)")}
                  value={obs.reported_occurred}
                  busy={reporting === obs.id}
                  onChange={(next) => reportOccurrence(obs.id, next)}
                  hint={
                    obs.reported_at
                      ? t("You reported this on {when}. You can change it any time.", {
                          when: fmtDateTime(obs.reported_at),
                        })
                      : t("Your own answer, kept separate from the weather-based score above.")
                  }
                />
              </div>

              <div className="row" style={{ marginTop: 10 }}>
                {!solutions[obs.id] && (
                  <button
                    className="btn btn-sm"
                    type="button"
                    onClick={() => getSolution(obs.id)}
                    disabled={solutionBusy === obs.id}
                  >
                    {solutionBusy === obs.id ? <span className="spinner" /> : "◎"} {t("Get a solution")}
                  </button>
                )}
                <button
                  className="btn btn-sm"
                  type="button"
                  onClick={() => deleteObservation(obs.id)}
                  disabled={busy === `delete:${obs.id}`}
                  title="Delete this observation"
                >
                  {busy === `delete:${obs.id}` ? <span className="spinner" /> : "🗑"} {t("Delete")}
                </button>
              </div>
            </Card>

            {(solutions[obs.id] || solutionErrors[obs.id] || solutionBusy === obs.id) && (
              <AdvisoryCard
                data={solutions[obs.id] ?? null}
                loading={solutionBusy === obs.id}
                error={solutionErrors[obs.id] ?? null}
                onRetry={() => getSolution(obs.id)}
              />
            )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
