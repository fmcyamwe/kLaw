
<template>
    <div class="card flex justify-center">
        <!--<Toast />-->
        <SplitButton 
        :model="allItems" 
        :label="label" 
        outlined 
        raised 
        @click="onAction" 
        pt:root="bg-teal-500 hover:bg-teal-700 active:bg-teal-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
        severity="contrast" />
        <!--huh those pt values work!-->
    </div>
</template>

<script setup>

import { ref, watchEffect } from 'vue';

const passed = defineProps({
    itemActions: Array,
    aLabel:String,
})

const emit = defineEmits(['doAction'])

const allItems= ref()
const label = ref('')

watchEffect(() => {
  //console.log("watchEffect::aSplitBtn", passed)
  allItems.value = passed?.itemActions
});
watchEffect(() => {
  //console.log("watchEffect::aSplitBtn", passed)
  label.value = passed?.aLabel
});

const onAction = () => {
    emit('doAction')
};
</script>
