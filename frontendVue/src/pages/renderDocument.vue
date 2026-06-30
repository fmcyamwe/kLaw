<template>
  <!-- Via <component />
  <component :is="vnode">Hi</component> -->

  <!-- Or directly as element -->
  <vnode />
  <!--<vnode>Hi</vnode>-->
</template>

<style module="classes">
  .red {
    color: red;
  }
  .bar,
  .bar *{
    visibility: visible !important;
  }
</style>


<script setup>
import { h, useCssModule } from 'vue'

const classes = useCssModule('classes') //useCssModule() //default returns classes for <style module> 
//// named, returns classes for <style module="classes">
//useCssModule('classes') //prolly shouldnt assign to a variable? >>actually have to in order to access it below 

const vnode = h(
  'div', // type
  { id: 'foo', class: classes.bar , onClick: () => {console.log("WOAHHH")} }, // props
  [//'bar'
    /* children array can contain mixed vnodes and strings */
    'hello',
    h('span', 'hello'),
    //<p :class="classes.red">red</p>
    h('p', {class: classes.red, innerHTML: 'bruuuh'})
  ]
)
</script>
