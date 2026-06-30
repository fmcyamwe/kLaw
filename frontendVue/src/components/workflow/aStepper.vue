<template>
  <div class="card flex justify-center">
    <Fieldset legend="Header" :toggleable="true">
        <p class="m-0">
            Complete the workflow to generate a custom Document...
        </p>
    </Fieldset>
  </div>
  <div class="card justify-center">
    <Stepper value="1" linear class="basis-[50rem]">
      <StepList>
        <Step value="1">Select from {{ allFields.length }} Fields</Step>
        <Step value="2">Enter Info</Step>
        <!--<Step value="3">Confirm</Step>-->
      </StepList>
      <StepPanels>
        <StepPanel v-slot="{ activateCallback }" value="1">
            <div class="flex flex-col h-48">
                <div class="border-2 border-dashed border-surface-200 dark:border-surface-700 rounded bg-surface-50 dark:bg-surface-950 flex-auto flex justify-center items-center font-medium">
                  <!--<anotherListBox v-if="allFields.length > 0" :editFields="[...allFields]" :showSaveBtn=true @saveSelected="saveSelectedFields" @inFocus="newSelect" />-->
                  <anotherListBox v-if="allFields.length > 0" 
                    :editFields="allFields" 
                    @isSelected="newSelect" 
                  />
                </div>
            </div>
            <div class="flex pt-6 justify-end">
                <Button 
                label="Next" 
                icon="pi pi-arrow-right"
                severity="contrast"
                raised
                :badge="aBadge"
                :disabled="toEdit.length < 1"
                @click="(ev) => { if(onToNext(ev, '2')) {activateCallback('2')} else {showMessage('warn','Forgot something?')} }" />
            </div>
        </StepPanel>
        <StepPanel v-slot="{ activateCallback }" value="2">
          <!--[...toEdit]<div class="flex-col h-48 border-2 border-dashed border-surface-200 flex-auto flex justify-center items-center font-medium" style="overflow:auto;">-->
            <aForm v-if="toEdit.length > 0" 
              :inputs="toEdit" 
              @saveInputInfo="doSaveInputInfo" 
              style="overflow:auto;"/>
            
            <Panel v-else header="Header">
              <p class="m-0">
                  No template fields selected mate!!
              </p>
            </Panel>
          <!--</div>-->
          <div class="flex pt-6 justify-between">
              <Button label="Back" severity="secondary" icon="pi pi-arrow-left" @click="(ev) => { undoToBack(ev); activateCallback('1') }" />
              <div v-if="allGood" class="pt-6">
                <Button label="Generate" severity="secondary" icon="pi pi-sparkles" @click="(ev) => { doGenerate() }" /><!--"activateCallback('2')"-->
              </div>

              <Button
              v-else
              label="Finish"
              icon="pi pi-arrow-right" 
              iconPos="right"
              severity="secondary"
              raised
              @click="(ev) => { if(canMoveTo('3')) { showDoneBtn(true) } else { showMessage('error','Some errors need saving!')} }"  />
          </div>
        </StepPanel>
        <!--<StepPanel v-slot="{ activateCallback }" value="3">
          <div class="flex flex-col h-48">
              <div class="border-2 border-dashed border-surface-200 dark:border-surface-700 rounded bg-surface-50 dark:bg-surface-950 flex-auto flex justify-center items-center font-medium">
                  Confirm eh..should show something lol
              </div>
          </div>
          <div class="pt-6">
              <Button v-if="done" label="Generate" severity="secondary" icon="pi pi-sparkles" @click="(ev) => { emit('generateContent', [... selectedFields]) }" /><!--"activateCallback('2')"--
          </div>
        </StepPanel>-->
      </StepPanels>
    </Stepper>
  </div>
</template>

<style scoped></style>

<script setup>
  //so use this to editFields > fill out info of selected fields > send to backend!

  import { ref, watchEffect,computed } from 'vue';
  import { useToast } from 'primevue/usetoast';

  //import myListBox from '../ui/myListBox.vue';
  import anotherListBox from '../ui/anotherListBox.vue';
  import aForm from './aForm.vue';


  //const showDone = defineProps(['showDoneBtn']); //cant have duplicate calls to defineProps
  const passed = defineProps({
    editFields: Array,
    showGenerateBtn: Boolean //bon gonna calculate this here instead of passed down from parent >>umm too hannoying..also named wrong
  })

  const emit = defineEmits(['saveCompletedFields', 'generateContent'])

  const allFields= ref([])
  const toEdit= ref([]) //used in order to not lose changes..can now be used as is tho youpii less headaches!!
  const canGenerate = ref(false)
  const filledFields = ref([])

  const toast = useToast();


  watchEffect(() => {
    allFields.value = buildStuff() //passed?.editFields
  });


  watchEffect(() => {
    //console.log("watchEffect::aStepper", passed?.showGenerateBtn)
    canGenerate.value = passed?.showGenerateBtn
  });

  function buildStuff(){
    //huh can access passed?.editFields in a function>>yeeeyuh
     //to see if not destructuring when passing down doesnt trigger uneeded updates
    console.log("buildStuff::aStepper")
    let e = []
    if(passed?.editFields && passed?.editFields.length > 0) {
      passed.editFields.forEach((item, index, array) => {
        e.push({...item })
      })
    }

    return e
  }

  const aBadge = computed(() => {return toEdit.value.length > 0 ? toEdit.value.length.toString() : ""}) 


  //watchEffect(() => {
    //lil ridoncu having to have two variables that are essentially the same cause of reactivity breaking smh
    //that's why there was that currentFields var...methink!
    ///WOAH just gotta use watchEffect instead of onMounted...voila!
    //currentFields.value = savedFields.value
    //console.log("watchEffect::aStepper", currentFields.value) 
  //});

  function showMessage(level, message) {
    toast.add({ severity: level, detail: message, life: 5000});
  }

  function newSelect(ev){
    //let spr = [...ev]
    //let a = ev
    //console.log("newSelect::aStepper", spr,a,"\n\n",ev) //should spread? and properly copy? >>meh no diff
    //console.log("newSelect::aStepper", ev)
    toEdit.value = ev
  }

  function doSaveInputInfo(items) {
    
    filledFields.value = [...items] //smh no need to make it as object estii
    //console.log("doSaveInputInfo::aStepper", items)

    emit('saveCompletedFields',filledFields.value)
    //prolly not good idea to do something else after emit
    // ..umm but seems faster and prolly wouldnt need to pass generateBtn prop?
    ///yeah naaah gotta respect data flow
    //canGenerate.value = canMoveOn('3')
  }

  function doGenerate() {
    emit('generateContent', [...filledFields.value]);
  }

  function showDoneBtn(toBool){
      canGenerate.value = toBool //to force save of new info..works for added or empty fields but not with added content in inputText
  }

  //too much calls as computed? yup way too many >>meh 
  const allGood = computed(() => canGenerate.value && canMoveTo('3')) 
  //const ally = ref()
  //watchEffect(() => { //called too much>>>meh same
  //  ally.value = canGenerate.value && canMoveTo('3')
  //});
    
  function checkSameFields(){ 
    //deeper compare in case of backward nav and fields are not the same
    //***this does not guarantee that latest changes are tracked when user have not saved the form to send it up to parent here!!
    //also when nav back re-add previous field, it can look empty but the form still has the previous state...smh
    
    //let hasSame = true

    //toEdit.value.forEach(item => { //prolly inefficient
    //  if()
    //})
  
    for (let item of toEdit.value) {
      let found = filledFields.value.find(itema => itema.index == item.index);
      if(!found){
        console.log("checkSameFields,NOOO >not found",found, item)
        return false
      }
    }

    return true
  }

  function canMoveTo(to){
    //console.log("canMoveTo::aStepper>3",filledFields.value, toEdit.value)
    if(to =='3'){
      //console.log("canMoveOn::aStepper>3",canGenerate.value)
      if (filledFields.value == null || Object.keys(filledFields.value).length === 0) { return false } 
      //also redundant to have :disabled="Object.keys(filledFields.value).length == 0" on btn...prolly..
      if(toEdit.value.length != filledFields.value.length ){
        //prolly didnt save updates either...
        console.log("canMoveOn::aStepper>>ERROR?", toEdit.value.length, filledFields.value.length)
        return false
      }
      return checkSameFields()
      //return true
    }
  }

  function onToNext(ev, to) { //redundant as btn disabled toRemove**
    //console.log("onToNext::aStepper", to, ev)
    return toEdit.value.length > 0 //canMoveOn(to)
  }

  function undoToBack(ev) {
    console.log("undoToBack::aStepper", toEdit.value.length, filledFields.value.length)
    //prolly reset..DEF as doesnt update when going forward again....toReview**
    //could have a confirm dialog?...
    //or reset toEdit? but would be hassle for user? nah?
    showDoneBtn(false)
  }

</script>