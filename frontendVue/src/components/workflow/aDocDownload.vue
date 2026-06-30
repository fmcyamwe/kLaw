<template>
  <div class="document-print card flex justify-center">
    {{formattedNote}}
  </div>

  <!--<div class="flex justify-start">
      <Button type="button" label="Erase" @click="eraseBtnClick"></Button>
      <Button type="button" label="Download" @click="downloadBtnClick"></Button>
  </div>-->
</template>

<style scoped>
  .document-print,
  .document-print *{
    visibility: visible !important;/* umm this tho?..toReview** */
    white-space: pre-wrap;
  }
</style>

<script setup>
//import { useRoute } from 'vue-router'
import { ref, watch,watchEffect,computed } from 'vue'
//import { API_BASE} from '@/lib/api/client';
import { getFileTemplate } from '@/lib/api/document';

  const passed = defineProps({ //needed? yup better than using watch() with route smh
    id: String,
    //showFilled: Boolean,
    //newData: String,
  })

  //const route = useRoute()
  const docData = ref('')
  //const filledData = ref('')
  const formattedNote = computed(() =>docData.value) // docData.value.replace(/\n/g, '<br />'
  const showData = ref(false)

// fetch information when params change
//watch(
//  () => route.params.id,
//  async newId => {
//    docData.value = await fetchDocumentData(newId)
//  }
//)
  /*watchEffect( 
    () => {
      console.log("watchEffect",passed)
      filledData.value = fetchDocumentData(passed?.id)
    },
    async newId => { //umm runs?? nope bon using the simple watchEffect below
      console.log("watchEffect...newID",newId)
      docData.value =  fetchDocumentData(newId)
  })*/

  //watchEffect(() => { //umm not good idea to watch fetch stuff as lose reactivity?
  //  console.log("watchEffect...just sanity check that it does get populated",filledData.value)
  //  docData.value = filledData.value
  //})

  watchEffect(async () => { //huh async like so to use await...toTry*?
    showData.value = fetchDocumentData(passed?.id)
  })

  function fetchDocumentData(id) {
    /*const res = await fetch(`${API_BASE}/documents?document_id=${encodeURIComponent(id)}`, {
      cache: 'no-store',
    });
    if (!res.ok) {
      throw new Error(`Failed to load document (status ${res.status}).`);
    }
    const payload = await res.json();
    if (payload.data.processed_document) {
      return payload.data.processed_document;
    }
    if (payload.data.raw_document?.content) {
      try {
        return JSON.parse(payload.data.raw_document.content);
      } catch (error) {
        console.error('Failed to parse document JSON:', {
          documentId: id,
          error: error instanceof Error ? error.message : 'Unknown error',
          contentLength: payload.data.raw_document.content.length,
        });
        throw new Error('Failed to parse document data. The document content may be corrupted.');
      }
    }
    return {};
    */
   
    return getFileTemplate(id).then(
      result => { 
        console.log("aDocDownload::getFileTemplate: ",result.processed_data == null,result?.filled == '')
        if (result?.filled) {
          docData.value = result?.filled;
          return true
          //return result?.filled;
        }
        if (result.content) {
          console.log("aDocDownload:: getFileTemplate: umm gon use content?",result)
          docData.value = result.content;
          return true
          //return result.processed_data;
        }
        //umm bad if get here..throw error?
        throw new Error('aDocDownload::WOAH No data in document!!');
      },
      error => {
        console.log("huh aDocDownload:: getFileTemplate: ERROR",error)
        return false
      }
    )
  }

</script>