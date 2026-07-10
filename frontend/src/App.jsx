import HCPSidebar from "./components/HCPSidebar";
import LogInteractionScreen from "./components/LogInteractionScreen";

export default function App() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <span className="brand">AIVOA · HCP CRM</span>
        <span className="module">Log Interaction Module</span>
      </header>
      <div className="app-body">
        <HCPSidebar />
        <LogInteractionScreen />
      </div>
    </div>
  );
}
