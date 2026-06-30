<template>
  <div class="flex justify-center">
    <!--<Toast />-->
    <Select 
    v-model="selectedDocument" 
    :options="optionFiles" 
    showClear 
    optionLabel="name" 
    placeholder="Select a File" 
    class="w-full md:w-56"
    @change="onSelectedChange">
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

    <!--bon see when moved side to side-->
    <div class="q-pa-md">
      <aSplitBtn v-if="currentDocumentId && !canShowFilledEditor" 
      :item-actions="currentActionItems" 
      :a-label="currentActionItems.length > 0 ? currentActionItems[0]?.label : 'Action'"
      @do-action="() => {
        //dont show for fetch...
        currentActionItems[0]?.key != 'Fetch' ? showMessage('warn','Executing ' + currentActionItems[0]?.label) : '' 
        let cmd = currentActionItems[0].command
        cmd() //huh works!
      }" />
    </div>

  </div>

  <div v-if= "showStepper" class="card">
    <aStepper 
    :editFields="templateFields"
    :showGenerateBtn= "canGenerateBtn" 
    @generateContent="generateDocument" 
    @saveCompletedFields="saveCompletedTemplateFields"
    />
  </div>

  <div class="card" :style="{ position: 'relative', height: '500px' }">
    <aCompareEditors
    :textDocument="contentEditor" 
    :showFilled= "canShowFilledEditor"
    :newData= "filledDocEditor"
    :smolSmol="speedDial"
    @download="doDownload"
    @erase="doEraseOld"
    @clear="doClearOld"
    /><!--umm should pass in and uniformize currentActionItems above or use speedDial...meh 
    <Editor v-model="formattedNote" editorStyle="height: 320px" @selection-change="userSelect" />
       @value-change="onValueChange" @text-change="onTextChange"
    <SpeedDial :model="speedDial" :radius="80" type="semi-circle" direction="left" style="position: absolute; top: calc(50% - 2rem); right: 0" />-->
  </div>

  <!--just to see them still...toReview** merge into single or component with two?-->
  <div v-if= "!showStepper" class="flex">
    <div class="inline-1/2 grow-3">
      <anotherListBox v-if="templateFields.length > 0" :editFields="[...templateFields]" @isSelected="" />
    </div>
      <Divider layout="vertical" /><!--size-14 -->
    <div class="inline-1/2 grow-3">
      <anotherListBox v-if="newList.length > 0" :editFields="[...newList]" @isSelected="" />
    </div>
  </div>

  <Dialog v-model:visible="showSpinner" modal :header="spinnerText" :style="{ width: '25rem' }" :closable=false>
    <ProgressSpinner style="width: 50px; height: 50px" strokeWidth="8" fill="transparent"
      animationDuration=".5s" aria-label="Custom ProgressSpinner" />
  </Dialog>

</template>
<style scoped></style>

<script setup>
  import { ref, computed, onBeforeMount, watchEffect} from 'vue';
  //import Editor from 'primevue/editor';
  import { useDialog } from 'primevue/usedialog';
  import { useToast } from 'primevue/usetoast';
  import { useConfirm } from "primevue/useconfirm";

  import { getMDFiles,getFileTemplate, generateNewDocFromInfo,deleteDocument, downloadDocumentPdf, updateDocument,generateNewTemplate } from '../lib/api/document';
  //import simpleField from '../components/ui/simpleField.vue';
  import aStepper from '../components/workflow/aStepper.vue';

  import aCompareEditors from '../components/workflow/splitEditors.vue';
  import myListBox from '../components/ui/myListBox.vue';
  import anotherListBox from '../components/ui/anotherListBox.vue';
  import aSplitBtn from '../components/ui/aSplitBtn.vue';

  import { useRouter, useRoute } from 'vue-router'

  const router = useRouter()
  const route = useRoute()
  const dialog = useDialog();
  const toast = useToast();
  const confirm = useConfirm();

  const allDocumentFiles = ref();
  const selectedDocument = ref();
  const prevDocument = ref(); 

  const optionFiles = ref([]);

  const contentEditor = ref('');
  const currentTemplateObject = ref({});
  const filledDocEditor = ref('');
  //const canShowFilledEditor = ref(false);
  const showGenerateBtn = ref(false);

  const fetchTemplateBtn = ref(false)
  //const deleteDocumentBtn = ref(false) //redundant now

  const templateFields = ref()
  const newTemplateFields = ref([])
  const canGenerateBtn = ref(false)
  
  const showSpinner = ref(false)
  const spinnerText = ref("Goin goin")

  const confirmAction = () => {
      confirm.require({
          message: 'Are you sure you want to Delete?',
          header: 'Confirmation',
          icon: 'pi pi-exclamation-triangle',
          rejectProps: {
              label: 'Cancel',
              severity: 'secondary',
              outlined: true
          },
          acceptProps: {
              label: 'Delete'
          },
          accept: () => {
              doDeleteDocument()
              //confirmClose() 
          },
          reject: () => {
              //toast.add({ severity: 'error', summary: 'Rejected', detail: 'You have rejected', life: 3000 });
              showMessage('info','Great document will be kept')
          }
      });
      //confirm.close(() => { //huh was cause of not firing at invocation site..duh its a separate method...
      //  console.log("Oooh >> Clooossiiin...")
      //})
  };

  const confirmClose = () => {
    console.log("Oooh >> Clooossiiin...")
    confirm.close() 
    //yup no invoke arrow syntax and be in own function 
    //some cleanup?
  }

  //huh wonder if could dynamically compute which to show..
  //..could put all them together.
  //delete and template regenerate go together at least? 
  // >>bon was pain to do but prolly good look..hannoying coordination tho
  const actionItems = [
    {
      key: 'Fetch',
      label: 'Fetch Template ',
      icon:"pi pi-search",
      command: () => {
        fetchFileTemplate()
      }
    }, 
    {
      key: 'Generate',
      label: 'Generate',
      icon:"pi pi-pen-to-square",
      command: () => {
        generateTemplate() //prolly cant doClearOld or doEraseOld...smh 
      }
    },  
    {
      separator: true
    },
    {
      key: 'Delete',
      label: 'Delete Document',
      icon:"pi pi-trash",
      command: () => {
        //oldie >> doDeleteDocument()
        confirmAction() // didnt fire...but placement wasnt at fault
        //confirmClose() 
        // //fires when not using arrow syntax and in own func....
        // and cant be called here as dialog dont show but can be invoked after btn click in dialog huh
        //kinda redundant...could be used for cleanup mayhaps
      },
    },
  ];

  const currentActionItems = ref([])

  function populateInitial() {
    getMDFiles(true).then(
      result => {
        result.forEach(item => {
          optionFiles.value.push({ name: item.filename || '', content: item.content, fileId: item.document_id })
        })

        allDocumentFiles.value = [...result]
      }, 
      error => console.log("Boooh >> getMDFiles error",error)
    )
  }

  onBeforeMount(()=> {
    populateInitial()
  })

  //watchEffect executed sync in order that appear in file..huh
  watchEffect(() => {
    templateFields.value = constructTemplateFields()
  })
  
  //watchEffect(() => { //beware returning null lol
  //  canShowFilledEditor.value = filledDocEditor.value != ''
  //})

  //way too many other state depend on this flag sheesh.
  const canShowFilledEditor = computed(() => filledDocEditor.value != '' )

  watchEffect(() => {
    canGenerateBtn.value = newTemplateFields.value.length > 0
  })

  watchEffect(() => {
    //put in computed for update? bof prolly no need
    // ..also redundant as is just toggle of fetchTemplateBtn smh gosh overcomplicate things
    //..but have to account for edge case at first load
    showGenerateBtn.value = !fetchTemplateBtn.value && selectedDocument?.value && selectedDocument?.value?.fileId != ''
  })

  function showMessage(level, message) {
    toast.add({ severity: level, detail: message, life: 5000});
  }

  const showStepper = computed(() => templateFields.value?.length > 0 && !canShowFilledEditor.value)

  const currentDocumentId = computed(() => selectedDocument?.value?.fileId) 
  ////umm works mostly except when accessed during render so gotta check selectedDocument?.value?.fileId

  //watchEffect(() => { //gotta be below showStepper which makes sense--redundant tho....toRemove**
  //  deleteDocumentBtn.value = showStepper.value
  //  console.log("watchEffect::deleteDocumentBtn >> ",deleteDocumentBtn.value) 
  //})

  //prolly would need to chain multiple filters for each condition....
  //bah too much wahala..especially as it has that separator
  //also reverse !showGenerateBtn.value prolly...
  /// ...also dont rerun as showGenerateBtn dont change much...
  ///actually cached so dont rerun unless fetchTemplateBtn.value changes which wont occur much when many documents have templates so value stays the same
  //...trying with function? works with arrow function but gotta be invoked!
  ///however, showFetchBtn() recalculated due to currentDocumentId change which triggers this in the watchEffect below
  const availActionItems = () => {//computed(() => {
    let otherResults = fetchTemplateBtn.value ? actionItems.filter(item => item?.key != 'Generate') : actionItems.filter(item => item?.key != 'Fetch') //[...actionItems]
    //let results = actionItems.filter(item => {return fetchTemplateBtn.value ? item?.key != 'Generate' ? item : '' : item?.key != 'Fetch' ? item : ''}) //weird form but works
    //console.log("availActionItems >> ",otherResults) //results,otherResults)
    return otherResults //results
  }//)

  watchEffect(() => { //extra filter to remove fetch after template load...umm could hide self tho?...alse filters out the separator esti
    let a = [...availActionItems()]
    currentActionItems.value = a.filter(item => { return showStepper.value ? (item.key != null && item?.key != 'Fetch') ? item : '' : item}) //weird form but works
    //console.log("currentActionItems >> ",a.length, currentActionItems.value)
  })

  watchEffect(() => { //umm does updates...tho borks as allDocumentFiles not set yet lool so gotta invoke function
    fetchTemplateBtn.value = showFetchBtn() //(allDocumentFiles.value.filter(item => item.document_id == currentDocumentId.value)[0])?.has_processed_data ? true : false ?? true 
    //console.log("watchEffect >> fetchTemplateBtn",fetchTemplateBtn.value)//,availActionItems())
  })

  function showFetchBtn(){ // works even though allDocumentFiles dont update as often as currentDocumentId does
    if(allDocumentFiles?.value && allDocumentFiles.value?.length > 0 ){
      //console.log("showFetchBtn...called",currentDocumentId.value)
      return (allDocumentFiles.value.filter(item => item.document_id == currentDocumentId.value)[0])?.has_processed_data ? true : false ?? true 
    }
    return false
  }

  function constructTemplateFields() {
    let e = []

    if (currentTemplateObject.value == null || Object.keys(currentTemplateObject.value).length === 0) { return [] }

    for (const [key, value] of Object.entries(currentTemplateObject.value)) { //bon array of objects...smh

      e.push({
        index:key,
        field:value
      })
    }

    return e
  }

  function onSelectedChange(ev){
    contentEditor.value = ev?.value?.content ?? ""
    
    if(ev?.value && ev.value?.fileId){
      if(prevDocument?.value && prevDocument?.value != currentDocumentId.value){//selectedDocument?.value?.fileId
        //console.log("fileChanged...called",currentFile?.value?.fileId,prevFile?.value)
        reset()
      }

      prevDocument.value = ev.value?.fileId //toTrack when selection change and clear stepper
      
      //console.log("onSelectedChange...null?",availActionItems.value)
    } else {
      reset()
    }
  }

  function reset() {
    currentTemplateObject.value = null //{} >>prolly better to set back to null ? 

    prevDocument.value = null
    //deleteDocumentBtn.value = false

    //also other panel just in case
    filledDocEditor.value = ""
  }

  function softReset(){
    //when chose to erase old filled document and maybe change content file
    currentTemplateObject.value = null
    filledDocEditor.value = ""

    //everything else should still be visible to get new template perhaps
    //toTest**
  }

  async function fetchFileTemplate() {
    //console.log("fetchFileTemplate...",selectedDocument?.value?.fileId, currentDocumentId.value)

    if (!currentDocumentId.value){
      console.log("fetchFileTemplate...ERROR?",selectedDocument?.value?.fileId, prevDocument.value, currentDocumentId.value)
      return
    }
    
    return getFileTemplate(currentDocumentId.value).then(
        result => {
          currentTemplateObject.value = result.processed_data
          filledDocEditor.value = result?.filled || ''

          //deleteDocumentBtn.value = true 
          return true
        },
        error => {
          console.log("Boooh...getFileTemplate Error",error)
          fetchTemplateBtn.value = false
          
          return false
        }
      )
      //ouf gotta return at the top too or get inside value from .then aint passed back smdh
  }

  function saveCompletedTemplateFields(items) {
    
    let oldie = newTemplateFields.value.length
    newTemplateFields.value = [...items] 

    //complains when accessing items so gotta copy...
    console.log("saveCompletedTemplateFields...got triggered",oldie, newTemplateFields.value)
  }

  //should only be present for newly generated document...
  const newList = computed(() => {
    let e = []

    if (newTemplateFields.value.length > 0 ){
      newTemplateFields.value.forEach((item, index, array) => { //not efficient to iterate over  templateFields
        let oldie = templateFields.value.find(itema => itema.index == item.index);
        if(oldie) {
          //e.push({...field, 
          //  answer:item.answer ?? ""
          //})

          //bon build with answers here instead of doing so at the component listBox level
          //toSee if ovewrite is ok
          e.push({...oldie,
            field: oldie.field + " >> "+ item.answer ?? "" 
          })
        } else {//shouldnt happen as newTemplateFields is subset of templateFields
          console.log("newList >>ERROR? item not found in parent?", item)
        }
      })
       //[...newTemplateFields.value].map(item => item.index + ". "+item.field + " >> "+ item.answer) : '' //[...newTemplateFields.value]
    }

    return e

  })
 

  async function generateDocument(is){
    //is == newTree so redundant to send it...could have changed >>handled at form level..toReview
    
    let fileId = currentDocumentId.value//selectedDocument?.value?.fileId
    if(!fileId){
      console.log("generateNewFile of >>ERROR?", fileId, selectedDocument?.value?.fileId);
      return
    }

    let e = []

    newTemplateFields.value.forEach(item => {
      e.push({
        question_id:item.index,
        answer:item.answer ?? ""
        //send the field too? >>meh no need prolly...
      })
    })
    
    spinnerText.value = "Generatin Document..."
    showSpinner.value = true

    //bon try to catch any error from backend
    await generateNewDocFromInfo(fileId,[...e]).then(
      result => {
        //console.log("generateNewDocFromInfo GOT response >>")//,result.message)
        showSpinner.value = false
        filledDocEditor.value = result.message
      },
      error => {
        console.log("generateNewDocFromInfo...booo..retry?!", error)
        showSpinner.value = false
        toast.add({ severity: 'error', summary: 'Error', detail: "Some Error occured", life: 3000 });
      }
    )
  }

  function updateDocumentFiles(resp){
    //console.log("updateDocumentFiles", resp.document_id)

    let a = allDocumentFiles.value.map(el => el.document_id == resp.document_id ? {...el, has_processed_data: resp.processed_data ? true : false,filled:resp.filled } : el);
    allDocumentFiles.value = [...a]
  }

  async function generateTemplate() {
    let fileId = currentDocumentId.value//selectedDocument?.value?.fileId
    if(!fileId){
      console.log("generateTemplate of >>ERROR?", fileId,selectedDocument?.value?.fileId);
      return
    }

    spinnerText.value = "New Template incomin..."
    showSpinner.value = true
    return generateNewTemplate(fileId).then(
        result => { 
          console.log("YEEEYUH",result.processed_data == null)
          currentTemplateObject.value = null //umm gotta clear first
          currentTemplateObject.value = {...result.processed_data}
          filledDocEditor.value = result?.filled || ''
          showSpinner.value = false
          //should update allDocumentFiles
          updateDocumentFiles(result)
          return true
        },
        error => {
          console.log("Boooh...generateNewTemplate Error",error)
          fetchTemplateBtn.value = false
          return false
        }
      )
  }

  async function pushRouteWithQuery(query) {
    let fileId = currentDocumentId.value //selectedDocument?.value?.fileId
    if(!fileId){
      console.log("pushRouteWithQuery of >>ERROR?", fileId, selectedDocument?.value?.fileId);
      return
    }

    return await router.push({
      name: 'docDownload', //'documents', >> bork too much 
      //umm above this to let the router build the url and better when using params instead of manual building url.
      // ..not found for complex routes tho? >>oh gotta use name in routes config
      //path: '/documents',
      params: {id:fileId}, //umm think missing part of /pdf?query=... >>use path?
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
          //console.log("loadRoute:",result)
          return true
        },
        error => {
          console.log("loadRoute:ERROR",error)
          return false
      }
    )
  }

  function doDownload(e){
    loadRoute().then(
      result => {
        //console.log("doDownload...success!", e,result)
        download(currentDocumentId.value)
      },
      error => {
        console.log("doDownload...booo!", error)
      }
    )
  }

  function download(docId){
    //console.log("download DOC >>",docId)
    
    downloadDocumentPdf(docId).then(
      result => {
        //console.log("downloadDocumentPdf",result);
        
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
  async function doDeleteDocument(){

    let toDel = currentDocumentId.value//selectedDocument?.value?.fileId
    //console.log("doDeleteDocument of >>", toDel,selectedDocument?.value?.fileId); 

    if(!toDel){
      console.log("doDeleteDocument of >>ERROR?", toDel, selectedDocument?.value?.fileId);
      return
    }

    return deleteDocument(toDel).then(
        result => { 
          //console.log("YEEEYUH..deleted?",result)
          //showBtnOption.value = true
          //templateObject.value = result.processed_data
          return true
        },
        error => {
          console.log("Boooh",error)
          return false
        }
      ).then(
        value =>{
          //console.log("weee deleteDocument...gon repopulate",value)
          //confirmClose() //yup can be called here 
          optionFiles.value = []
          allDocumentFiles.value = null
          contentEditor.value = ''
          filledDocEditor.value = ''
          selectedDocument.value = null
          reset()
          populateInitial()
        }
      )
  }

  async function doClearOld(e){
    //console.log("weee doClearOld", e)
    let data = {
      filled:'', 
      //new_content:e,//null?
      clear_data: false,  
      generate_template: false
    }

    spinnerText.value = "Clearing old Document..."
    showSpinner.value = true
    
    let resp = await updateDocument(currentDocumentId.value,{...data})
    console.log("doClearOld...updateDocument",resp)

    showSpinner.value = false
    softReset()//needed to reset view but could make next choice be generate? toConfirm and fix
    newTemplateFields.value =[] // DEF gotta clear newTemplateFields.value todo**

    updateDocumentFiles(resp) //what is cleared should be filled up by resp?..FUUUCK not same response data type coliis
  }

  async function doEraseOld(data,flag){
    //erase the old filled in document for new information
    //or regenerate template
    //NOT same as erasing whole document for new upload for example
    /// in case made change..this could auto generate new template--toReview**

    let isSame = data === contentEditor.value
    //console.log("euh same?", isSame) 
    let hasChanged = JSON.stringify(data) == JSON.stringify(contentEditor.value) ? false : true //sheesh tertiary eval smh
  
    //bon confusing estii...toReview** could have conflicting options? 
    let newContent = flag == 'edits' || hasChanged //just check hasChanged?
    let eraseTemplate = flag == 'erase'
    console.log("doEraseOld...flag>",flag, currentDocumentId.value,"changed? " + hasChanged,"euh same?", isSame, "euh newContent?",newContent, "eraseTemplate?",eraseTemplate) //hasChanged ? data : "")
    let sending = {
      filled:'', 
      new_content: newContent ? data : '',
      clear_data: eraseTemplate ?  true : false, //!isSame ? true : false, //!hasChanged ? null : {...currentTemplateObject.value} || null,
      generate_template: newContent ? true : false //hasChanged /// in case made change..this could ask to generate new template--toReview**
    }

    if(newContent){
      spinnerText.value = "Generating new template..."
      showSpinner.value = true 
    }
    
    let resp = await updateDocument(currentDocumentId.value,{...sending})

    //console.log("doEraseOld...updateDocument",resp) 
    showSpinner.value = false

    softReset()

    //def  gotta populate again? OR transform allDocumentFiles.value with resp? smdh not even same types coliis!!
    //populateInitial()
    //let a = allDocumentFiles.value.map(el => el.document_id == resp.document_id ? {...el, has_processed_data: resp.processed_data ? true : false,filled:resp.filled } : el);
    //allDocumentFiles.value = [...a] //huh phew works
    updateDocumentFiles(resp)
  }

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

</script>