import { watch } from 'vue'

let styleEl = null

export function useFontLoader(fonts) {
  watch(fonts, (list) => {
    if (!list.length) return

    if (!styleEl) {
      styleEl = document.createElement('style')
      document.head.appendChild(styleEl)
    }

    styleEl.textContent = list
      .map(
        (name) => `
@font-face {
  font-family: '${name}';
  src: url('/api/fonts/${name}.ttf') format('truetype');
  font-display: swap;
}`
      )
      .join('\n')
  }, { immediate: true })
}
