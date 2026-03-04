<template>
  <div class="min-h-screen bg-gray-900 text-white">
    <header class="flex items-center gap-4 p-4 border-b border-gray-700">
      <img src="/kqsolutions_logo_bare.svg" alt="KQ Solutions" class="h-10" />
      <h1 class="text-xl font-bold">Keychain Generator</h1>
    </header>

    <main class="max-w-6xl mx-auto p-6 space-y-6">
      <!-- Text input -->
      <div>
        <label class="block text-sm text-gray-400 mb-2">Text</label>
        <input
          v-model="store.text"
          type="text"
          placeholder="Enter keychain text..."
          class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-lg focus:outline-none focus:border-orange-500"
        />
      </div>

      <!-- Font grid -->
      <div>
        <label class="block text-sm text-gray-400 mb-2">Font</label>
        <FontGrid />
      </div>

      <!-- Style & Format side by side -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <StylePicker />
        <FormatPicker />
      </div>

      <!-- Advanced params -->
      <AdvancedParams />

      <!-- Error -->
      <div v-if="store.error" class="text-red-400 text-sm bg-red-900/30 border border-red-800 rounded-lg p-3">
        {{ store.error }}
      </div>

      <!-- Generate button -->
      <button
        :disabled="!store.text.trim() || store.generating"
        @click="store.generate()"
        class="w-full py-3 rounded-lg font-medium text-lg transition-colors"
        :class="!store.text.trim() || store.generating
          ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
          : 'bg-orange-600 hover:bg-orange-500 text-white'"
      >
        <span v-if="store.generating">Generating...</span>
        <span v-else>Generate</span>
      </button>
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useKeychainStore } from './stores/keychain'
import { useFontLoader } from './composables/useFontLoader'
import FontGrid from './components/FontGrid.vue'
import StylePicker from './components/StylePicker.vue'
import FormatPicker from './components/FormatPicker.vue'
import AdvancedParams from './components/AdvancedParams.vue'

const store = useKeychainStore()

useFontLoader(() => store.fonts)

onMounted(() => {
  store.fetchFonts()
})
</script>
