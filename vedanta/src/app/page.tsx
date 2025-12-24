"use client";
import { useState } from "react";
import { Send, Languages, PlayCircle, AlertCircle } from "lucide-react";
import VideoPlayer from "./components/VideoPlayer";

export default function VedantaGuide() {
  const [query, setQuery] = useState("");
  const [language, setLanguage] = useState("English");
  const [result, setResult] = useState<any>(null); // State to store AI output

  const handleSearch = async () => {
  if (!query) return; // Don't search if empty
  
  try {
    // 1. Call your FastAPI Backend
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const response = await fetch(`${apiUrl}/ask`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        prompt: query,
        language: language,
      }),
    });

    if (!response.ok) {
      throw new Error("Backend response was not ok");
    }

    // 2. Parse the JSON result from the LLM
    const data = await response.json();
    
    // We expect the backend to return the structured JSON string, 
    // so we parse it once more if it comes back as a string.
    const parsedData = typeof data === 'string' ? JSON.parse(data) : data;

    setResult({
      summary: parsedData.summary,
      misconception: parsedData.misconception,
      video: {
        id: parsedData.video.id,
        timestamp: parsedData.video.timestamp,
        title: parsedData.video.title
      }
    });
  } catch (error) {
    console.error("Error fetching from backend:", error);
    alert("Check if your Python backend is running on localhost:8000");
  }
};

  return (
    <main className="min-h-screen bg-stone-50 text-stone-900 p-4 md:p-8">
      <div className="max-w-4xl mx-auto space-y-8">
        
        {/* Header & Toggle */}
        <header className="flex justify-between items-center border-b pb-4 border-orange-200">
          <h1 className="text-3xl font-bold text-orange-800">Vedanta Guide</h1>
          <button 
            onClick={() => setLanguage(language === "English" ? "Hindi" : "English")}
            className="flex items-center gap-2 px-4 py-2 bg-white rounded-full border shadow-sm hover:bg-orange-50 transition"
          >
            <Languages size={18} /> {language}
          </button>
        </header>

        {/* Search Input */}
        <div className="relative group">
          <input
            type="text"
            placeholder="Ask a question about Vedanta..."
            className="w-full p-4 pr-16 rounded-2xl border-2 border-orange-100 focus:border-orange-400 outline-none shadow-sm text-lg"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button 
            onClick={handleSearch}
            className="absolute right-3 top-3 p-2 bg-orange-600 text-white rounded-xl hover:bg-orange-700 transition"
          >
            <Send size={24} />
          </button>
        </div>

        {/* Structured Output Area */}
        {result && (
          <div className="grid md:grid-cols-2 gap-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
            
            {/* Left: Video & References */}
            <div className="space-y-4">
              <h3 className="flex items-center gap-2 font-semibold text-lg text-orange-800">
                <PlayCircle size={20} /> Reference Content
              </h3>
              <VideoPlayer videoId={result.video.id} startSeconds={result.video.timestamp} />
              <p className="text-sm text-stone-500 italic">Source: {result.video.title} at {result.video.timestamp}s</p>
            </div>

            {/* Right: Summary & Misconception */}
            <div className="space-y-6">
              <section className="bg-white p-6 rounded-2xl shadow-sm border border-orange-50">
                <h3 className="font-bold text-xl mb-2 text-orange-900">Summary</h3>
                <p className="leading-relaxed text-stone-700">{result.summary}</p>
              </section>

              <section className="bg-orange-50 p-6 rounded-2xl border-l-4 border-orange-500">
                <h3 className="flex items-center gap-2 font-bold text-lg text-orange-900 mb-2">
                  <AlertCircle size={20} /> Correcting Misconceptions
                </h3>
                <p className="text-stone-700 italic">{result.misconception}</p>
              </section>
            </div>

          </div>
        )}
      </div>
    </main>
  );
}