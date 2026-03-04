<template>
  <div>
    <label class="block text-sm text-gray-400 mb-2">Format</label>
    <div class="flex gap-2">
      <button
        v-for="opt in options"
        :key="opt.value"
        class="flex-1 px-3 py-2 rounded-lg border-2 text-sm transition-colors"
        :class="store.format === opt.value
          ? 'border-orange-500 bg-gray-800'
          : 'border-gray-700 bg-gray-800/50 hover:border-gray-500'"
        @click="store.format = opt.value"
      >
        <div class="font-medium">{{ opt.label }}</div>
        <div class="text-xs text-gray-400 mt-1">{{ opt.desc }}</div>
      </button>
    </div>
  </div>
</template>

<script setup>
import { useKeychainStore } from '../stores/keychain'

const store = useKeychainStore()

const options = [
  { value: '3mf', label: '3MF', desc: 'Multi-material' },
  { value: 'stl', label: 'STL', desc: 'Single material' },
]
</script>
