<template>

  <div class="card flex justify-center">
      <!--<Textarea v-model="formattedNote" autoResize rows="25" cols="100"/> editorStyle="height: 320px" @selection-change="userSelect"-->
    <Editor v-model="formattedNote" editorStyle="height: 320px" />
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
import { watchEffect,inject, onMounted,ref, computed } from 'vue';
//import Fieldset from 'primevue/fieldset';
const emit = defineEmits(['cancel', 'save'])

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

watchEffect(() => { //huh works
  const params = dialogRef.value.data;
  //console.log("watchEffect",params)

  processedData.value = params?.textDocument
})

function buttonClick() {
    emit('cancel', {user: 'primsfsetime'});
}

function saveButtonClick() {
    emit('save', {user: 'primetdfdfime', data:processedData.value});
}

</script>