<template>
  <div><!--ouf was taking too much space with 
    class="min-h-screen w-full bg-[#F0F0E8] flex justify-center items-start py-12 px-4 md:px-8"-->
    
    <h1>Where ?</h1>
    <p>
      <Button
        :label="label"
        icon="pi pi-search"
        unstyled
        pt:root="bg-teal-500 hover:bg-teal-700 active:bg-teal-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
        pt:label="text-white font-bold text-lg"
        pt:icon="text-white text-xl"
        @click="onClick"
      /><!--="Search"-->
    </p>   
  </div>
</template>

<style scoped></style>

<script>
import { defineComponent, ref } from 'vue';


export default defineComponent({
  name: 'simpleBtn',
  props: {
    label: {
      type: String,
      required: true,
    },
    onClick: {
      type: Function,
      required: true,
    },
    disabled: {
      type: Boolean,
      default: false,
    },
    className: {
      type: String,
      default: '',
    },
  },
  setup(props) {
    const isOpen = ref(false);
    const containerRef = ref(null);
    const buttonRef = ref(null);
    const menuId = `dropdown-menu-${Math.random().toString(36).substring(2, 9)}`; // Unique ID generation


    return {
      //anything?
    };
  }
});
</script>