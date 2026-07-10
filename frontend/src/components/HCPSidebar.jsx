import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { fetchHCPs, selectHCP } from "../store/slices/hcpSlice";

export default function HCPSidebar() {
  const dispatch = useDispatch();
  const { items, selectedId, status } = useSelector((s) => s.hcps);

  useEffect(() => {
    dispatch(fetchHCPs());
  }, [dispatch]);

  return (
    <aside className="hcp-sidebar">
      <h2>Healthcare Professionals</h2>
      {status === "loading" && <div className="empty-state">Loading...</div>}
      {items.map((hcp) => (
        <div
          key={hcp.id}
          className={`hcp-item ${hcp.id === selectedId ? "active" : ""}`}
          onClick={() => dispatch(selectHCP(hcp.id))}
        >
          <div className="name">{hcp.name}</div>
          <div className="meta">
            {hcp.specialty} · {hcp.hospital}
          </div>
        </div>
      ))}
      {status === "succeeded" && items.length === 0 && (
        <div className="empty-state">
          No HCPs yet. Run <code>python seed.py</code> on the backend.
        </div>
      )}
    </aside>
  );
}
