/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#0a0a0a',
        surface: '#121212',
        border: '#1f1f1f',
        accent: '#00ff9c',
        warn: '#ffb000',
        error: '#ff3b5c',
        muted: '#666666',
        ink: '#c8c8c8',
      },
      fontFamily: {
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
        display: ['"VT323"', '"JetBrains Mono"', 'monospace'],
      },
      letterSpacing: {
        label: '2px',
      },
      borderRadius: {
        sharp: '2px',
      },
    },
  },
  plugins: [],
};
