<template>
  <div class="card flex justify-center">
      <Fieldset legend="Header" :toggleable=visible>
          <p class="m-0">
              {{ showData }}
          </p>
      </Fieldset>
  </div>
</template>
<style scoped></style>

<script>
import { defineComponent } from 'vue';

export default defineComponent({
  name: 'simpleField',
  props: {
    showData: {
      type: String,
      required: true,
    },
    visible:{
      type: Boolean,
      required: true,
    }
  },
  setup(){

    return {

    };
  }
});
</script>