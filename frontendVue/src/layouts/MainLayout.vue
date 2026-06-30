<template>
  <router-view /><!--for nested children of this layout-->
</template>


<script>
import { defineComponent } from 'vue' 

export default defineComponent({
  name: 'MainLayout',
  setup() {
    return {
      greeting: 'Hello World!'
      //todo: should prolly have some stuff here that are used by child views?
    }
  }
})

</script>


