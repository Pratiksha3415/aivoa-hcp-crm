export default function ModeToggle({ mode, onChange }) {
  return (
    <div className="mode-toggle" role="tablist" aria-label="Log interaction mode">
      <button
        role="tab"
        aria-selected={mode === "form"}
        className={mode === "form" ? "active" : ""}
        onClick={() => onChange("form")}
      >
        Structured Form
      </button>
      <button
        role="tab"
        aria-selected={mode === "chat"}
        className={mode === "chat" ? "active" : ""}
        onClick={() => onChange("chat")}
      >
        Conversational
      </button>
    </div>
  );
}
