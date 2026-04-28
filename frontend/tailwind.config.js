/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        jarvis: {
          blue: '#00d2ff',
          dark: '#050a15',
          glow: 'rgba(0, 210, 255, 0.5)'
        }
      },
      animation: {
        'spin-slow': 'spin 8s linear infinite',
        'spin-slow-reverse': 'spin 12s linear infinite reverse',
        'pulse-glow': 'pulseGlow 2s ease-in-out infinite'
      },
      keyframes: {
        pulseGlow: {
          '0%, 100%': { boxShadow: '0 0 15px rgba(0, 210, 255, 0.3)' },
          '50%': { boxShadow: '0 0 35px rgba(0, 210, 255, 0.8)' }
        }
      }
    },
  },
  plugins: [],
}
