import { useSelector } from "react-redux";
import InteractionForm from "./InteractionForm";
import ChatInterface from "./ChatInterface";
import InteractionList from "./InteractionList";

export default function LogInteractionScreen() {
  const { items, selectedId } = useSelector((s) => s.hcps);
  const selectedHCP = items.find((h) => h.id === selectedId);

  return (
    <main className="main-content">
      <h1 className="screen-title">Log HCP Interaction</h1>
      <p className="screen-sub">
        {selectedHCP
          ? `Logging an interaction with ${selectedHCP.name} (${selectedHCP.specialty})`
          : "Select a Healthcare Professional to begin"}
      </p>

      <div className="split-screen">
        <InteractionForm hcpId={selectedId} />
        <ChatInterface hcpId={selectedId} hcpName={selectedHCP?.name} />
      </div>

      <InteractionList hcpId={selectedId} />
    </main>
  );
}
