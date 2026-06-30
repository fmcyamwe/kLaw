<template>
  <div class="card flex flex-wrap gap-6 items-center justify-between">
    <FileUpload 
    accept="image/*,.pdf,.doc,.mp3,.md"
    :maxFileSize="1000000"
    :ref="fileupload"
    mode="basic"
    @upload="(e)=>{ console.log('onUploda...get here?nope'); onUploda(e)}"
    @removeUploadedFile="(e)=>{ console.log('removeUploadedFile...eh?',e) }"
    @select="onSelect"
    @clear="()=>{console.log('actualFile.value...eh?',fileupload)}" />
    <!-- {{ fileName }}     custom-upload
    </FileUpload> try auto? >> nope dont work..prolly cause no url?
     & removing mode so it uses default worked and the other btns show up BUT they dont work smdh --> 
    <Button label="Upload" @click="doUpload(1)" severity="secondary" />
    <!-- ref="fileupload" @before-upload="beforeUpload" -->
  </div>

  <div v-if="showSpiner" class="card flex justify-center">
    <ProgressSpinner style="width: 50px; height: 50px" strokeWidth="8" fill="transparent"
        animationDuration=".5s" aria-label="Custom ProgressSpinner" />
  </div>
  <div>
    <FileUpload 
    accept=".mp3, .mpeg,.mpeg3,.x-mpeg,.wav"
    label="Convo"
    @upload="onUploda"
    @removeUploadedFile="()=>{console.log('removeUploadedFile...eh?')}"
    @select="onUploda"
    @clear="()=>{console.log('actualFile.value...eh?')}" />
    <!-- {{ fileName }}:maxFileSize="1000000"
    </FileUpload> try auto? >> nope dont work..prolly cause no url?
     & removing mode so it uses default worked and the other btns show up BUT they dont work smdh --> 
    <Button label="Upload" @click="doUpload(2)" severity="secondary" />
  </div>
</template>
<style scoped></style>

<script setup>
  import { ref, watchEffect,computed } from 'vue';
  import { useToast } from 'primevue/usetoast'; //smh gotta register this at App level before using it..
  import { uploadFile, onConvoUploda } from '../lib/api/document'

  const atoast = useToast()
  const fileupload = ref() //use of this? > doesnt seem needed tho mode on FileUpload is to not have upload & cancel btns >>default does!!
  const actualFile = ref()
  const showSpiner = ref(false)
  const fileName = ref()
  const convoFile = ref()

  //watchEffect(() => {
  //  fileName.value = actualFile?.value?.name //|| null //"" still dont clear smh..even with null smdh and putting it inside smdh 
    //console.log("watchEffect >> weee!!!",fileName.value, actualFile?.value)
  //})

  function showToast(ofType,message) {//'success','Success'
    atoast.add({ severity: ofType, summary: message, detail: message, life: 3000 });
  }

  function doUpload(n) {

    if(n==2){
      return uploadAudio()
    }

    showSpiner.value = true
    uploadFile(actualFile.value).then(
      result => {
        showSpiner.value = false
        actualFile.value = null //toReset..doesnt clear tho smh
        showToast('success',"YEEEYUH>> "+result.message)
        console.log("doUpload >> weee!!!",fileupload)
      },
      error => {
        //atoast.add({ severity: 'error', summary: error, detail: error, life: 3000 })  
        showToast('error',error)
        showSpiner.value = false
      }
    )
  }

  const uploadAudio = () => {
    console.log("in uploadAudio >> weee!!!?!?",convoFile.value)
     //fileupload.value.upload(); //bof borks with null exception
    showSpiner.value = true
    onConvoUploda(convoFile.value).then(
      result => {
        showSpiner.value = false
        convoFile.value = null //toReset..doesnt clear tho smh
        showToast('success',"YEEEYUH>> "+result.message)
        // console.log("doUpload >> weee!!!",fileupload)
      },
      error => {
        //atoast.add({ severity: 'error', summary: error, detail: error, life: 3000 })  
        showToast('error',error)
        showSpiner.value = false
    })
  }


  function onSelect(ev){
    const file = ev.files[0]
    actualFile.value = file
    //console.log("onSelect...colis",file)
  }

  function onUploda(ev){ //was issue using arrow function above? >>nope this dont fire either smh
    //console.log("onUploda >> weee!!!",ev.files[0])//.files)
    atoast.add({ severity: 'info', summary: 'Success', detail: 'File Uploaded', life: 3000 });
    const file = ev.files[0]
    convoFile.value = file
    //console.log("onUploda >> weee!!!",convoFile.value)//.files)
  }

  //function onConvoUploda(ev){ //was issue using arrow function above? >>nope this dont fire either smh
  //  console.log("onConvoUploda >> weee!!!",ev)//.files)
  //  atoast.add({ severity: 'info', summary: 'Success', detail: 'File Uploaded', life: 3000 });
  //  convoFile.value = null //toReset
  //}

</script>