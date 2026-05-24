import React, { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Bot,
  Brain,
  BriefcaseBusiness,
  Chrome,
  Download,
  FileSpreadsheet,
  FolderSearch,
  Loader2,
  MemoryStick,
  Mic,
  Moon,
  Send,
  Sparkles,
  TerminalSquare,
  Wand2
} from "lucide-react";
import "./styles.css";

const API_URL = "http://127.0.0.1:8000";

const starterPrompts = [
  { icon: Chrome, text: "Open Chrome and search YouTube for LangGraph tutorials" },
  { icon: BriefcaseBusiness, text: "Find AI internships and prepare applications" },
  { icon: FolderSearch, text: "Find my latest resume" },
  { icon: Brain, text: "Research local AI agents and summarize the best architecture" }
];

function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text:
        "I am awake locally. I can control your browser, help with desktop tasks, remember context, prepare job workflows, and explain every move before sensitive actions."
    }
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [health, setHealth] = useState("connecting");
  const [actions, setActions] = useState(["Open Chrome", "Find latest resume", "Export job tracker"]);
  const scroller = useRef(null);

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
      .then((res) => res.json())
      .then((data) => {
        const ollama = data.ollama?.running ? "Ollama ready" : "Start Ollama";
        setHealth(`${data.mode} - ${ollama}`);
      })
      .catch(() => setHealth("backend starting"));
  }, []);

  useEffect(() => {
    scroller.current?.scrollTo({ top: scroller.current.scrollHeight, behavior: "smooth" });
  }, [messages, busy]);

  const statusLabel = useMemo(() => {
    if (busy) return "thinking";
    if (health.includes("Ollama ready")) return "local AI ready";
    return health;
  }, [busy, health]);

  async function sendMessage(text = input) {
    const trimmed = text.trim();
    if (!trimmed || busy) return;
    setInput("");
    setBusy(true);
    setMessages((items) => [...items, { role: "user", text: trimmed }]);
    try {
      const res = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer change-me" },
        body: JSON.stringify({ message: trimmed, conversation_id: "desktop" })
      });
      const data = await res.json();
      setMessages((items) => [
        ...items,
        {
          role: "assistant",
          text: data.reply,
          meta: data.status,
          results: data.results || []
        }
      ]);
      setActions(data.actions?.length ? data.actions : actions);
    } catch (error) {
      setMessages((items) => [
        ...items,
        {
          role: "assistant",
          text:
            "I could not reach my local engine yet. Start the backend with START_ONLY.bat, then I will reconnect automatically."
        }
      ]);
    } finally {
      setBusy(false);
    }
  }

  async function exportExcel() {
    window.open(`${API_URL}/api/exports/applications.xlsx`, "_blank");
  }

  async function startOllama() {
    setHealth("starting Ollama");
    try {
      await fetch(`${API_URL}/api/local-ai/start`, {
        method: "POST",
        headers: { Authorization: "Bearer change-me" }
      });
      const res = await fetch(`${API_URL}/api/local-ai/status`);
      const data = await res.json();
      setHealth(data.running ? "local - Ollama ready" : "Ollama is still starting");
    } catch {
      setHealth("Ollama needs to be started");
    }
  }

  return (
    <main className="shell">
      <div className="aurora auroraA" />
      <div className="aurora auroraB" />
      <aside className="side">
        <div className="brand">
          <div className="brandMark">
            <Sparkles size={22} />
          </div>
          <div>
            <strong>LocalOS</strong>
            <span>{statusLabel}</span>
          </div>
        </div>

        {!health.includes("Ollama ready") && (
          <button className="aiFix" onClick={startOllama}>
            <Sparkles size={16} />
            Start local AI
          </button>
        )}

        <section className="onboard">
          <div className="sectionTitle">
            <Wand2 size={16} />
            Onboarding
          </div>
          <p>Tell me your role, resume folder, preferred jobs, and daily workflow. I will remember it locally.</p>
          <button onClick={() => sendMessage("Help me set up my local AI desktop assistant profile")}>
            Start setup
          </button>
        </section>

        <section className="capabilities">
          <div><Bot size={17} /> Natural commands</div>
          <div><Chrome size={17} /> Browser automation</div>
          <div><TerminalSquare size={17} /> Desktop control</div>
          <div><MemoryStick size={17} /> Local memory</div>
          <div><FileSpreadsheet size={17} /> Excel export</div>
          <div><Moon size={17} /> Dark mode</div>
        </section>

        <button className="export" onClick={exportExcel}>
          <Download size={17} />
          Export job tracker
        </button>
      </aside>

      <section className="chatPanel">
        <header className="topbar">
          <div>
            <span className="eyebrow">Zero-cost local intelligence</span>
            <h1>AI Desktop Assistant</h1>
          </div>
          <div className="pulse">
            <span />
            Ollama
          </div>
        </header>

        <div className="messages" ref={scroller}>
          {messages.map((message, index) => (
            <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
              <div className="avatar">{message.role === "assistant" ? <Bot size={18} /> : "You"}</div>
              <div className="bubble">
                <p>{message.text}</p>
                {message.meta && <small>{message.meta}</small>}
                {message.results?.length > 0 && (
                  <div className="agentTrace">
                    {message.results.map((result, idx) => (
                      <span key={idx}>{result.agent}: {result.message}</span>
                    ))}
                  </div>
                )}
              </div>
            </article>
          ))}
          {busy && (
            <article className="message assistant">
              <div className="avatar"><Bot size={18} /></div>
              <div className="bubble thinking"><Loader2 size={16} /> Planning and acting locally...</div>
            </article>
          )}
        </div>

        <div className="suggestions">
          {starterPrompts.map((prompt) => {
            const Icon = prompt.icon;
            return (
              <button key={prompt.text} onClick={() => sendMessage(prompt.text)}>
                <Icon size={16} />
                {prompt.text}
              </button>
            );
          })}
        </div>

        <div className="composer">
          <button className="iconBtn" title="Voice command"><Mic size={20} /></button>
          <textarea
            aria-label="Ask the assistant"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
              }
            }}
            placeholder="Ask me to open apps, browse, research, remember, code, or prepare job applications..."
          />
          <button className="send" onClick={() => sendMessage()} disabled={busy}>
            {busy ? <Loader2 size={20} /> : <Send size={20} />}
          </button>
        </div>

        <footer className="actionRow">
          {actions.map((action) => (
            <button key={action} onClick={() => sendMessage(action)}>{action}</button>
          ))}
        </footer>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
