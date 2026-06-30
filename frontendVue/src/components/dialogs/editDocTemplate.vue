<template>
  <div class="card flex justify-center">
      <Fieldset legend="Header" :toggleable="true">
          <p v-for="item in processedData" >
              {{ item }}
          </p>
          <Divider />
      </Fieldset>
  </div>

  <div class="flex justify-start">
      <Button type="button" label="Cancel" @click="buttonClick"></Button>
      <Button type="button" label="Save" @click="saveButtonClick"></Button>
  </div>

  <div class="flex justify-end">
      <Button type="button" label="Close" @click="closeDialog"></Button>
  </div>
</template>
<style scoped></style>

<script setup>
import { defineComponent,inject, onMounted,ref } from 'vue';
//import Fieldset from 'primevue/fieldset';
const emit = defineEmits(['cancel', 'save'])

//export default defineComponent({
  //name: 'editDocTemplate',
  //:::actually having props on component that will be dialog is bad as they need to be set right at rendering but they are passed in from parent invoke!!
  /*props: {
    processedData: { 
      type: String, //should be array
      required: true,//making this requiered causes much wahala!!
    },
    clickAction: {
      type: Function,
      required: false,
    },
    processedObject: {
      type: Object,
      required: false,
    },
  },*/
  //setup() {
    const dialogRef = inject('dialogRef');

    const closeDialog = () => {
      //console.log("closeDialog with ",processedData.value)
      dialogRef.value.close(); //also need to have close() method on parents or borks
    }

    const processedData = ref([]);

    onMounted(() => {
      //console.log("onMounted",processedData)
      const params = dialogRef.value.data;
      console.log("onMounted",params)

      //processedData.value = params.processedData >>nope borks...cause it's a prop!
      processedData.value = [...params?.allFields] 
      //for (const [key, value] of Object.entries(processedData)) {
      //  console.log(`${key}: ${value}`);
      //}
    })

    function buttonClick() {
        emit('cancel', {user: 'primsfsetime'});
    }

    function saveButtonClick() {
        emit('save', {user: 'primetdfdfime'});
    }

    /*return {
      aTest:"asdfasdf",
      processedData,
      closeDialog
    }*/
  //},
//})

</script>