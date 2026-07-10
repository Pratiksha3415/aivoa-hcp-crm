import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { fetchInteractions } from "../store/slices/interactionsSlice";

export default function InteractionList({ hcpId }) {
  const dispatch = useDispatch();
  const { items, status } = useSelector((s) => s.interactions);

  useEffect(() => {
    if (hcpId) dispatch(fetchInteractions(hcpId));
  }, [hcpId, dispatch]);

  if (!hcpId) return null;

  return (
    <div className="interaction-list">
      <h2 style={{ fontSize: 13, textTransform: "uppercase", letterSpacing: "0.06em", color: "var(--ink-soft)" }}>
        Interaction History
      </h2>
      {status === "loading" && <div className="empty-state">Loading history...</div>}
      {status === "succeeded" && items.length === 0 && (
        <div className="empty-state">No interactions logged yet for this HCP.</div>
      )}
      {items.map((it) => (
        <div key={it.id} className={`interaction-item ${it.sentiment || ""}`}>
          <div className="row1">
            <span>
              {new Date(it.interaction_date).toLocaleDateString()} · {it.channel} ·{" "}
              {it.source === "chat" ? "Logged via chat" : "Logged via form"}
            </span>
            {it.compliance_flag && <span className="compliance-badge">⚠ Compliance review</span>}
          </div>
          <div className="topics">{it.topics_discussed || "(no topics recorded)"}</div>
          {it.samples_given && (
            <div style={{ fontSize: 13, color: "var(--ink-soft)", marginTop: 2 }}>
              Samples: {it.samples_given}
            </div>
          )}
          {it.follow_up_notes && (
            <div style={{ fontSize: 13, color: "var(--ink-soft)", marginTop: 2 }}>
              Follow-up: {it.follow_up_notes}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
