<template>
  <div class="border border-gray-700 rounded-lg">
    <button
      class="w-full flex items-center justify-between p-3 text-sm text-gray-300 hover:text-white transition-colors"
      @click="open = !open"
    >
      <span>Advanced Parameters</span>
      <span class="transition-transform" :class="{ 'rotate-90': open }">&#9654;</span>
    </button>

    <div v-show="open" class="p-4 pt-0 grid grid-cols-2 gap-4">
      <!-- Font size -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">
          Font size (mm)
          <label class="ml-2">
            <input type="checkbox" :checked="store.fontSize == null" @change="toggleAuto('fontSize')" class="mr-1" />
            auto
          </label>
        </label>
        <input
          type="number" step="0.5" min="1"
          :value="store.fontSize ?? ''"
          :disabled="store.fontSize == null"
          @input="store.fontSize = parseNum($event)"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm disabled:opacity-40"
        />
      </div>

      <!-- Plate thickness -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">Plate thickness (mm)</label>
        <input
          type="number" step="0.5" min="0.5"
          :value="store.plateThickness"
          @input="store.plateThickness = parseNum($event) ?? 3.0"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm"
        />
      </div>

      <!-- Border X -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">Border X (mm)</label>
        <input
          type="number" step="0.5" min="0"
          :value="store.borderX"
          @input="store.borderX = parseNum($event) ?? 4.0"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm"
        />
      </div>

      <!-- Border Y -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">Border Y (mm)</label>
        <input
          type="number" step="0.5" min="0"
          :value="store.borderY"
          @input="store.borderY = parseNum($event) ?? 3.0"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm"
        />
      </div>

      <!-- Corner radius -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">Corner radius (fraction)</label>
        <input
          type="number" step="0.05" min="0" max="0.5"
          :value="store.cornerRadiusFraction"
          @input="store.cornerRadiusFraction = parseNum($event) ?? 0.25"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm"
        />
      </div>

      <!-- Hole edge -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">Hole edge</label>
        <select
          :value="store.holeEdge"
          @change="store.holeEdge = $event.target.value"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm"
        >
          <option value="left">Left</option>
          <option value="right">Right</option>
          <option value="top">Top</option>
        </select>
      </div>

      <!-- Hole diameter -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">Hole diameter (mm)</label>
        <input
          type="number" step="0.5" min="1"
          :value="store.holeDiameter"
          @input="store.holeDiameter = parseNum($event) ?? 5.0"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm"
        />
      </div>

      <!-- Inlay depth -->
      <div>
        <label class="block text-xs text-gray-400 mb-1">
          Inlay depth (mm)
          <label class="ml-2">
            <input type="checkbox" :checked="store.inlayDepth == null" @change="toggleAuto('inlayDepth')" class="mr-1" />
            full
          </label>
        </label>
        <input
          type="number" step="0.5" min="0.2"
          :value="store.inlayDepth ?? ''"
          :disabled="store.inlayDepth == null"
          @input="store.inlayDepth = parseNum($event)"
          class="w-full bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm disabled:opacity-40"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useKeychainStore } from '../stores/keychain'

const store = useKeychainStore()
const open = ref(false)

function parseNum(event) {
  const v = parseFloat(event.target.value)
  return isNaN(v) ? null : v
}

function toggleAuto(field) {
  if (store[field] == null) {
    store[field] = field === 'fontSize' ? 10.0 : store.plateThickness
  } else {
    store[field] = null
  }
}
</script>
