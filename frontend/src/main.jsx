import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const TOPICS = [
  ["Fixed deposits", "What is the minimum FD amount?"],
  ["UPI payments", "When will a failed UPI payment be reversed?"],
  ["Credit cards", "What is the annual fee of the Luxe card?"],
  ["Savings accounts", "What is the savings account interest rate?"],
  ["Personal loans", "What are loan foreclosure charges?"],
  ["KYC and security", "What documents are accepted for KYC?"],
];

const MORE = {
  "Fixed deposits": ["What is the minimum FD amount?", "What is the senior citizen FD rate for 1 year?", "What is the penalty for premature withdrawal?"],
  "UPI payments": ["When will a failed UPI payment be reversed?", "What is the UPI limit after resetting my PIN?", "What is the daily UPI limit?"],
  "Credit cards": ["What is the annual fee of the Luxe card?", "What cashback does the Neo card give?", "What is the grace period for bill payment?"],
  "Savings accounts": ["What is the savings account interest rate?", "Is there a minimum balance requirement?", "How many free ATM withdrawals do I get?"],
  "Personal loans": ["What are loan foreclosure charges?", "What is the loan processing fee?", "Who is eligible for a personal loan?"],
  "KYC and security": ["What documents are accepted for KYC?", "What are the Video KYC timings?", "How do I report a fraud?"],
};

// renders **bold** and "- " / "* " bullet lines as real formatting
const bold = t => t.split(/\*\*(.+?)\*\*/g).map((x, i) => i % 2 ? <strong key={i}>{x}</strong> : x);
const Answer = ({ text }) => text.split("\n").filter(l => l.trim()).map((l, i) =>
  /^\s*[*-]\s+/.test(l) ? <li key={i}>{bold(l.replace(/^\s*[*-]\s+/, ""))}</li> : <p key={i}>{bold(l)}</p>);

function App() {
  const [topic, setTopic] = useState("");
  const [chat, setChat] = useState([]), [text, setText] = useState("");
  const [pending, setPending] = useState(""), [error, setError] = useState("");
  const end = useRef(null), session = useRef(0);
  useEffect(() => { end.current?.scrollIntoView({ block: "end" }); }, [chat, pending, error]);

  async function ask(q) {
    q = q.trim();
    if (q.length < 2 || pending) return;
    const id = session.current;
    setPending(q); setError(""); setText("");
    try {
      const res = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q, history: chat.map(({ question, answer }) => ({ question, answer })) }) });
      const data = await res.json().catch(() => null);
      if (!res.ok || !data) throw new Error(typeof data?.detail === "string" ? data.detail : "The server didn't respond. Check that the backend is running, then try again.");
      if (id === session.current) setChat(c => [...c, { question: q, ...data }]);
    } catch (e) {
      if (id === session.current) { setError(e.message); setText(q); }
    }
    if (id === session.current) setPending("");
  }
  function reset() { session.current++; setChat([]); setPending(""); setError(""); setText(""); setTopic(""); }

  return <div className="app">
    <aside>
      <div className="brand">FinBase<span>Support</span></div>
      <nav aria-label="Topics">{TOPICS.map(([name, q]) => <button key={name} className={topic === name ? "on" : ""} aria-pressed={topic === name} onClick={() => setTopic(name)}>{name}</button>)}</nav>
      <button className="reset" onClick={reset}>New chat</button>
    </aside>
    <main>
      <div className="thread" aria-live="polite">
        {!chat.length && !pending && !topic && <section className="hero">
          <h1>Ask about your money. See the policy behind every answer.</h1>
          <p>Answers come from FinBase’s six policy documents, with the page they were taken from.</p>
          <div className="starters">{TOPICS.map(([, q]) => <button key={q} onClick={() => ask(q)}>{q}</button>)}</div>
        </section>}
        {!chat.length && !pending && topic && <section className="hero">
          <h2>{topic}</h2>
          <div className="starters">{MORE[topic].map(q => <button key={q} onClick={() => ask(q)}>{q}</button>)}</div>
        </section>}
        {chat.map((m, i) => <article key={i}>
          <p className="q">{m.question}</p>
          <div className={m.grounded ? "a" : "a unsure"}>
            <Answer text={m.answer} />
            {m.sources.length > 0 && <details className="sources"><summary>View sources ({m.sources.length})</summary>
            {m.sources.map(s => <details key={s.n}>
              <summary><b>{s.n}</b><span>{s.section}<small>{s.source}, page {s.page}</small></span></summary>
              <pre>{s.text}</pre>
            </details>)}
            </details>}
          </div>
        </article>)}
        {pending && <><p className="q">{pending}</p><p className="wait" role="status">Reading the policies…</p></>}
        {error && <p className="error" role="alert">{error}</p>}
        <div ref={end} />
      </div>
      {topic && chat.length > 0 && <div className="chips">{MORE[topic].map(q => <button key={q} disabled={!!pending} onClick={() => ask(q)}>{q}</button>)}</div>}
      <form onSubmit={e => { e.preventDefault(); ask(text); }}>
        <input value={text} onChange={e => setText(e.target.value)} placeholder="Ask a question" aria-label="Question" maxLength={500} />
        <button disabled={!!pending}>Send</button>
      </form>
    </main>
  </div>;
}
createRoot(document.getElementById("root")).render(<App />);