import { useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export default function Transcript({ transcripts }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [transcripts]);

  return (
    <div className="w-full h-64 p-6 glass-panel overflow-y-auto custom-scrollbar relative">
      <div className="flex flex-col gap-4">
        <AnimatePresence>
          {transcripts.map((t) => (
            <motion.div
              key={t.id}
              initial={{ opacity: 0, x: t.role === 'user' ? -20 : 20 }}
              animate={{ opacity: 1, x: 0 }}
              className={`flex flex-col ${t.role === 'user' ? 'items-start' : 'items-end'}`}
            >
              <span className="text-[10px] font-mono text-jarvis-blue/50 uppercase tracking-widest mb-1">
                {t.role === 'user' ? 'User Input' : 'Vivu Core'}
              </span>
              <div 
                className={`max-w-[80%] px-4 py-2 rounded-lg text-sm leading-relaxed
                  ${t.role === 'user' 
                    ? 'bg-white/5 text-gray-300 border border-white/10' 
                    : 'bg-jarvis-blue/10 text-jarvis-blue border border-jarvis-blue/20'
                  }`}
              >
                {t.text}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
