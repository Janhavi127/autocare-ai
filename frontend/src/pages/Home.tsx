import { useEffect, useRef, useState } from "react";
import { GoogleGenAI } from "@google/genai";
import {
  Mic,
  CarFront,
  Bike,
  CalendarDays,
  ShieldCheck,
  Settings,
  MessageCircle,
  Wrench,
} from "lucide-react";
import { type FunctionCall, type LiveServerMessage } from "@google/genai";
import CustomerRegistration from "../components/CustomerRegistration";
import MyBookings from "../components/MyBookings";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const MODEL = "gemini-3.1-flash-live-preview";

type LiveSession = Awaited<
  ReturnType<GoogleGenAI["live"]["connect"]>
>;

function Home() {
  const [isListening, setIsListening] = useState(false);
  const [status, setStatus] = useState("Tap the microphone and start speaking");
  const [error, setError] = useState("");

  const sessionRef = useRef<LiveSession | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);
  const processorRef = useRef<ScriptProcessorNode | null>(null);
  const sourceRef = useRef<MediaStreamAudioSourceNode | null>(null);
  const playbackContextRef = useRef<AudioContext | null>(null);
  const nextPlayTimeRef = useRef(0);
  const activeRef = useRef(false);

  const floatTo16BitPCM = (input: Float32Array) => {
    const output = new Int16Array(input.length);

    for (let i = 0; i < input.length; i++) {
      const sample = Math.max(-1, Math.min(1, input[i]));
      output[i] = sample < 0 ? sample * 0x8000 : sample * 0x7fff;
    }

    return output;
  };

  const arrayBufferToBase64 = (buffer: ArrayBuffer) => {
    const bytes = new Uint8Array(buffer);
    let binary = "";

    for (let i = 0; i < bytes.length; i++) {
      binary += String.fromCharCode(bytes[i]);
    }

    return btoa(binary);
  };

  const playAudio = async (base64Audio: string) => {
    try {
      if (!playbackContextRef.current) {
        playbackContextRef.current = new AudioContext({
          sampleRate: 24000,
        });
      }

      const context = playbackContextRef.current;

      if (context.state === "suspended") {
        await context.resume();
      }

      const binary = atob(base64Audio);
      const bytes = new Uint8Array(binary.length);

      for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
      }

      const pcm = new Int16Array(
        bytes.buffer,
        bytes.byteOffset,
        Math.floor(bytes.byteLength / 2)
      );

      const audioBuffer = context.createBuffer(
        1,
        pcm.length,
        24000
      );

      const channel = audioBuffer.getChannelData(0);

      for (let i = 0; i < pcm.length; i++) {
        channel[i] = pcm[i] / 32768;
      }

      const source = context.createBufferSource();
      source.buffer = audioBuffer;
      source.connect(context.destination);

      const startTime = Math.max(
        context.currentTime,
        nextPlayTimeRef.current
      );

      source.start(startTime);
      nextPlayTimeRef.current = startTime + audioBuffer.duration;
    } catch (err) {
      console.error("Audio playback error:", err);
    }
  };

  const executeTool = async (call: FunctionCall) => {
    const toolName = call.name;
    const args = call.args || {};

    // Require an additional confirmation before any booking is created.
    if (toolName === "book_vehicle_service") {
      const confirmed = window.confirm(
        "AutoCare AI is ready to create this service booking. Do you confirm?"
      );

      if (!confirmed) {
        return {
          error: "The customer did not confirm the booking. Do not create it.",
        };
      }
    }

    const response = await fetch(`${API_BASE_URL}/api/gemini/tool`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        name: toolName,
        arguments: args,
      }),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(
        result.detail || `Tool ${toolName} failed`
      );
    }

    return result;
  };

  const handleServerMessage = async (message: LiveServerMessage) => {
    // Play Gemini's generated audio.
    const parts = message.serverContent?.modelTurn?.parts || [];

    for (const part of parts) {
      if (part.inlineData?.data) {
        await playAudio(part.inlineData.data);
      }
    }

    // Execute Gemini function calls through our FastAPI backend.
    const functionCalls =
      message.toolCall?.functionCalls || [];

    if (functionCalls.length > 0) {
      setStatus("Checking your request...");

      const functionResponses = [];

      for (const call of functionCalls) {
        try {
          const result = await executeTool(call);

          functionResponses.push({
            id: call.id,
            name: call.name,
            response: {
              result,
            },
          });
        } catch (err) {
          console.error("Tool execution error:", err);

          functionResponses.push({
            id: call.id,
            name: call.name,
            response: {
              error:
                err instanceof Error
                  ? err.message
                  : "Tool execution failed",
            },
          });
        }
      }

      sessionRef.current?.sendToolResponse({
        functionResponses,
      });
    }

    if (message.serverContent?.turnComplete) {
      setStatus("Listening to you...");
    }
  };

  const stopAssistant = async () => {
    activeRef.current = false;

    processorRef.current?.disconnect();
    sourceRef.current?.disconnect();

    processorRef.current = null;
    sourceRef.current = null;

    streamRef.current?.getTracks().forEach((track) => {
      track.stop();
    });
    streamRef.current = null;

    sessionRef.current?.close();
    sessionRef.current = null;

    if (audioContextRef.current) {
      await audioContextRef.current.close().catch(() => {});
      audioContextRef.current = null;
    }

    if (playbackContextRef.current) {
      await playbackContextRef.current.close().catch(() => {});
      playbackContextRef.current = null;
    }

    nextPlayTimeRef.current = 0;

    setIsListening(false);
    setStatus("Tap the microphone and start speaking");
  };

  const startAssistant = async () => {
    try {
      setError("");
      setStatus("Connecting to AutoCare AI...");

      // 1. Get microphone permission.
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
        },
      });

      streamRef.current = stream;

      // 2. Request a temporary Gemini authentication token.
      const tokenResponse = await fetch(
        `${API_BASE_URL}/api/gemini/session`,
        {
          method: "POST",
        }
      );

      if (!tokenResponse.ok) {
        throw new Error("Unable to create Gemini session.");
      }

      const tokenData = await tokenResponse.json();

      // 3. Connect to Gemini Live.
      const ai = new GoogleGenAI({
        apiKey: tokenData.token,
        httpOptions: {
          apiVersion: "v1alpha",
        },
      });

      const session = await ai.live.connect({
        model: tokenData.model || MODEL,
        callbacks: {
          onopen: () => {
            console.log("Gemini Live connected.");
            setStatus("Listening to you...");
          },

          onmessage: (message) => {
            void handleServerMessage(message);
          },

          onerror: (event) => {
            console.error("Gemini Live error:", event);
            setError("Voice connection error. Please try again.");
          },

          onclose: () => {
            console.log("Gemini Live connection closed.");
          },
        },
      });

      sessionRef.current = session;
      activeRef.current = true;

      // 4. Start microphone audio capture.
      const audioContext = new AudioContext({
        sampleRate: 16000,
      });

      audioContextRef.current = audioContext;

      await audioContext.resume();

      const source = audioContext.createMediaStreamSource(stream);
      const processor = audioContext.createScriptProcessor(
        4096,
        1,
        1
      );

      sourceRef.current = source;
      processorRef.current = processor;

      processor.onaudioprocess = (event) => {
        if (!activeRef.current || !sessionRef.current) {
          return;
        }

        const input = event.inputBuffer.getChannelData(0);
        const pcmData = floatTo16BitPCM(input);

        sessionRef.current.sendRealtimeInput({
          audio: {
            data: arrayBufferToBase64(pcmData.buffer),
            mimeType: "audio/pcm;rate=16000",
          },
        });

        // Keep the microphone processor running without audible feedback.
        event.outputBuffer.getChannelData(0).fill(0);
      };

      source.connect(processor);
      processor.connect(audioContext.destination);

      setIsListening(true);
      setStatus("Listening to you...");
    } catch (err) {
      console.error("Assistant startup error:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Unable to start voice assistant."
      );

      await stopAssistant();
    }
  };

  const handleMicClick = async () => {
    if (isListening) {
      await stopAssistant();
    } else {
      await startAssistant();
    }
  };

  useEffect(() => {
    return () => {
      activeRef.current = false;

      processorRef.current?.disconnect();
      sourceRef.current?.disconnect();

      streamRef.current?.getTracks().forEach((track) => {
        track.stop();
      });

      sessionRef.current?.close();

      void audioContextRef.current?.close();
      void playbackContextRef.current?.close();
    };
  }, []);

  return (
    <div className="app-container">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">
            <Wrench size={23} />
          </div>
          <span>
            AutoCare <strong>AI</strong>
          </span>
        </div>

        <div className="nav-right">
          <span className="language">English / हिंदी</span>
          <button className="icon-button">
            <Settings size={20} />
          </button>
        </div>
      </header>

      <main className="main-content">
        <div className="welcome-section">
          <span className="status-badge">
            <span className="status-dot"></span>
            AI SERVICE ASSISTANT
          </span>

          <h1>
            Your vehicle deserves
            <br />
            <span>the best care.</span>
          </h1>

          <p>
            Tell us what's happening with your vehicle.
            I'll help you find the right service and book
            an appointment.
          </p>
        </div>

        <section className="assistant-card">
          <div className="assistant-top">
            <div className="assistant-avatar">
              <MessageCircle size={25} />
            </div>

            <div>
              <h3>AutoCare Assistant</h3>
              <span>Your personal service advisor</span>
            </div>

            <ShieldCheck className="verified-icon" size={22} />
          </div>

          <div className="mic-section">
            <div className="mic-glow">
              <button
                className={`mic-button ${
                  isListening ? "listening" : ""
                }`}
                aria-label={
                  isListening
                    ? "Stop assistant"
                    : "Start voice assistant"
                }
                aria-pressed={isListening}
                onClick={handleMicClick}
              >
                <Mic size={38} />
              </button>
            </div>

            <h3>
              {isListening
                ? "AutoCare is listening..."
                : "How can I help you today?"}
            </h3>

            <p>{status}</p>

            {error && (
              <p style={{ color: "#F09A68" }}>{error}</p>
            )}

            <span className="voice-language">
              <span className="status-dot"></span>
              English · हिंदी · Hinglish
            </span>
          </div>

          <div className="suggestion-section">
            <span>TRY SAYING</span>

            <div className="suggestion">
              "My bike makes a strange noise when braking."
            </div>

            <div className="suggestion">
              "I want to book a car service tomorrow."
            </div>
          </div>
        </section>

        <section className="services-section">
          <h2>What can I help you with?</h2>

          <div className="service-grid">
            <div className="service-item">
              <CarFront size={25} />
              <h3>Car Service</h3>
              <p>Maintenance and repairs</p>
            </div>

            <div className="service-item">
              <Bike size={25} />
              <h3>Bike Service</h3>
              <p>Inspection and repairs</p>
            </div>

            <div className="service-item">
              <CalendarDays size={25} />
              <h3>My Bookings</h3>
              <p>Manage appointments</p>
            </div>
          </div>
        </section>
                <CustomerRegistration />
                <MyBookings />

        <footer>
          <ShieldCheck size={15} />
          Your vehicle information is handled securely.
        </footer>
      </main>
    </div>
  );
}

export default Home;