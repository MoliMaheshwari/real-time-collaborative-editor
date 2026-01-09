import { useEffect, useRef, useState, useCallback } from "react";

const API_BASE = "http://localhost:8000";

export default function DocumentEditor({ docId }) {
  const [content, setContent] = useState("");
  const [version, setVersion] = useState(null);
  const [status, setStatus] = useState("connecting");
  const [error, setError] = useState(null);

  const [presenceCount, setPresenceCount] = useState(0);
  const [history, setHistory] = useState([]);

  const socketRef = useRef(null);
  const lastSentRef = useRef("");



const loadHistory = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/docs/${docId}/history`);
      const data = await res.json();
      setHistory(Array.isArray(data) ? data : []);
    } catch (e) {
      console.error("Failed to load history", e);
    }
  }, [docId]);

 



  useEffect(() => {
    async function loadDocument() {
      try {
        const res = await fetch(`${API_BASE}/docs/${docId}`);
        const data = await res.json();

        setContent(data.content);
        setVersion(data.version);
        lastSentRef.current = data.content;
        loadHistory();
      } catch (err) {
        console.error(err);
        setError("Failed to load document");
      }
    }

    loadDocument();
  }, [docId, loadHistory]);



  useEffect(() => {
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const wsUrl = `${protocol}://${window.location.hostname}:8000/ws/${docId}`;

    const ws = new WebSocket(wsUrl);
    socketRef.current = ws;

    ws.onopen = () => {
      setStatus("connected");
    };

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);

      if (msg.type === "UPDATE") {
        setContent(msg.content);
        setVersion(msg.version);
        lastSentRef.current = msg.content;

  
        loadHistory();
      }

      if (msg.type === "PRESENCE") {
        setPresenceCount(msg.count);
      }

      if (msg.type === "ERROR") {
        setError(msg.message);
      }
    };

    ws.onclose = () => {
      setStatus("disconnected");
    };

    return () => ws.close();
  }, [docId, loadHistory]);




  function handleChange(e) {
  const newText = e.target.value;
  setContent(newText);

  if (
    socketRef.current &&
    socketRef.current.readyState === WebSocket.OPEN &&
    version !== null &&
    newText !== lastSentRef.current
  ) {
    socketRef.current.send(
      JSON.stringify({
        type: "EDIT",
        content: newText,
        version: version, 
      })
    );

    lastSentRef.current = newText;
  }
}



  return (
    <div style={{ maxWidth: "1100px", margin: "0 auto" }}>
      {/* Status bar */}
      <div style={{ marginBottom: "10px", fontSize: "13px", color: "#555" }}>
        Status: {status} | Version: {version ?? "—"} | Users online:{" "}
        {presenceCount}
      </div>

      {error && <div style={{ color: "red" }}>{error}</div>}

      <div style={{ display: "flex", gap: "16px" }}>
        {/* Editor */}
        <textarea
          value={content}
          onChange={handleChange}
          rows={14}
          style={{
            flex: 1,
            padding: "12px",
            fontFamily: "monospace",
            fontSize: "14px",
          }}
        />

        {/* Activity sidebar */}
        <div
          style={{
            width: "260px",
            borderLeft: "1px solid #ddd",
            paddingLeft: "12px",
            fontSize: "12px",
          }}
        >
          <strong>Activity</strong>

          <div style={{ marginTop: "8px" }}>
            {history.length === 0 && (
              <div style={{ color: "#888" }}>No activity yet</div>
            )}

            {history.map((h, i) => (
              <div key={i} style={{ marginBottom: "8px" }}>
                <div>{h.action}</div>
                <small>
                  {h.created_at
                    ? new Date(h.created_at).toLocaleString()
                    : ""}
                </small>
                <hr />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
