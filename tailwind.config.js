/** Tailwind do portfólio — pronto para um projeto Django/Wagtail.
 *  O content lista só as pastas do projeto, para não varrer o .venv e o design/. */
module.exports = {
  content: [
    './templates/**/*.html',
    './core/**/*.py', './home/**/*.py', './projects/**/*.py', './blog/**/*.py',
    './static/js/**/*.js',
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
