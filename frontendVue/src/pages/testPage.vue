<template>
  <h1>WEEE about {{ greeting }}</h1>
  <!--<Toast />-->
  <p>
    <SplitButton label="Save" @click="save" :model=items />
  </p>

      <!--<Button v-if="fetchTemplateBtn" 
      label="Fetch"
      icon="pi pi-search"
      pt:root="bg-teal-500 hover:bg-teal-700 active:bg-teal-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
      pt:label="text-white font-bold text-lg"
      pt:icon="text-white text-xl"
      @click="fetchFileTemplate"
    />
    <Button v-if="showGenerateBtn" 
      label="Generate"
      icon="pi pi-search"
      pt:root="bg-teal-500 hover:bg-teal-700 active:bg-teal-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
      pt:label="text-white font-bold text-lg"
      pt:icon="text-white text-xl"
      @click="generateTemplate"
    />
    <Button v-if="deleteDocumentBtn"
      label="Delete File"
      icon="pi pi-trash"
      pt:root="bg-red-500 hover:bg-red-700 active:bg-red-900 cursor-pointer py-2 px-4 rounded-full border-0 flex gap-2"
      pt:label="text-white font-bold text-lg"
      pt:icon="text-white text-xl"
      @click="doDeleteDocument"
    />'Gotta choose'-->

  <div class="card flex justify-center">
    <InputText type="text" v-model="value" />
      
    <simpleBtn
    label="Submit"
    :onClick = "doGet"
    />

    <simpleBtn
    label="Download"
    :onClick = "downloadTest"
    />
    

  </div>
  <div class="card">
      <!--<Splitter style="height: 300px">
        <SplitterPanel 
        v-for="item in Pnls" 
        :key="item.id" 
        class="flex items-center justify-center"
        >
          <Editor v-model="item.title" editorStyle="height: 320px" />
        </SplitterPanel>

          :unstyled="true" <SplitterPanel class="flex items-center justify-center"> 
            <Editor v-model="formattedNote" editorStyle="height: 320px" />
          </SplitterPanel>
          <div>v-if="showPnl"
            <SplitterPanel class="flex items-center justify-center"> 
            <Editor v-model="formattedNote" editorStyle="height: 320px"  />
          </SplitterPanel>          
          </div>

      </Splitter>-->
      <!--<aPanel :content="formattedNote" />-->
      <Splitter style="height: 300px">
        <SplitterPanel :size="showPnl ? 50 : 100" class="flex items-center justify-center"> 
          <Editor v-model="formattedNote" editorStyle="height: 320px" />
        </SplitterPanel>
        <div v-if="showPnl">
          <SplitterPanel :size="showPnl ? 25 : 0" class="flex items-center justify-center"> 
            <Editor v-model="formattedNote" editorStyle="height: 320px"  />
            <Button type="button" label="Save" @click=""></Button>
     
          </SplitterPanel>  
     
        </div>
        <div v-else>
          <SplitterPanel :size="0">nope</SplitterPanel>
        </div>

      </Splitter>
  </div>
  <div>
    <dropDownBtn 
    :options=items 
    :value=greeting
    :onChange=save
    :label=greeting
    />
  </div>
  <div>
    <optionsSelectBtn :options=optionItems @doBtnAction="doBtnAction" />
  </div>
  <div class="card flex justify-center">
    <aForm :inputs="[...toTest]"/>
  </div>

  <!--<testaPage/>-->
  

</template>

<style scoped></style>


<script>
import { defineComponent,ref,computed } from 'vue'
//import Toast from 'primevue/toast';
import { useToast } from 'primevue/usetoast'; //smh gotta register this at App level before using it..

///below dont show even with direct import and have to add them via main.ts smh
///umm had to add PrimeVueResolver in the vite.config.ts ...huh no need to even import them afterwards!
//import Button from "primevue/button"
//import SplitButton from 'primevue/splitbutton';
import { getFileTemplate, downloadDocumentPdf } from '../lib/api/document';

import dropDownBtn  from '../components/ui/dropDownBtn.vue'; //weird that putting in curly braces it complains...
import simpleBtn  from '../components/ui/simpleBtn.vue';
import optionsSelectBtn  from '../components/ui/optionsSelectBtn.vue';

//import aPanel  from '../components/ui/aPanel.vue'; //umm doesnt wrap content as well as Editor tho smh

import aForm from '../components/workflow/aForm.vue';
//import testaPage from '../utils/test'

export default defineComponent({ //weird that dont have to add components prop for the imported components above...smh
  name: 'testPage',
  setup() { 
    //decide on Composition OR Options API..
    //..bof seems can use both but beware!!!
    // with Options gotta use this.variable to access && use in data(){ return{} } 
    // with Composition, can just mix and match methink but have to use return to export methods that will be invoked in template...
    const atoast = useToast()
    const value = ref(null)
    const valueEditor = ref("**FORM 337 Rule 337**\n\n**Notice of Appeal**\n\n**(General Heading \u2014 Use Form 66)**\n\n(_Court seal_)\n\n**Notice of Appeal**\n\nTO THE RESPONDENT:\n\nA LEGAL PROCEEDING HAS BEEN COMMENCED AGAINST YOU by the appellant. The relief claimed by the appellant appears below.\n\nTHIS APPEAL will be heard by the Court at a time and place to be fixed by the Judicial Administrator. Unless the Court directs otherwise, the place of hearing will be as requested by the appellant. The appellant requests that this appeal be heard at (_place where Federal Court of Appeal (or Federal Court) ordinarily sits_).\n\nIF YOU WISH TO OPPOSE THIS APPEAL, to receive notice of any step in the appeal or to be served with any documents in the appeal, you or a solicitor acting for you must prepare a notice of appearance in Form 341A prescribed by the\u00a0[_Federal Courts Rules_](https://laws.justice.gc.ca/eng/regulations/SOR-98-106)\u00a0and serve it on the appellant\u2019s solicitor or, if the appellant is self-represented, on the appellant, WITHIN 10 DAYS after being served with this notice of appeal.\n\nIF YOU INTEND TO SEEK A DIFFERENT DISPOSITION of the order appealed from, you must serve and file a notice of cross-appeal in Form 341B prescribed by the\u00a0[_Federal Courts Rules_](https://laws.justice.gc.ca/eng/regulations/SOR-98-106)\u00a0instead of serving and filing a notice of appearance.\n\nCopies of the\u00a0[_Federal Courts Rules_](https://laws.justice.gc.ca/eng/regulations/SOR-98-106), information concerning the local offices of the Court and other necessary information may be obtained on request to the Administrator of this Court at Ottawa (telephone 613-992-4238) or at any local office.\n\nIF YOU FAIL TO OPPOSE THIS APPEAL, JUDGMENT MAY BE GIVEN IN YOUR ABSENCE AND WITHOUT FURTHER NOTICE TO YOU.\n\n(_Date_)\n\nIssued by:\u00a0(_Registry Officer_)\n\nAddress of local office:\u00a0\n\nTO: (_Name and address of each respondent_)\n\n(_Name and address of every other person required to be served_)\n\n(_Separate page_)\n\n**Appeal**\n\nTHE APPELLANT APPEALS to the Federal Court of Appeal (_or Federal Court_) from the order of (_name of judge, officer or tribunal_) dated (_date_) by which (_details of order under appeal_).\n\nTHE APPELLANT ASKS that (_the relief sought_).\n\nTHE GROUNDS OF APPEAL are as follows: (_Set out the grounds of appeal, including a reference to any statutory provision or rule to be relied on._)\n\n(_If the appellant wishes a tribunal to forward material to the Registry, add the following paragraph:_)\n\nThe appellant requests (_name of the tribunal_) to send a certified copy of the following material that is not in the possession of the appellant but is in the possession of the tribunal to the appellant and to the Registry: (_Specify the particular material._)\n\n(_Date_)\n\n(_Signature of solicitor or appellant_)\n\n(_Name, address and telephone and fax numbers of solicitor or appellant_)\n\n[SOR/2021-151, s. 24](https://laws.justice.gc.ca/eng/regulations/SOR-98-106/page-97.html)")
    const showPnl = ref(false)

    const Pnls = ref([
      {
        id: 1,
        title: 'Do the dishes'
      },
      //{
      //  id: 2,
      //  title: 'Take out the trash'
      //},
    ])

    function showToast(ofType,message) {//'success','Success'
      atoast.add({ severity: ofType, summary: message, detail: message, life: 3000 });
    }

    function save() {
      atoast.add({ severity: 'success', summary: 'Success', detail: 'Data Saved', life: 3000 });
    }

    function doGet() {
      console.log("doGetFile >>",value.value)
    
      if (!value.value) {
        showToast('error',"Gotta have some fileId to fetch")
        return
      } 

      getFileTemplate(value.value).then(
          result => {showToast('success',"YEEEYUH>>"+result.document_id); console.log(result)},
          error => showToast('error',error)
      ).then(() => {value.value = null}) //reset
    }

    function goodNote(val){ 
      return val.replace(/\n/g, '<br />')
    }

    const formattedNote = computed(() => valueEditor.value.replace(/\n/g, '<br />')) 

    //const aFormattedNote = computed(() => valueEditor.value.replace(/\n/g, '<br />')) 

    let nextTodoId = 4
    let tryd = [
      {
        id: 1,
        title: 'wewerwerwer'
      }]

    function downloadTest(){ //prolly no need for data...weird how doesnt use data in backend?
      //console.log("download DOC >>",docId, data)
      let docId = "docId"
      downloadDocumentPdf(docId).then(
        result => {
          console.log("downloadDocumentPdf",result);
          
          //wonder if will work...toSee if can invoke all these
          const url = window.URL.createObjectURL(result);
          const link = document.createElement('a');
          link.href = url;
          link.download = `document_${docId}.pdf`; //this is what forces download...
          link.click();
          window.URL.revokeObjectURL(url);
          
        }, 
        error => console.log("Boooh >> downloadDocumentPdf error",error)
      )
    }
    function doBtnAction(e){
      console.log("doBtnAction",e, nextTodoId);
      //then show the other panel?
      showPnl.value = true
      Pnls.value = [] 
      //gotta clear first to reset splitter 
      // but still bork when dynamic adding panels

      Pnls.value = [...tryd]
      //Pnls.value.push({
      //  id: nextTodoId++,
      //  title: "wewerwerwer"//formattedNote.value
      //})
    }

    const toTest = [
        {
          index: '1',
          field: "(*Insert, as applicable, the full name of party, the Minister of Citizenship and Immigration or each Minister responsible for the administration of the* Immigration and Refugee Protection Act *in respect of the matter for which leave is sought.*)",
        },
        {
          index: '2',
          field: "(*Select the provision under which this application is made.*)",
        },        
        {
          index: '3',
          field: "(*Set out the grounds to be argued, including a reference to any statutory provision or rule to be relied on.*)",
        },  
        {
          index: '4',
          field: "(*Name(s) and address(es) of respondent(s)*)",
        },
        {
          index: '5',
          field: "(_Name and address of every other person required to be served_)",
        }
      ]
    return {
      greeting: 'Hello World!',
      toTest,
      items:[ //comes in handy to pass down to dropdown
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
      doBtnAction,
      showPnl,
      Pnls,
      doGet,
      downloadTest,
      value,
      optionItems:['One-Way','Return'],
      formattedNote
    }
  }
})

</script>