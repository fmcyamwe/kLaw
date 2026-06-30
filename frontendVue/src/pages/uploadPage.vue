
<template>
  <h1>WEEE about {{ greeting }}</h1>

  <!--<p>
    <SplitButton label="Save" @click="save" :model=items />
    <Toast />
  </p>-->
  <div class="card flex flex-wrap gap-6 items-center justify-between">
    <FileUpload 
    accept="image/*,.pdf,.doc,.mp3,.md"
    :ref="fileupload"
    :maxFileSize="1000000"
    @upload="onUploda"
    @removeUploadedFile="()=>{console.log('removeUploadedFile...eh?')}"
    @select="onSelect"
    @clear="()=>{console.log('actualFile.value...eh?')}" />
    <!-- {{ fileName }}
    </FileUpload> try auto? >> nope dont work..prolly cause no url?
     & removing mode so it uses default worked and the other btns show up BUT they dont work smdh --> 
    <Button label="Upload" @click="doUpload" severity="secondary" />
    <!-- ref="fileupload" @before-upload="beforeUpload" -->
  </div>

  <div v-if="showSpiner" class="card flex justify-center">
    <ProgressSpinner style="width: 50px; height: 50px" strokeWidth="8" fill="transparent"
        animationDuration=".5s" aria-label="Custom ProgressSpinner" />
  </div>

  <dev>
    doVoiceUpload
  </dev>
</template>

<style scoped></style>

<script>

import { defineComponent, ref,watchEffect } from 'vue'
import { useToast } from 'primevue/usetoast'; //smh gotta register this at App level before using it..
import { uploadFile,getVoiceUploadUrl } from '../lib/api/document'
///below dont show even with direct import and have to add them via main.ts smh
///umm had to add PrimeVueResolver in the vite.config.ts ...huh no need to even import them afterwards!
//import Button from "primevue/button"
//import SplitButton from 'primevue/splitbutton';


export default defineComponent({
  name: 'uploadPage',
  setup() { 
    //decide on Composition OR Options API..
    //..bof seems can use both but beware!!!
    // with Options gotta use this.variable to access && use in data(){ return{} } 
    // with Composition, can just mix and match methink but have to use return to export methods that will be invoked in template...
    const atoast = useToast()
    const fileupload = ref() //use of this? > doesnt seem needed tho mode on FileUpload is to not have upload & cancel btns
    //const actualFile = ref() //null? prolly not
    const actualFile = ref()
    const showSpiner = ref(false)
    const fileName = ref()
    const convoFile = ref()

    function save() {
      atoast.add({ severity: 'success', summary: 'Success', detail: 'Data Saved', life: 3000 });
    }

    function showToast(ofType,message) { //'success','Success'
      atoast.add({ severity: ofType, summary: message, detail: message, life: 3000 });
    }

    function doUpload() {
        //console.log("doUpload::called on btn click")
        //console.log(justTest.value)
        //console.log(actualFile.value)
        //cant use :disabled="true"
        //and seems to be what triggers the whole upload...
        // this FileUpload component be sucky eh...have to grab proper stuff in onSelect() below smh
        //guess could invoke uploadFile() here...smh
        //fileupload.value.upload();
        //OH cause of the mode="basic" smdh
        sendFile()
    }
    function doVoiceUpload() {
      showSpiner.value = true 
      uploadFile(actualFile.value).then(
        result => {
          showSpiner.value = false
          actualFile.value = null //toReset..doesnt clear tho smh
          showToast('success',"YEEEYUH>>"+result.message)
       },
        error => {
          atoast.add({ severity: 'error', summary: error, detail: error, life: 3000 })  //showToast('error',error)
          showSpiner.value = false
        }
      )
    }

    function sendFile(){
        //console.log("sendFile >> weee!!!",actualFile.value)
        //console.log(JSON.stringify(justTest.value))
      showSpiner.value = true 
      uploadFile(actualFile.value).then(
          result => {
            showSpiner.value = false
            actualFile.value = null //toReset..doesnt clear tho smh
            showToast('success',"YEEEYUH>>"+result.message)
          },
          error => {
            atoast.add({ severity: 'error', summary: error, detail: error, life: 3000 })  //showToast('error',error)
            showSpiner.value = false
          })
    }

    watchEffect(() => {
      fileName.value = actualFile?.value?.name || null //"" still dont clear smh..even with null smdh and putting it inside smdh 
      //console.log("watchEffect >> weee!!!",fileName.value, actualFile?.value)
    })

    function onSelect(ev){
       const file = ev.files[0];
       //console.log("onSelect...colis",file)
       actualFile.value = file
       
       //const formData = new FormData();
       //formData.append('file', file);
       //actualFile.value = formData // dont seem to work? cause of const? > nope smh or using of formData?
    }

    const onUploaded = (ev) => {//dont fire as upload() of fileUpload not invoked smh
      console.log("uploadFile >> weee!!!",ev.files)
  
      //atoast.add({ severity: 'info', summary: 'Success', detail: 'File Uploaded', life: 3000 });
      //actualFile.value = null //toReset
      uploadFile(ev)
    }

    function onUploda(ev){ //was issue using arrow function above? >>nope this dont fire either smh
      console.log("onUploda >> weee!!!",ev)//.files)
      //atoast.add({ severity: 'info', summary: 'Success', detail: 'File Uploaded', life: 3000 });
      //actualFile.value = null //toReset
      getVoiceUploadUrl(actualFile.value).then(
          result => {
            showSpiner.value = false
            actualFile.value = null //toReset..doesnt clear tho smh
            showToast('success',"YEEEYUH>>"+result.message)
          },
          error => {
            atoast.add({ severity: 'error', summary: error, detail: error, life: 3000 })  //showToast('error',error)
            showSpiner.value = false
          })
    }

    return {
      greeting: 'Hello World!',
      fileupload,
      actualFile,
      showSpiner,
      items:[
        {
          label: 'New',
          icon: 'pi pi-plus',
          command: () => {
            atoast.add({ severity: 'success', summary: 'Success', detail: 'File created', life: 3000 });
          }
        },
        {
          separator: true
        },
        {
          label: 'Search',
          icon: 'pi pi-search',
          command: () => {
              atoast.add({ severity: 'warn', summary: 'Search Completed', detail: 'No results found', life: 3000 });
          }
        }
      ],
      save,
      doUpload,
      onUploaded,
      onUploda,
      //beforeUpload,
      onSelect,
      fileName
    }
  }
})

</script>