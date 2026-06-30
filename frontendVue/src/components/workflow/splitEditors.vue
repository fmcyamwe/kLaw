<template>

  <SpeedDial v-if="showSpeedDial" 
  :model="smolAct" 
  :radius="80" 
  type="semi-circle" 
  direction="right" 
  style="position: absolute; top: calc(50% - 2rem); left: 0"
  />

  <Splitter style="height: 100%">
    <SplitterPanel :size="showPnl ? 50 : 100" class=" items-center justify-center"> 
      <Editor v-model="grrrprocessedData" editorStyle="height: 320px" @text-change="onTextChange" />
      <div v-if="showPnl" class="flex justify-start q-pa-md">
        Edit this left side to regenerate new template 
      </div>
    </SplitterPanel>
    <!--<SplitterPanel class="flex items-center justify-center"> @value-change="onValueChange"
      <Editor v-model="formattedNote" editorStyle="height: 320px"  />
    </SplitterPanel>-->
    <div v-if="showPnl">
      <SplitterPanel :size="showPnl ? 50 : 0" class="items-center justify-center"> 
        <Editor v-model="newData" editorStyle="height: 320px" />
        <div class="flex justify-start">
          <!--
            <Button type="button" label="Erase" @click="eraseBtnClick"></Button> 
            huh can use splitBtn here
          <Button type="button" label="Download" @click="downloadBtnClick"/>
          -->
          <aSplitBtn 
          :item-actions="items" 
          a-label="Clear Document" 
          @do-action="() => { emit('clear','nope') }" />
        </div>
        
      </SplitterPanel>
    </div>
    <div v-else>
      <SplitterPanel :size="0">nope</SplitterPanel>
    </div>
  </Splitter>

</template>

<style scoped>
</style>

<script setup>
import { watchEffect,inject, onMounted,ref, computed } from 'vue';

import aSplitBtn from '../ui/aSplitBtn.vue';

const passed = defineProps({
  textDocument: String,
  showFilled: Boolean,
  newData: String,
  smolSmol:Array,
})

const emit = defineEmits(['clear','erase','download'])

const processedData = ref('');
const grrrprocessedData = ref('');
const showPnl = ref(false);
const newData = ref('');

const newChanges = ref('');
const smolAct = ref();

const formattedNote = computed(() => processedData.value.replace(/\n/g, '<br />')) 

const showSpeedDial = computed(() => grrrprocessedData.value !='') //!showPnl.value is same as  newData.value == '' and shows on empty smh

function goodNote(val){ 
  return val.replace(/\n/g, '<br />')
}

watchEffect(() => { //just to get around computed write issues smh
  grrrprocessedData.value = formattedNote.value
})

watchEffect(() => {

  processedData.value = passed?.textDocument
  //gotta be in separate watchEffect as they are props!
  //showPnl.value = passed?.showFilled
  //newData.value = goodNote(passed?.newData)
})

watchEffect(() => {
  smolAct.value = passed?.smolSmol
})

watchEffect(() => {
  showPnl.value = passed?.showFilled
})

watchEffect(() => {
  newData.value = goodNote(passed?.newData)
})

const items = [
   {
      label: 'Download Document',
      icon: 'pi pi-download',
      command: () => {
          //toast.add({ severity: 'warn', summary: 'Delete', detail: 'Data Deleted', life: 3000 });
          //console.log("Download...get here?YEEE")
          //downloadBtnClick()
          emit('download', {user: 'primsfsetime'});
      }
    },
    {
      label: 'Erase Template', //just erase template fields...this the first option...
      icon: 'pi pi-eraser',
      command: () => {
          eraseBtnClick('erase')
      }
    },
    {
      separator: true
    },
    {
      label: 'Regenerate', //here is where user could made changes?
      icon: 'pi pi-pen-to-square',
      command: () => {
        eraseBtnClick('edits') 
      }
    }
  ];

function downloadBtnClick() {
  emit('download', {user: 'primsfsetime'});
}

//todo** when changed and do 'erase' ask if wanna generate templateFields again!!
function eraseBtnClick(flag) {
  if(newChanges.value == ''){ //coulda still made changes...
    //user did not make any change so send the original content to not clear whole content!
    //console.log("eraseBtnClick...huh no change eh?", newChanges.value)
    emit('erase',processedData.value.valueOf(),flag)
    //prolly not good to use .valueOf() when empty as returns object which could fail triple === check in parent?
  }else {
    emit('erase',newChanges.value.valueOf(),flag) 
  }
}

function onValueChange(valueString) { //when in uncontrolled mode?
  // >>bof no need anyway and warning that computed is readonly smh
  console.log("onValueChange...", valueString)
}

function onTextChange(ev){ // event: EditorTextChangeEvent
  //console.log("onTextChange...", ev)
  newChanges.value = ev.textValue
}

</script>