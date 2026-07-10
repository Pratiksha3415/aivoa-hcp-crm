import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { submitInteraction } from "../store/slices/interactionsSlice";

const CHANNELS = ["visit", "call", "email", "virtual"];
const SENTIMENTS = ["positive", "neutral", "negative"];

const EMPTY = {
  channel: "visit",
  topics_discussed: "",
  samples_given: "",
  sentiment: "neutral",
  notes: "",
  follow_up_notes: "",
};

export default function InteractionForm({ hcpId }) {
  const dispatch = useDispatch();
  const submitStatus = useSelector((s) => s.interactions.submitStatus);
  const [form, setForm] = useState(EMPTY);
  const [justSaved, setJustSaved] = useState(false);

  const update = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!hcpId) return;
    await dispatch(
      submitInteraction({
        hcp_id: hcpId,
        source: "form",
        ...form,
      })
    );
    setForm(EMPTY);
    setJustSaved(true);
    setTimeout(() => setJustSaved(false), 3000);
  };

  return (
    <form className="card" onSubmit={handleSubmit}>
      <div className="field-grid">
        <div className="field">
          <label htmlFor="channel">Channel</label>
          <select id="channel" value={form.channel} onChange={update("channel")}>
            {CHANNELS.map((c) => (
              <option key={c} value={c}>
                {c[0].toUpperCase() + c.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="sentiment">HCP Sentiment</label>
          <select id="sentiment" value={form.sentiment} onChange={update("sentiment")}>
            {SENTIMENTS.map((s) => (
              <option key={s} value={s}>
                {s[0].toUpperCase() + s.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="field full">
          <label htmlFor="topics">Topics Discussed</label>
          <input
            id="topics"
            placeholder="e.g. Drug X efficacy, new dosing guidelines"
            value={form.topics_discussed}
            onChange={update("topics_discussed")}
            required
          />
        </div>

        <div className="field full">
          <label htmlFor="samples">Samples Given</label>
          <input
            id="samples"
            placeholder="e.g. Drug X 10mg x 20 units"
            value={form.samples_given}
            onChange={update("samples_given")}
          />
        </div>

        <div className="field full">
          <label htmlFor="notes">Notes</label>
          <textarea
            id="notes"
            placeholder="Detailed notes from the interaction..."
            value={form.notes}
            onChange={update("notes")}
          />
        </div>

        <div className="field full">
          <label htmlFor="followup">Follow-up Plan</label>
          <input
            id="followup"
            placeholder="e.g. Share Phase III data at next visit"
            value={form.follow_up_notes}
            onChange={update("follow_up_notes")}
          />
        </div>
      </div>

      <div className="form-footer">
        <button className="btn-primary" type="submit" disabled={!hcpId || submitStatus === "loading"}>
          {submitStatus === "loading" ? "Saving..." : "Log Interaction"}
        </button>
        {justSaved && <span className="status-msg">Interaction saved ✓</span>}
      </div>
    </form>
  );
}
