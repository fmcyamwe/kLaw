<template>
  <div class="card flex justify-center">
      <Select 
      v-model="currentFile" 
      :options="availableFiles" 
      showClear 
      optionLabel="name" 
      placeholder="Select a File" 
      class="w-full md:w-56"
      @change="fileChanged">
        <template #value="slotProps">
          <div v-if="slotProps.value" class="flex items-center">
              <!--<img :alt="slotProps.value.label" src="https://primefaces.org/cdn/primevue/images/flag/flag_placeholder.png" :class="`mr-2 flag flag-${slotProps.value.code.toLowerCase()}`" style="width: 18px" />-->
              <div>{{ slotProps.value.name + 'a'}} </div>
          </div>
          <span v-else>
              {{ slotProps.placeholder }}
          </span>
        </template>
        <template #option="slotProps">
            <div class="flex items-center">
                <!---<img :alt="slotProps.option.label" src="https://primefaces.org/cdn/primevue/images/flag/flag_placeholder.png" :class="`mr-2 flag flag-${slotProps.option.code.toLowerCase()}`" style="width: 18px" />-->
                <div>{{ slotProps.option.name + "e"}}</div>
            </div>
        </template>
      </Select>
  </div>

  <div>
    <Editor v-model="valueEditor" editorStyle="height: 320px" /><!--@selection-change="userSelect" @value-change="onValueChange" @text-change="onTextChange"-->
  </div>

  <div v-if="showBtnOption" class="q-pa-md">
    <Button
      label="Fetch"
      icon="pi pi-search"
      pt:root="bg-teal-500 hover:bg-teal-700 active:bg-teal-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
      pt:label="text-white font-bold text-lg"
      pt:icon="text-white text-xl"
      @click="doFetchTemplate"
    />
  </div>

  <!--<template v-for="field in editFields" :key="field">
    <simpleField :showData="field" :visible="true" />
  </template> ouff rangeError below when forgot to add .length smh...but too many calls during rendering!!-->
  <!--<div v-if="computedEFs.length > 0" class="card flex justify-center"> (el) => { editTemplateVals()}-->

  <!--<div v-if="bas > 0" class="card flex-wrap justify-center">
    <!--<pickList :editFields="computedEFs" :originalTemplate="templateObject" /> gives out too many errors!
    <template v-for="field in editVals" :key="field"> 
      <simpleField :showData="field" :visible="true" />
    </template>-->

    <!--bon invalid props as expects array...too hannoying to work with...or was it my bad not passing in array of objects? >>bof even with tree below still borks smh
    <myPickList :editFields="editFields"/> promising but lotsa warnings
    <pickyList :editFields="editVals"/>

    <myListBox :editFields="[...tree]" @submit="onSaveTemplate" /> yeeeyuh
  </div> -->
  <div v-if="bas > 0" class="card">
    <aStepper :editFields="[...tree]" :showDoneBtn= "showDoneBtn" @saveFields="" @saveCompletedFields="onSaveTemplate"/>
  </div>
   

</template>
<style scoped></style>

<script>
import { defineComponent,ref, computed, onBeforeMount, defineAsyncComponent, watchEffect} from 'vue';
import Editor from 'primevue/editor';
import { useDialog } from 'primevue/usedialog';

import { getMDFiles,getFileTemplate } from '../lib/api/document';
import simpleField from '../components/ui/simpleField.vue';
//import pickyList from '../components/ui/pickyList.vue';
//import myPickList from '../components/ui/myPickList.vue';
//import myListBox from '../components/ui/myListBox.vue'; //used in aStepper component 
import aStepper from '../components/workflow/aStepper.vue'

export default defineComponent({
  name: 'previewFilePage',
  components:{ //this when gonna render in template above methink..toTest**
    //editDocTemplate: defineAsyncComponent(() => import('./editDocTemplate.vue')),
    simpleField,
    //pickyList,
    //myPickList //just in case tho no needed to do this? > yup 
  },
  setup() {
    const valueEditor = ref('');
    const mdFiles = ref();
    const currentFile = ref();
    const templateObject = ref({}); //was null but better to make it object for checks?
    
    const editTemplateId = ref('')

    const availableFiles = ref([]);

    const showBtnOption = ref(false)
    const dialog = useDialog();
    const bas = ref(0)
    const editVals = ref() //make it ref tho? >> yup
    const tree = ref()
    const newTree = ref()
    const showDoneBtn = ref(false)

    const editTemplateDialog = defineAsyncComponent(() => import('@/components/dialogs/editDocTemplate.vue'))
    //could the editTemplateDialog be in return? >>prolly need to?
    
    onBeforeMount(()=> {
      //console.log("onBeforeMount")
      //request work but those reactivity crap smh..umm was cause of using onMounted ? or not pushing to another ref(variable)?
      getMDFiles(true).then(
          result => {
            //console.log("YEEEYUH",result.length); 
            result.forEach(item => {
              availableFiles.value.push({ name: item.filename || '', content: item.content, fileId: item.document_id })
            })

            mdFiles.value = [...result]
          }, 
          error => console.log("Boooh >> getMDFiles error",error)
      ) 
    })

    watchEffect(() => {
       // score.value = reset()
       //bas.value = computedEFs.value //editTemplateVals().length
       tree.value = constructTemplateFields()
    })

    watchEffect(() => { //bon too fast that it runs into null errors .>>oh was actually my bad returning null lol
      bas.value = tree.value.length 
      console.log("doFetchTemplate...watchEffect", tree.value.length) 

    })
    
    function fileChanged(ev){
      //console.log("fileChanged")//,ev.value, currentFile.value)
      valueEditor.value = ev?.value?.content ?? "" // to show contents for now...could add more option as needed
      
      if(ev?.value && ev.value?.fileId){
        //console.log("fileChanged..gon do a getDocumentFile",mdFiles.value)

        //get the processed template of single document...ToReview** does lots of api calls on change!!!>>prolly best do the call on btn click instead!! so moved to 
        /////add guardrail in case no fileId || show differnt btn to generate it?..todo** 
        showBtnOption.value = true
        editTemplateId.value = ev.value?.fileId

        /*getFileTemplate(ev.value?.fileId).then(
          result => { 
            console.log("YEEEYUH",result.processed_data) //!== null)
            showBtnOption.value = true
            templateObject.value = result.processed_data
          },
          error => console.log("Boooh",error)
        ) */      
      } else {//reset
        
        showBtnOption.value = false
        templateObject.value = null //{} >>prolly better to set back to null ? 
        editTemplateId.value = ''
        bas.value = 0
      }
    }

    function reset() {
      console.log("reset invoked!")
    }

    function constructFilledTemplate() {
      console.log("constructFilledTemplate...called")
      let e = {}
      if (newTree.value == null || Object.keys(newTree.value).length === 0) { return {} } 
      
      for (let key in newTree.value ) {
        e[key] = newTree.value[key];
      }
      //let clone = Object.assign({}, user);

      console.log("constructFilledTemplate...",e)
      return {...e}
    }
    
    function constructTemplateFields() {
      console.log("constructTemplateFields...called")
      let e = []

      if (templateObject.value == null || Object.keys(templateObject.value).length === 0) { return [] } //umm null?

      for (const [key, value] of Object.entries(templateObject.value)) { //bon array of objects...smh

        e.push({
          index:key,
          field:value
        })
      }

      return e
    }
    //const computedEditFields = computed(() => { 
    // //bon complains about above style in setup smh.
    // // //..trying as function...prolly better as not cached...gets invoked a lot tho...
    function computedEditFields(from) { //umm yup cant use .value duh, from.value
      console.log("computedEditFields...called?",from);
      //should update when templateObject does...nope gotta be invoked
      //// does get invoked when done in a computed field that is used during template render!!
      let e = []

      if (from == null || Object.keys(from).length === 0) { return [] }

      for (const [key, value] of Object.entries(from)) {
        //console.log(`${key}: ${value}`);
        //editFields.value.push(`${key} : ${value}`)
        e.push(`${key} : ${value}`)
      }
      //just before also change editFields...updates? ...bof complains...cause of spreading? nope still does.. 
      //editFields.value = e
      return e
    }//)
    
    //const computedEFs = computed(() => computedEditFields()) 
    //seems better to invoke during template render...gotta add check tho that templateObject is not empty
    ////learning:: invoked too often
    
    //const editTemplateVals = (() => computedEditFields()) //just to see..def better than computed above

    async function fetchFileTemplate(id) {
      return getFileTemplate(id).then( //prolly better to pass value instead of defaulting to >> editTemplateId.value 
          result => { 
            console.log("YEEEYUH",result.processed_data == null)
            //showBtnOption.value = true
            templateObject.value = result.processed_data
            //computedEditFields() //bon just invoke to populate immediately...solves lotsa issues esti 
            return true
          },
          error => {
            console.log("Boooh",error)
            showBtnOption.value = false
            editTemplateId.value = '' //toReview this as user would need to change to select a different file..
            return false
          }
        )
        //ouff gotta return at the top too or get inside value from .then aint passed back smdh
    }

    async function doFetchTemplate() {
      console.log("doFetchTemplate of >>", editTemplateId.value); 
      //todo** check that not null!! and potentially show other action btns!
      
      //await for stuff below def needed...OR add timeout? meh await better!--but any issue making the whole function async?
      //gaaah stupid JS event loop with stuff that dont have priority smh
      //let completed = await fetchFileTemplate(editTemplateId.value) //prolly better.. 
      // //instead of using .then where dialog is invoke and computedEFs borks too
      let completed = (await fetchFileTemplate(editTemplateId.value)).valueOf() /*.then(
        result => {
          //const a = computedEFs
          //console.log("fetchFileTemplate >> doFetchTemplate >>result..dialooog",result,a.length)
          dialog.open(editTemplateDialog, {
            //processedData: 'primetidme', //prop passed here? >> nope
            //processedObject: templateObject.value, //idem as above
            data: {
              allFields: [...a],//def not proper to use [...computedEFs] and borks as >> computedEFs is not iterable
            },
            //processedObject:templateObject.value,
            //processedData:"sdfs",//toSee if can access these? >> nope 
          });
        },
        error => {
          console.log("Boooh :( fetchFileTemplate >> doFetchTemplate >>",error)
        }
      )*/

      if(completed) {//sheesh works with .valueOf() above smdh 
        //const a = computedEFs.value   // gaah dont forget .value
        //const b = computedEditFields() //just do straight call tho //editTemplateVals() //works!

        //tree.value = constructTemplateFields() //testin moving in watcher

        //bas.value = tree.value.length //b.length //just set it here for triggering
        console.log("doFetchTemplate...after", tree.value.length) 

        /*dialog.open(editTemplateDialog, {
          //processedData: 'primetidme', //prop passed here? >> nope
          //processedObject: templateObject.value, //idem as above
          data: {
            allFields:[...b],
          },
          onClose: () => { //opt
            console.log("editTemplateDialog...closed!") // no use for opt BUT could be useful later 
            bas.value = 0
            editVals.value = null
          },
          emits: { //does it close the dialog? >>nope! 
            onCancel: (e) => {
                console.log(e);  // {user: 'primetime'}
            },
            onSave: (e) => {
                console.log(e);  // {user: 'primetime'}
            }
          }
          //processedObject:templateObject.value,
          //processedData:"sdfs",//toSee if can access these? >> nope 
        });*/
      }

      //const a = computedEFs //computedEditFields() //worked buut with racing issues!
      //console.log("doFetchTemplate...after", a.length, completed)

      //hmm think this was the cause of too many issues as have to be executed after fetchFileTemplate() is completed
      //could check the completed==true OR place in .then ? >>better in .then...OR just remove it coliiiis!
      /*dialog.open(editTemplateDialog, {
        //processedData: 'primetidme', //prop passed here? >> nope
        //processedObject: templateObject.value, //idem as above
        data: {
          allFields: [...computedEFs]//[...a],
        },
        //processedObject:templateObject.value,
        //processedData:"sdfs",//toSee if can access these? >> nope 
      });*/
    }
    function userSelect(ev){ // event: EditorSelectionChangeEvent
      //when user does a text selection? >>yup tho click inside trigger this too...
      // //just returns a range of the selection NOT the selected text(prolly would have to calculate selected text from that)...sigh
      console.log("userSelection text?", ev)
    }

    function onValueChange(valueString){ // prolly when loading new files? >>nope same as onTextChange below
      console.log("onValueChange...", valueString)
    }

    function onTextChange(ev){ // event: EditorTextChangeEvent
      console.log("onTextChange...", ev) // prolly same as valueChange? >> yup
    }
    function onSaveTemplate(items){
      console.log("onSaveTemplate...got triggered",items)
      //now merge back or leave them
      newTree.value = {...items}

      //then something...
      let a = constructFilledTemplate()

      let b = computedEditFields(a)

      showDoneBtn.value = b.length > 0

      /* naaah on the dialog
      dialog.open(editTemplateDialog, {
        //processedData: 'primetidme', //prop passed here? >> nope
        //processedObject: templateObject.value, //idem as above
        data: {
          allFields:[...b],
        },
        onClose: () => { //opt
          console.log("editTemplateDialog...closed!") // no use for opt BUT could be useful later 
          bas.value = 0
          editVals.value = null
        },
        emits: { //does it close the dialog? >>nope! 
          onCancel: (e) => {
              console.log(e);  // {user: 'primetime'}
          },
          onSave: (e) => {
              console.log(e);  // {user: 'primetime'}
          }
        }
        //processedObject:templateObject.value,
        //processedData:"sdfs",//toSee if can access these? >> nope 
      });*/

    }

    return { 
      currentFile,
      mdFiles,
      availableFiles,
      valueEditor,
      showBtnOption,
      fileChanged,
      //b:editTemplateVals(),//lose reactivity tho..
      editVals,
      bas,
      tree,
      doFetchTemplate,
      //computedEFs, //too hannoying
      templateObject,
      editTemplateDialog,
      onSaveTemplate,
      showDoneBtn
      //below to test editor edits and see which fires
      //userSelect,
      //onValueChange,
      //onTextChange
    }
  },
})

</script>