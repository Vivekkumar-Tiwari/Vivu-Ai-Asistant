import { motion } from 'framer-motion';

export default function Visualizer({ status }) {
  
  // Animation states based on Vivu's status
  const getOuterRingProps = () => {
    switch(status) {
      case 'thinking': return { rotate: 360, scale: 1.1, borderColor: 'rgba(0, 210, 255, 0.8)', transition: { duration: 1.5, repeat: Infinity, ease: 'linear' } };
      case 'speaking': return { rotate: 360, scale: [1, 1.2, 1], borderColor: 'rgba(0, 210, 255, 1)', transition: { duration: 1, repeat: Infinity } };
      case 'listening': return { rotate: 360, scale: 1, borderColor: 'rgba(0, 210, 255, 0.3)', transition: { duration: 10, repeat: Infinity, ease: 'linear' } };
      default: return { rotate: 0, scale: 0.9, borderColor: 'rgba(0, 210, 255, 0.1)' };
    }
  };

  const getInnerCoreProps = () => {
    switch(status) {
      case 'thinking': return { scale: [0.8, 1, 0.8], opacity: 0.8, transition: { duration: 1.5, repeat: Infinity } };
      case 'speaking': return { scale: [1, 1.5, 1], opacity: 1, boxShadow: '0 0 60px rgba(0,210,255,0.8)', transition: { duration: 0.5, repeat: Infinity } };
      case 'listening': return { scale: [1, 1.05, 1], opacity: 0.5, transition: { duration: 2, repeat: Infinity } };
      default: return { scale: 0.8, opacity: 0.2 };
    }
  };

  return (
    <div className="relative w-64 h-64 flex items-center justify-center">
      
      {/* Outer Dashed Ring */}
      <motion.div 
        animate={getOuterRingProps()}
        className="absolute w-full h-full rounded-full border-2 border-dashed border-jarvis-blue/30"
      />

      {/* Middle Ring */}
      <motion.div 
        animate={getOuterRingProps()}
        style={{ animationDirection: 'reverse' }}
        className="absolute w-4/5 h-4/5 rounded-full border border-jarvis-blue/20 flex items-center justify-center"
      >
        <div className="w-full h-full rounded-full border-t-2 border-jarvis-blue/50" />
      </motion.div>

      {/* Center Core */}
      <motion.div 
        animate={getInnerCoreProps()}
        className="relative w-24 h-24 bg-jarvis-blue/20 rounded-full blur-[2px] shadow-[0_0_30px_rgba(0,210,255,0.4)] flex items-center justify-center"
      >
        <div className="w-12 h-12 bg-jarvis-blue/40 rounded-full blur-[4px]" />
      </motion.div>

    </div>
  );
}
