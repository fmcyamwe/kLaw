<template>
  <div class="card flex justify-center">
      <ToggleButton v-model="checked" class="w-24" onLabel="On" offLabel="Off" />
  </div>
</template>

<script setup>
  import { ref } from 'vue';

  const checked = ref(false);
  //todo** pass in props and emits
</script>