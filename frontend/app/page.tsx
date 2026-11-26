"use client";

import { useEffect, useState } from "react";

export default function Home() {
  const [message, setMessage] = useState("Connecting...");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function connectBackend() {
      try {
        const response = await fetch("http://127.0.0.1:8000/");

        if (!response.ok) {
          throw new Error("Backend request failed");
        }

        const data = await response.json();
        setMessage(data.message);
      } catch (error) {
        console.error(error);
        setMessage("Could not connect to backend.");
      } finally {
        setLoading(false);
      }
    }

    connectBackend();
  }, []);

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-4 p-8">
      <h1 className="text-3xl font-bold">StudyMate AI</h1>

      <p className="text-lg">
        {loading ? "Connecting to backend..." : message}
      </p>
    </main>
  );
}
