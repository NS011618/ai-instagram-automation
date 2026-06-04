/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        'space-950': '#020408',
        'space-900': '#040810',
        'space-800': '#0a1020',
        'space-700': '#0f1a30',
        'space-600': '#162040',
        'electric-blue': '#38bdf8',
        'electric-purple': '#a78bfa',
        'electric-cyan': '#22d3ee',
        'electric-green': '#34d399',
        'glow-blue': 'rgba(56,189,248,0.15)',
        'glow-purple': 'rgba(167,139,250,0.15)',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
        'float': 'float 6s ease-in-out infinite',
        'scan': 'scan 4s linear infinite',
      },
      keyframes: {
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(56,189,248,0.3)' },
          '100%': { boxShadow: '0 0 20px rgba(56,189,248,0.7), 0 0 40px rgba(56,189,248,0.3)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-8px)' },
        },
        scan: {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100vh)' },
        },
      },
      backdropBlur: {
        xs: '2px',
      },
    },
  },
  plugins: [],
}
