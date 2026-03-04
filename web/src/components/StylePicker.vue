<template>
  <div>
    <label class="block text-sm text-gray-400 mb-2">Style</label>
    <div class="flex gap-2">
      <button
        v-for="opt in options"
        :key="opt.value"
        class="flex-1 px-3 py-2 rounded-lg border-2 text-sm transition-colors"
        :class="store.style === opt.value
          ? 'border-orange-500 bg-gray-800'
          : 'border-gray-700 bg-gray-800/50 hover:border-gray-500'"
        @click="store.style = opt.value"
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
  { value: 'inlay', label: 'Inlay', desc: 'Text flush with base' },
  { value: 'raised', label: 'Raised', desc: 'Text on top of base' },
  { value: 'engraved', label: 'Engraved', desc: 'Text carved into base' },
]
</script>
