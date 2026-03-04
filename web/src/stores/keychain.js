import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useKeychainStore = defineStore('keychain', () => {
  // Font list + selection
  const fonts = ref([])
  const selectedFont = ref('')
  const text = ref('')

  // Style & format
  const style = ref('inlay')
  const format = ref('3mf')

  // Geometry params (defaults match Python KeychainParams)
  const fontSize = ref(null)
  const plateThickness = ref(3.0)
  const borderX = ref(4.0)
  const borderY = ref(3.0)
  const cornerRadiusFraction = ref(0.25)
  const holeEdge = ref('left')
  const holeDiameter = ref(5.0)
  const inlayDepth = ref(null)

  // UI state
  const generating = ref(false)
  const error = ref(null)

  async function fetchFonts() {
    const res = await fetch('/api/fonts')
    fonts.value = await res.json()
    if (fonts.value.length && !selectedFont.value) {
      selectedFont.value = fonts.value[0]
    }
  }

  async function generate() {
    if (!text.value.trim()) return

    generating.value = true
    error.value = null

    const body = {
      text: text.value,
      font: selectedFont.value,
      format: format.value,
      style: style.value,
      plate_thickness: plateThickness.value,
      border_x: borderX.value,
      border_y: borderY.value,
      corner_radius_fraction: cornerRadiusFraction.value,
      hole_edge: holeEdge.value,
      hole_diameter: holeDiameter.value,
    }
    if (fontSize.value != null) body.font_size = fontSize.value
    if (inlayDepth.value != null) body.inlay_depth = inlayDepth.value

    try {
      const res = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })

      if (!res.ok) {
        const data = await res.json()
        throw new Error(data.error || `Server error ${res.status}`)
      }

      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `keychain.${format.value}`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      error.value = e.message
    } finally {
      generating.value = false
    }
  }

  return {
    fonts, selectedFont, text,
    style, format,
    fontSize, plateThickness, borderX, borderY,
    cornerRadiusFraction, holeEdge, holeDiameter, inlayDepth,
    generating, error,
    fetchFonts, generate,
  }
})
