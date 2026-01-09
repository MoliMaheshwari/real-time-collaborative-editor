import DocumentEditor from "./DocumentEditor";

export default function App() {
  return (
    <div style={{ padding: "24px", fontFamily: "sans-serif" }}>
      <h2>Real-Time Collaborative Editor</h2>
      <DocumentEditor docId={2} />
    </div>
  );
}
