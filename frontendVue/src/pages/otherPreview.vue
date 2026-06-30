<template>
  <div class="card flex justify-center">
    <!--<Toast />-->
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
            <!--  + 'a'<img :alt="slotProps.value.label" src="https://primefaces.org/cdn/primevue/images/flag/flag_placeholder.png" :class="`mr-2 flag flag-${slotProps.value.code.toLowerCase()}`" style="width: 18px" />-->
            <div>{{ slotProps.value.name}} </div>
        </div>
        <span v-else>
            {{ slotProps.placeholder }}
        </span>
      </template>
      <template #option="slotProps">
          <div class="flex items-center">
              <!--- + "e"<img :alt="slotProps.option.label" src="https://primefaces.org/cdn/primevue/images/flag/flag_placeholder.png" :class="`mr-2 flag flag-${slotProps.option.code.toLowerCase()}`" style="width: 18px" />-->
              <div>{{ slotProps.option.name}}</div>
          </div>
      </template>
    </Select>
  </div>

  <div class="card" :style="{ position: 'relative', height: '500px' }">
    <aSplitEditor
    :textDocument="valueEditor" 
    :showFilled= "canShowFilled"
    :newData= "valueFilled"
    :smolSmol="speedDial"
    @download="doDownload"
    @erase="doEraseOld"
    />
    <!--<Editor v-model="formattedNote" editorStyle="height: 320px" @selection-change="userSelect" />
       @value-change="onValueChange" @text-change="onTextChange"
    <SpeedDial :model="speedDial" :radius="80" type="semi-circle" direction="left" style="position: absolute; top: calc(50% - 2rem); right: 0" />-->
  </div>

  <div class="q-pa-md">
    <Button v-if="showFetchBtn" 
      label="Fetch"
      icon="pi pi-search"
      pt:root="bg-teal-500 hover:bg-teal-700 active:bg-teal-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
      pt:label="text-white font-bold text-lg"
      pt:icon="text-white text-xl"
      @click="doFetchTemplate"
    />
    <Button v-if="showGenerateBtn" 
      label="Generate"
      icon="pi pi-search"
      pt:root="bg-teal-500 hover:bg-teal-700 active:bg-teal-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
      pt:label="text-white font-bold text-lg"
      pt:icon="text-white text-xl"
      @click="generateTemplate"
    />
    <Button v-if="deleteFileBtn"
      label="Delete"
      icon="pi pi-trash"
      pt:root="bg-red-500 hover:bg-red-700 active:bg-red-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
      pt:label="text-white font-bold text-lg"
      pt:icon="text-white text-xl"
      @click="doDeleteDocument"
    />
  </div>
  
  <!--<div v-if="showSpinner" class="card flex justify-center"> bon baad to put in dialog but toSee-->
    <Dialog v-model:visible="showSpinner" modal header="Goin goin" :style="{ width: '25rem' }" :closable=false>
      <ProgressSpinner style="width: 50px; height: 50px" strokeWidth="8" fill="transparent"
        animationDuration=".5s" aria-label="Custom ProgressSpinner" />
    </Dialog>
    
  <!--</div>-->

  <div v-if= "showStepper" class="card">
    <aStepper :editFields="[...tree]" :showGenerateBtn= "showDoneBtn" @generateContent="generateNewFile" @saveCompletedFields="saveFilledTemplate"/>
  </div><!---->

</template>
<style scoped></style>

<script setup>
  import { ref, computed, onBeforeMount, defineAsyncComponent, watchEffect} from 'vue';
  import Editor from 'primevue/editor';
  import { useDialog } from 'primevue/usedialog';
  import { useToast } from 'primevue/usetoast';

  import { getMDFiles,getFileTemplate, generateNewDocFromInfo,deleteDocument, downloadDocumentPdf, updateDocument,generateNewTemplate } from '../lib/api/document';
  //import simpleField from '../components/ui/simpleField.vue';
  import aStepper from '../components/workflow/aStepper.vue';

  import aSplitEditor from '../components/workflow/splitEditors.vue';

  import { useRouter, useRoute } from 'vue-router'

  const router = useRouter()
  const route = useRoute()

  ///----template fields
  const valueEditor = ref('');
  const valueFilled = ref('');
  const canShowFilled = ref(false);
  const showGenerateBtn = ref(false);

  const mdFiles = ref();
  const currentFile = ref();
  const prevFile = ref();
  const templateObject = ref({});
  
  const editTemplateId = ref('')

  const availableFiles = ref([]);
  const selectedFields = ref([]);
  const currentSelection = ref(''); //or null?

  const showFetchBtn = ref(false)
  const deleteFileBtn = ref(false)
  const dialog = useDialog();
  const toast = useToast();
  const bas = ref(0)
  const tree = ref()
  const newTree = ref([])
  const showDoneBtn = ref(false)
  const showSpinner = ref(false)

  //const editTemplateDialog = defineAsyncComponent(() => import('./editDocTemplate.vue'))
  //const filledDocumentDialog = defineAsyncComponent(() => import('@/components/dialogs/filledDocument.vue')) 
  const docContentDialog = defineAsyncComponent(() => import('@/components/dialogs//docContent.vue')) //toTest
  
  //below test for download doc...bof gotta have used createWebHashHistory when initially creating routes...prolly
  //const currentPath = ref(window.location.hash)
  //  window.addEventListener('hashchange', () => {
  //    console.log("euuh gon change..",currentPath.value, window.location.hash); 
  //    currentPath.value = window.location.hash
  //  }
  //)

  const speedDial = [ //could use this to not have to pass too many emits to child!
    {
      label: 'Add',
      icon: 'pi pi-plus',
      command: () => {
        //selectedFields.value.push(currentSelection.value)
        //toast.add({ severity: 'success', summary: 'Success', detail: 'File created', life: 3000 });
        console.log("euuh Add..")
      }
    },
    {
      label: 'Update',
      icon: 'pi pi-refresh',
      command: () => {
          toast.add({ severity: 'warn', summary: 'Update Completed', detail: 'No results found', life: 3000 });
          console.log("euuh gon change..")
      }
    },
    {
      label: 'Delete',
      icon: 'pi pi-trash',
      command: () => {
          toast.add({ severity: 'error', summary: 'Delete', detail: 'Data Deleted', life: 3000 });
          console.log("euuh gon delete..")
      }
    }
  ]

  function populateInitial() {
    getMDFiles(true).then(
      result => {
        //console.log("populateInitial",result); 
        result.forEach(item => {
          availableFiles.value.push({ name: item.filename || '', content: item.content, fileId: item.document_id })
        })

        mdFiles.value = [...result]
      }, 
      error => console.log("Boooh >> getMDFiles error",error)
    )
  }

  onBeforeMount(()=> {
    //console.log("onBeforeMount")
    populateInitial()
  })

  watchEffect(() => {
    tree.value = constructTemplateFields()
  })

  watchEffect(() => { //beware returning null lol
    bas.value = tree.value.length 
  })

  watchEffect(() => {
    //umm could use to show a div with diff selector that would be checked for state? 
    // >>no need with router.push()
    
    canShowFilled.value = valueFilled.value != '' //huh does update properly!
  })

  watchEffect(() => {
    showGenerateBtn.value = showGenerate()
  })

  //gotta use computed as complains when it's function ...also cannot edit as it's readonly..
  const formattedNote = computed(() => valueFilled.value.replace(/\n/g, '<br />')) 
  
  const showStepper = computed(() => bas.value > 0 && !canShowFilled.value)
  
  function showGenerate(){
    if(editTemplateId.value != ''){
      console.log("showGenerate...called",editTemplateId.value) //, mdFiles.value )
      return (mdFiles.value.filter(item => item.document_id == editTemplateId.value)[0])?.has_processed_data ? false : true ?? true
    }
    return false //val.replace(/\n/g, '<br />')
  }

  function fileChanged(ev){
    valueEditor.value = ev?.value?.content ?? ""
    
    if(ev?.value && ev.value?.fileId){
      if(prevFile?.value && prevFile?.value != currentFile?.value?.fileId){
        //console.log("fileChanged...called",currentFile?.value?.fileId,prevFile?.value)
        reset()
      }

      showFetchBtn.value = true //should prolly be the generate btn?
      editTemplateId.value = ev.value?.fileId

      prevFile.value = ev.value?.fileId //toTrack when selection change and clear stepper

    } else {
      reset()
    }
  }

  function reset() {
    showFetchBtn.value = false
    templateObject.value = null //{} >>prolly better to set back to null ? 
    editTemplateId.value = ''
    //bas.value = 0
    deleteFileBtn.value = false

    //also other panel just in case
    valueFilled.value = ""
  }

  function softReset(){
    //when chose to erase old filled document and maybe change content file
    templateObject.value = null
    valueFilled.value = ""

    //everything else should still be visible to get new template perhaps
    //toTest**
  }

  function showDialog() { //naaah on the dialog...toReview if needed
    if(valueFilled.value != ''){
      dialog.open(docContentDialog, { //filledDocumentDialog
        data: {
          textDocument:valueFilled.value,
        },
        onClose: () => { //opt
          console.log("docContentDialog...closed!") // no use for opt BUT could be useful later 
          //bas.value = 0
          //editVals.value = null
        },
        emits: { //does it close the dialog? >>nope! 
          onErase: (e) => {
            console.log("docContentDialog erase",e);  // {user: 'primetime'}
          },
          onDownload: (e) => {
            console.log("docContentDialog download", e);
            download(editTemplateId.value)
          }
        } 
      });
    }
  }

  function constructTemplateFields() {
    //console.log("constructTemplateFields...called")
    let e = []

    if (templateObject.value == null || Object.keys(templateObject.value).length === 0) { return [] }

    for (const [key, value] of Object.entries(templateObject.value)) { //bon array of objects...smh

      e.push({
        index:key,
        field:value
      })
    }

    return e
  }

  async function generateTemplate() { //id
    return generateNewTemplate(editTemplateId.value).then( //id
        result => { 
          console.log("YEEEYUH",result.processed_data == null)
          templateObject.value = result.processed_data
          valueFilled.value = result?.filled || ''
          //canShowFilled.value = valueFilled.value != ''
          return true
        },
        error => {
          console.log("Boooh...generateNewTemplate Error",error)
          showFetchBtn.value = false
          editTemplateId.value = '' //toReview this as user would need to change to select a different file..
          return false
        }
      )
  }

  async function fetchFileTemplate(id) {
    return getFileTemplate(id).then(
        result => { 
          //console.log("YEEEYUH",result.processed_data == null)
          //showBtnOption.value = true
          templateObject.value = result.processed_data
          valueFilled.value = result?.filled || ''
          //canShowFilled.value = valueFilled.value != ''
          return true
        },
        error => {
          console.log("Boooh...getFileTemplate Error",error)
          showFetchBtn.value = false
          editTemplateId.value = '' //toReview this as user would need to change to select a different file..
          return false
        }
      )
      //ouf gotta return at the top too or get inside value from .then aint passed back smdh
  }

  async function doFetchTemplate() {
    //console.log("doFetchTemplate of >>", editTemplateId.value, selectedFields.value); 

    let completed = (await fetchFileTemplate(editTemplateId.value)).valueOf()

    if(completed) {//sheesh only works with .valueOf() above smdh 
      console.log("doFetchTemplate...after", tree.value.length,canShowFilled.value) //valueFilled.value != '')
      //canShowFilled.value = valueFilled.value != ''
      //showDialog()
    }
    deleteFileBtn.value = completed //prolly
  }

  async function generateNewFile(is){
    //is == newTree so redundant to send it...could have changed >>handled at form level..toReview
    //console.log("generateNewFile of >>", is, editTemplateId.value, newTree.value); 
    
    let e = []

    newTree.value.forEach(item => {
      e.push({
        question_id:item.index,
        answer:item.answer ?? ""
      })
    })
    
    showSpinner.value = true
    //let resp = await generateNewDocFromInfo(editTemplateId.value,[...e])
    //showSpinner.value = false
    //valueFilled.value = resp.message
    
    //canShowFilled.value = valueFilled.value != '' //yeee watchEffect
    //loadRoute() //not at this stage

    //bon try to catch any error from backend
    await generateNewDocFromInfo(editTemplateId.value,[...e]).then(
      result => {
        console.log("generateNewDocFromInfo GOT response >>")//,result.message)
        showSpinner.value = false
        valueFilled.value = result.message
      },
      error => {
        console.log("doDownload...booo..retry?!", error)
        showSpinner.value = false
        toast.add({ severity: 'error', summary: 'Error', detail: "Some Error occured", life: 3000 });
      }
    )
  }

  async function doUpdateDoc(e) {
    let data = {
      filled:'', 
      new_content:e,
      processed_data: null,  //null?
      generate_template: false /// in case made change..this could ask to generate new template--toReview**
    }
    showSpinner.value = true
    
    let resp = await updateDocument(editTemplateId.value,{...data})
    console.log("doUpdateDoc...updateDocument",resp) 
    showSpinner.value = false
    softReset() //ummm prolly gotta do more...

  }

  async function doEraseOld(e){ //wonder if shouldnt also send hasChanged flag from child component? toReview*
    //erase the old filed in document for new information
    //NOT same as erasing whole document for new upload for example

    //huh could manually edit and save content to allow user to change template fields format...
    /////bof prolly hard as lose reactivity in splitEditors component?
    if(e =="nope"){ //test
      console.log("weee doEraseOld", e)
      doUpdateDoc(valueEditor.value)
      return 
    }

    console.log("euh same?", e === valueEditor.value) 
    let hasChanged = JSON.stringify(e) == JSON.stringify(valueEditor.value) ? false : true //sheesh tertiary eval smh
    console.log("doEraseOld...", editTemplateId.value,"changed? " + hasChanged, hasChanged ? e : "")
    let data = {
      filled:'', 
      new_content:e,
      processed_data: hasChanged ? null : {...templateObject.value} || null, //umm redundant to send this...toRemove**
      generate_template: hasChanged /// in case made change..this could ask to generate new template--toReview**
    }

    hasChanged ? showSpinner.value = true : ""
    
    let resp = await updateDocument(editTemplateId.value,{...data})

    console.log("doEraseOld...updateDocument",resp) 
    showSpinner.value = false

    if(hasChanged){ 
      //do some cleanup but leave some btns visible for reload
      //reset() //too much
      softReset()
      
    } else {
      console.log("doEraseOld...huh no user change eh?..just clear old stuff!!")
      //guess should still clear the below...
      valueFilled.value = "" 
    }
  }

  async function pushRouteWithQuery(query) {
    return await router.push({
      name: 'docDownload', //'documents', >> bork too much 
      //umm above this to let the router build the url and better when using params instead of manual building url.
      // ..not found for complex routes tho? >>oh gotta use name in routes config
      //path: '/documents',
      params: {id:editTemplateId.value}, //umm think missing part of /pdf?query=... >>use path?
      query: {
        ...route.query,
        ...query,
      },//query: { plan: 'private' } >>which would be /documents?plan=private
      //, hash: '#team' >>would result in /documents#team
    })
  }

  function loadRoute() {
    return pushRouteWithQuery({
      template:"swiss-single",
      pageSize:"A4"}).then(
        result => {
          console.log("loadRoute:",result)
          return true
        },
        error => {
          console.log("loadRoute:ERROR",error)
          return false
      })
    }

  function doDownload(e){
    //think below should be done in new page?
    // as gotta nav to new page beforehand ...
    //umm too much fetching tho?
    loadRoute().then(
      result => {
        console.log("doDownload...success!", e,result)
        download(editTemplateId.value)
      },
      error => {
        console.log("doDownload...booo!", error)
      }
    )
  }

  function download(docId){
    console.log("download DOC >>",docId)
    
    downloadDocumentPdf(docId).then(
      result => {
        console.log("downloadDocumentPdf",result);
        
        const url = window.URL.createObjectURL(result);
        const link = document.createElement('a');
        link.href = url;
        link.download = `document_${docId}.pdf`;
        link.click();
        window.URL.revokeObjectURL(url);
        
      }, 
      error => {console.log("Boooh >> downloadDocumentPdf error",error)}
    ) 
  }

  function saveFilledTemplate(items){
    
    let oldie = newTree.value.length //if has changed items..overkill?
    newTree.value = [...items] 
    console.log("saveFilledTemplate...got triggered",oldie, newTree.value.length)
    //complains when accessing items...
    showDoneBtn.value = newTree.value.length > 0  //oldie != newTree.value.length //&& 

  }

  async function doDeleteDocument(){
    console.log("doDeleteDocument of >>", editTemplateId.value); 

    return deleteDocument(editTemplateId.value).then(
        result => { 
          console.log("YEEEYUH..deleted?",result)
          //showBtnOption.value = true
          //templateObject.value = result.processed_data
          //todo** rerun getMDFiles()
          return true
        },
        error => {
          console.log("Boooh",error)
          //showBtnOption.value = false
          //editTemplateId.value = '' //toReview this as user would need to change to select a different file..
          return false
        }
      ).then(
        value =>{
          //console.log("weee deleted?...gon repopulate",value)
          //reset first
          availableFiles.value = []
          mdFiles.value = null
          valueEditor.value = ''
          valueFilled.value = ''
          currentFile.value = null
          reset()
          populateInitial()
        }
      )

  }

  function userSelect(ev){ // event: EditorSelectionChangeEvent
    //when user does a text selection? >>yup tho click inside trigger this too...
    // //just returns a range of the selection NOT the selected text(prolly would have to calculate selected text from that)...sigh
    //htmlValue and textValue are both the whole text..though html could be used to render proper html?
    console.log("userSelection text?", ev.oldRange, ev.range)
    //oldRange:null
    //range:Range{index:208, length:10}

    //toast.add({ severity: 'warn', summary: message, life: 5000});
    if(ev.range){
      let startAt = ev.range?.index
      let l = ev.range?.length

      let u = ev.textValue.substr(startAt, l)
      let a = ev.textValue.slice(startAt, startAt+l) //apparently better support
      console.log("userSelection textyy?", startAt, l, u, a)
      //yeeeyuh same! sheesh so easy en plus
      //wonder if shouldnt even save the range for easier replace? toREview**
      
      currentSelection.value = u
    }
  }


</script>