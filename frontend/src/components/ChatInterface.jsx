import { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { sendMessage, addUserMessage } from "../store/slices/chatSlice";
import { fetchInteractions } from "../store/slices/interactionsSlice";

export default function ChatInterface({ hcpId, hcpName }) {
  const dispatch = useDispatch();
  const { messages, status, sessionId } = useSelector((s) => s.chat);
  const [draft, setDraft] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, status]);

  const handleSend = async (e) => {
    e.preventDefault();
    const text = draft.trim();
    if (!text || !hcpId) return;
    dispatch(addUserMessage(text));
    setDraft("");
    const result = await dispatch(sendMessage({ message: text, hcpId, sessionId }));
    // If a tool call touched an interaction, refresh the list below
    if (result.payload?.tool_calls?.length) {
      dispatch(fetchInteractions(hcpId));
    }
  };

  return (
    <div className="card chat-panel">
      <div className="chat-header">
        <div className="avatar">🩺</div>
        <div>
          <div className="title">AI Assistant</div>
          <div className="subtitle">Log interaction details here via chat</div>
        </div>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-bubble prompt">
            Log interaction details here (e.g., "Met {hcpName || "the HCP"} today,
            discussed Drug X efficacy, positive sentiment, shared brochure") or
            ask for help.
          </div>
        )}
        {messages.map((m, i) => {
          const isAgent = m.role === "agent";
          const hadToolCall = isAgent && m.toolCalls?.length > 0;
          const bubbleClass = m.role === "user" ? "user" : hadToolCall ? "success" : "agent";
          return (
            <div key={i} className={`chat-bubble ${bubbleClass}`}>
              {hadToolCall && <div>✅ <strong>Logged successfully</strong></div>}
              {m.text}
            </div>
          );
        })}
        {status === "loading" && (
          <div className="chat-bubble agent">Thinking…</div>
        )}
        <div ref={bottomRef} />
      </div>

      <form className="chat-input-row" onSubmit={handleSend}>
        <input
          placeholder={hcpId ? "Describe interaction..." : "Select an HCP first"}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          disabled={!hcpId}
        />
        <button className="chat-send" type="submit" disabled={!hcpId || status === "loading"}>
          →
        </button>
      </form>
    </div>
  );
}