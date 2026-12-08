/** Tailwind do portfólio — pronto para um projeto Django/Wagtail.
 *  Ajuste "content" para onde ficam seus templates. */
module.exports = {
  content: [
    './templates/**/*.html',
    './**/templates/**/*.html',
    './static/js/**/*.js',
    './**/*.py', // classes usadas em blocos do Wagtail (StreamField), se houver
  ],
  theme: {
    extend: {
      colors: {
        ink: '#161616',
        panel: '#1E1E1E',
        raised: '#262626',
        line: '#2E2E2E',
        snow: '#F5F5F5',
        mist: '#A3A3A3',
        accent: { DEFAULT: '#F59E0B', soft: '#FBBF24' },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        display: ['"Plus Jakarta Sans"', 'Inter', 'ui-sans-serif', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      maxWidth: { site: '76rem' },
    },
  },
  plugins: [],
};
