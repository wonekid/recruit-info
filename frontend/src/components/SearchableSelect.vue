<template>
  <div ref="rootRef" class="search-select">
    <button type="button" class="search-select-trigger" :class="{ open }" @click="toggle">
      <span class="search-select-value" :class="{ placeholder: !displayLabel }">
        {{ displayLabel || allLabel }}
      </span>
      <span class="search-select-arrow">▾</span>
    </button>
    <div v-if="open" class="search-select-panel">
      <input
        ref="searchInputRef"
        v-model="query"
        class="input search-select-input"
        :placeholder="searchPlaceholder"
        @keydown.enter.prevent="selectFirst"
        @keydown.esc.stop="close"
      />
      <ul class="search-select-list">
        <li
          v-if="allowClear && !query"
          class="search-select-item"
          :class="{ active: !modelValue }"
          @click="select('')"
        >
          {{ allLabel }}
        </li>
        <li
          v-for="opt in displayOptions"
          :key="String(opt.value)"
          class="search-select-item"
          :class="{ active: opt.value === modelValue, free: opt.free }"
          @click="select(opt.value)"
        >
          {{ opt.label }}
        </li>
        <li v-if="displayOptions.length === 0" class="search-select-empty">无匹配选项</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps({
  modelValue: { type: String, default: '' },
  options: { type: Array, default: () => [] },
  allLabel: { type: String, default: '全部' },
  searchPlaceholder: { type: String, default: '输入关键字搜索' },
  allowClear: { type: Boolean, default: true },
  // 允许直接以输入的关键字作为模糊筛选条件
  allowFreeInput: { type: Boolean, default: true },
})
const emit = defineEmits(['update:modelValue'])

const rootRef = ref(null)
const searchInputRef = ref(null)
const open = ref(false)
const query = ref('')

const normalizedOptions = computed(() =>
  props.options.map((item) =>
    typeof item === 'object' && item !== null
      ? { label: String(item.label ?? ''), value: String(item.value ?? '') }
      : { label: String(item ?? ''), value: String(item ?? '') },
  ),
)

const displayLabel = computed(() => {
  const found = normalizedOptions.value.find((item) => item.value === props.modelValue)
  return found ? found.label : (props.modelValue || '')
})

const filteredOptions = computed(() => {
  const keyword = query.value.trim().toLowerCase()
  if (!keyword) return normalizedOptions.value
  return normalizedOptions.value.filter((item) => item.label.toLowerCase().includes(keyword))
})

const displayOptions = computed(() => {
  const keyword = query.value.trim()
  const list = filteredOptions.value
  if (!props.allowFreeInput || !keyword) return list
  // 输入词与已有选项不完全相同时，提供「包含关键字」的模糊筛选项
  if (list.some((item) => item.label === keyword)) return list
  return [{ label: `包含「${keyword}」`, value: keyword, free: true }, ...list]
})

function toggle() {
  open.value = !open.value
  if (open.value) {
    query.value = ''
    nextTick(() => searchInputRef.value?.focus())
  }
}

function close() {
  open.value = false
  query.value = ''
}

function select(value) {
  emit('update:modelValue', value)
  close()
}

function selectFirst() {
  if (displayOptions.value.length > 0) {
    select(displayOptions.value[0].value)
  }
}

function handleDocumentClick(event) {
  if (open.value && rootRef.value && !rootRef.value.contains(event.target)) {
    close()
  }
}

onMounted(() => document.addEventListener('click', handleDocumentClick))
onBeforeUnmount(() => document.removeEventListener('click', handleDocumentClick))
</script>
