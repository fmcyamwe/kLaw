<template>
    <div class="card flex justify-center">
        <SelectButton v-model="val" :options="options" @change="doSomething"/>
    </div>
</template>

<script>

import { ref, defineComponent } from 'vue';

//const options = ref(['One-Way', 'Return']);

export default defineComponent ({
  name: 'optionsSelectBtn',
  props: {
    //textLabel: String,
    isDisabled:{
      type: Boolean,
      default: false
      ////required: true,
    },
    options: {
      type: Array,
      required: true,
    },
    //doBtnAction as prop or emits below is enough?
    //yeah emits below not enough so have to use props
    //doBtnActions:{
    //  type: Function,
    //}
  },
  emits: ['doBtnAction'],
  /*emits: [
    'doBtnAction'
  ],
  methods: {
    onClicked () {
      this.$emit('doBtnAction') //.prevent added on click -->
    }
  }*/
  setup(props, { emit }) {//props
    const val= ref('One-Way');
    //toAdd something to do with props.options
    function doSomething(e) {
      console.log("doSomething...gonna emit", val.value, e)
      //this.$emits('doBtnAction', val.value) >>borks using this form
      emit('doBtnAction', val.value)
    }
    return {
      val,
      doSomething
    }
  }
})
</script>

<style scoped></style>