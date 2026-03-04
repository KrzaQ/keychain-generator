<template>
  <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
    <button
      v-for="font in store.fonts"
      :key="font"
      class="text-left p-4 rounded-lg border-2 transition-colors"
      :class="font === store.selectedFont
        ? 'border-orange-500 bg-gray-800'
        : 'border-gray-700 bg-gray-800/50 hover:border-gray-500'"
      @click="store.selectedFont = font"
    >
      <div
        class="text-2xl mb-2 truncate"
        :style="{ fontFamily: `'${font}'` }"
      >
        {{ store.text || 'Preview' }}
      </div>
      <div class="text-xs text-gray-400">{{ font }}</div>
    </button>
  </div>
</template>

<script setup>
import { useKeychainStore } from '../stores/keychain'

const store = useKeychainStore()
</script>
