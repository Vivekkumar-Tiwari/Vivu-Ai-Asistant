import { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { Mic, Cpu, Activity, Volume2 } from 'lucide-react';
import Visualizer from './components/Visualizer';
import Transcript from './components/Transcript';

export default function App() {
  const [status, setStatus] = useState('offline');
  const [transcripts, setTranscripts] = useState([]);
  const wsRef = useRef(null);

  useEffect(() => {
    // Connect to Python WebSocket server
    const connectWS = () => {
      wsRef.current = new WebSocket('ws://localhost:8000/ws');
      
      wsRef.current.onopen = () => {
        setStatus('listening');
      };
      
      wsRef.current.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          if (data.type === 'status') {
            setStatus(data.value);
          } else if (data.type === 'transcript') {
            setTranscripts(prev => [...prev, { role: data.role, text: data.text, id: Date.now() }]);
          }
        } catch (e) {
          console.error("Failed to parse message", e);
        }
      };
      
      wsRef.current.onclose = () => {
        setStatus('offline');
        setTimeout(connectWS, 2000); // Reconnect attempt
      };
    };

    connectWS();
    return () => wsRef.current?.close();
  }, []);

  return (
    <div className="relative w-screen h-screen overflow-hidden flex flex-col items-center justify-center bg-[#050a15] font-sans">
      
      {/* Background Decor */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-jarvis-blue/10 via-[#050a15] to-[#050a15]" />
      
      {/* Top Header */}
      <div className="absolute top-8 left-0 right-0 flex justify-between px-12 z-10 font-mono text-sm tracking-widest text-jarvis-blue/70">
        <div className="flex items-center gap-2">
           <Activity size={16} className={status !== 'offline' ? 'animate-pulse text-jarvis-blue' : 'text-gray-600'} />
           <span>SYS.OP.MODE: {status.toUpperCase()}</span>
        </div>
        <div>VIVU CORE v1.0</div>
      </div>

      {/* Main HUD */}
      <div className="z-10 flex flex-col items-center gap-12 w-full max-w-4xl px-8">
        
        {/* Center Visualizer Rings */}
        <Visualizer status={status} />

        {/* Status Text */}
        <motion.div 
          animate={{ opacity: status === 'listening' ? 0.7 : 1 }}
          className="text-jarvis-blue/80 font-mono tracking-[0.3em] uppercase text-xl"
        >
          {status}
        </motion.div>

        {/* Live Transcript Panel */}
        <Transcript transcripts={transcripts} />

      </div>

    </div>
  );
}
