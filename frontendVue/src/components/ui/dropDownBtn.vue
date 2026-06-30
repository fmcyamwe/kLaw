<template>
  <div :class="`space-y-1 ${className}`" ref="containerRef">
    <label v-if="label" class="font-mono text-xs font-bold uppercase tracking-wider text-ink-soft block">
      {{ label }}
    </label>
    <p v-if="description" class="text-sm text-ink-soft">{{ description }}</p>

    <div class="relative">
      <button
        ref="buttonRef"
        type="button"
        @click="toggleDropdown"
        :disabled="disabled"
        aria-haspopup="menu"
        :aria-expanded="isOpen"
        :aria-controls="isOpen ? menuId : undefined"
        :aria-label="label"
        class="w-full flex items-center justify-between border border-black bg-white px-4 py-3 font-mono text-sm transition-all duration-150 ease-out shadow-sw-sm hover:shadow-none hover:translate-y-[2px] hover:translate-x-[2px] disabled:opacity-50 disabled:cursor-not-allowed rounded-none"
      >
        <div class="flex-1 text-left min-w-0">
          <template v-if="selectedOption">
            <div>
              <div class="font-bold text-black truncate">{{ selectedOption.label }}</div>
              <div v-if="selectedOption.description" class="text-xs text-steel-grey mt-1 font-normal truncate">
                {{ selectedOption.description }}
              </div>
            </div>
          </template>
          <template v-else>
            <span class="text-steel-grey">esti</span>
          </template>
        </div>
        <!--{{ t('common.selectOption') }}
          class="w-4 h-4 transition-transform duration-200 ml-2 shrink-0 " ${isOpen ? 'rotate-180' : '' 
           :class="chevronState" 
        -->
        <ChevronDown />
      </button>

      <div v-if="isOpen" :id="menuId" role="menu" :aria-label="label" class="absolute top-full left-0 right-0 mt-1 z-50 border border-black bg-white shadow-sw-default rounded-none">
        <div class="max-h-64 overflow-y-auto">
          <template v-for="(option, index) in options" :key="option.id">
            <button
              role="menuitemradio"
              :aria-checked="option.id === value"
              @click="handleSelect(option.id)"
              :class="`w-full px-4 py-3 text-left font-mono transition-colors duration-150 border border-black ${option.id === value ? 'bg-green-700 text-white' : 'bg-white text-black hover:bg-paper-tint'} ${index > 0 ? '-mt-[1px]' : ''} active:bg-paper-tint`"
            >
              <div class="flex items-start justify-between gap-2">
                <div class="flex-1">
                  <div class="font-bold text-sm">{{ option.label }}</div>
                  <div v-if="option.description" class="text-xs mt-1 opacity-80">{{ option.description }}</div>
                </div>
                <div v-if="option.id === value" class="text-lg font-bold mt-0.5">✓</div>
              </div>
            </button>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>
<style scoped>
/* Add any styles needed */
</style>

<script>
import { defineComponent, ref, onMounted, onBeforeUnmount, computed } from 'vue';
import  {ChevronDown} from '@lucide/vue'; 

export default defineComponent({
  name: 'dropDownBtn',
  props: {
    options: {
      type: Array,
      required: true,
    },
    value: {
      type: String,
      required: true,
    },
    onChange: {
      type: Function,
      required: true,
    },
    label: String,
    description: String,
    disabled: {
      type: Boolean,
      default: false,
    },
    className: {
      type: String,
      default: '',
    },
  },
  components: { //need this or it complains about not seeing it during render smh
    ChevronDown
  },
  setup(props) {
    const isOpen = ref(false);
    const containerRef = ref(null);
    const buttonRef = ref(null);
    const menuId = `dropdown-menu-${Math.random().toString(36).substring(2, 9)}`; // Unique ID generation

    const selectedOption = computed(() => props.options.find(opt => opt.id === props.value));

    const chevronState = computed(() => `w-4 h-4 transition-transform duration-200 ml-2 shrink-0 ${isOpen.value ? 'rotate-180' : '' }`)

    const toggleDropdown = () => {
      isOpen.value = !isOpen.value;
    };

    const handleSelect = (optionId) => {
      props.onChange(optionId);
      isOpen.value = false;
    };

    const handleClickOutside = (event) => {
      if (containerRef.value && !containerRef.value.contains(event.target)) {
        isOpen.value = false;
      }
    };

    onMounted(() => {
      if (isOpen.value) {
        document.addEventListener('mousedown', handleClickOutside);
      }
    });

    onBeforeUnmount(() => {
      document.removeEventListener('mousedown', handleClickOutside);
    });

    return {
      isOpen,
      containerRef,
      buttonRef,
      menuId,
      selectedOption,
      toggleDropdown,
      handleSelect,
      chevronState
    };
  }
});
</script>
