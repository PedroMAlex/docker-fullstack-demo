import React, { useEffect, useState } from "react";

// Em produção, o Nginx faz proxy de /api para o backend.
// Em dev, o CRA usa o "proxy" do package.json ou você acessa via variável de ambiente.
const API_URL = process.env.REACT_APP_API_URL || "/api";

function App() {
  const [visits, setVisits] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState("");
  const [status, setStatus] = useState("checking...");

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((res) => res.json())
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("offline"));

    fetch(`${API_URL}/visits`)
      .then((res) => res.json())
      .then((data) => setVisits(data.visits))
      .catch(() => setVisits("erro"));

    loadMessages();
  }, []);

  const loadMessages = () => {
    fetch(`${API_URL}/messages`)
      .then((res) => res.json())
      .then((data) => setMessages(data))
      .catch(() => setMessages([]));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!newMessage.trim()) return;
    await fetch(`${API_URL}/messages/${encodeURIComponent(newMessage)}`, {
      method: "POST",
    });
    setNewMessage("");
    loadMessages();
  };

  return (
    <div style={{ fontFamily: "sans-serif", maxWidth: 600, margin: "40px auto" }}>
      <h1>🐳 Docker Fullstack Demo</h1>
      <p>Status da API: <strong>{status}</strong></p>
      <p>Visitas registradas (Redis): <strong>{visits ?? "carregando..."}</strong></p>

      <form onSubmit={handleSubmit} style={{ marginBottom: 20 }}>
        <input
          type="text"
          value={newMessage}
          onChange={(e) => setNewMessage(e.target.value)}
          placeholder="Escreva uma mensagem"
          style={{ padding: 8, width: "70%" }}
        />
        <button type="submit" style={{ padding: 8, marginLeft: 8 }}>
          Salvar
        </button>
      </form>

      <h2>Mensagens (Postgres)</h2>
      <ul>
        {messages.map((m) => (
          <li key={m.id}>{m.content}</li>
        ))}
      </ul>
    </div>
  );
}

export default App;
