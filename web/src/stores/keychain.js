import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useKeychainStore = defineStore('keychain', () => {
  const fonts = ref([])
  const loading = ref(false)

  async function fetchFonts() {
    const res = await fetch('/api/fonts')
    fonts.value = await res.json()
  }

  return { fonts, loading, fetchFonts }
})
