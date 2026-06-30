<template>

  <div class="document-print card flex justify-center">
      <!--<Textarea v-model="formattedNote" autoResize rows="25" cols="100"/> editorStyle="height: 320px" @selection-change="userSelect"
    <Editor v-model="formattedNote" editorStyle="height: 320px" /> {{ formattedNote }}-->
    {{ processedData }}
  </div>

  <div class="flex justify-start">
      <Button type="button" label="Erase" @click="eraseBtnClick"></Button>
      <Button type="button" label="Download" @click="downloadBtnClick"></Button>
  </div>

  <div class="flex justify-end">
      <Button type="button" label="Close" @click="closeDialog"></Button>
  </div>
</template>
<style scoped>
  .document-print,
  .document-print *{
    visibility: visible !important;
    white-space: pre-wrap;
  }
</style>

<script setup>
import { watchEffect,inject, onMounted,ref, computed } from 'vue';
//import Fieldset from 'primevue/fieldset';
const emit = defineEmits(['erase', 'download'])

const dialogRef = inject('dialogRef');

const closeDialog = () => {
  //console.log("closeDialog with ",processedData.value)
  dialogRef.value.close(); //also need to have close() method on parents or borks
}

const processedData = ref('');

const formattedNote = computed(() => processedData.value.replace(/\n/g, '<br />')) 

//onMounted(() => {
  //console.log("onMounted",processedData)
//  const params = dialogRef.value.data;
//  console.log("onMounted",params)

//  processedData.value = params?.textDocument
//})

watchEffect(() => { 
  const params = dialogRef.value.data;
  //console.log("watchEffect",params)

  processedData.value = params?.textDocument
})

function eraseBtnClick() {
    emit('erase', {user: 'primsfsetime'});
}

function downloadBtnClick() {
    emit('download', {user: 'primetdfdfime', data:processedData.value});
}

</script>