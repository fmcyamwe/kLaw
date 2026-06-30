<template>
    <div class="card flex justify-center">
        <Listbox v-model="selectedOption" :options="allFields" multiple checkmark optionLabel="field" class="w-full q-pa-md" @change="onChange"/>
    </div>
    <Button v-if="show"
    type="button" 
    label="Save"
    severity="contrast"
    :badge="aBadge"
    @click="doSave"></Button>
</template>

<script setup>
import { ref,computed, watchEffect } from "vue";

const selectedOption = ref([]);
const passed = defineProps(['editFields','showSaveBtn']) ;
const emit = defineEmits(['inFocus', 'saveSelected']) 
//huh no need to pass all functions from parent...

const cities = ref([ //helpful
    { name: 'New York', code: 'NY' },
    { name: 'Rome', code: 'RM' },
    { name: 'London', code: 'LDN' },
    { name: 'Istanbul', code: 'IST' },
    { name: 'Paris', code: 'PRS' }
]);

const allFields=ref([])
const show = ref(true) //default

//onMounted(() => {
    //const passed = defineProps(['editFields']) //defineProps<EditTemplateProps>() //ahh should be above!
    //console.log("onMounted::myListBox", passed) 
//    allFields.value = passed?.editFields 
//});

watchEffect(() => {
   allFields.value = passed?.editFields
   //console.log("watchEffect::myListBox", passed) 
});

watchEffect(() => {
   show.value = passed?.showSaveBtn ?? show.value
   //console.log("watchEffect::myListBox", passed?.showSaveBtn) 
});


const aBadge = computed(() => {return selectedOption.value.length > 0 ? selectedOption.value.length.toString() : ""}) 

function doSave() {
    //console.log("doSave::myListBox", selectedOption.value)
    //{... selectedOption.value }) //was wrapping it in an object lool //also gotta check for nothing selected
    emit('saveSelected', selectedOption.value ?? [])  
}

function optionClick(ev){ // event: ListboxOptionDblClickEvent
  console.log("optionClick ?", ev) //umm same as item-click?..prolly but meh
}

function onChange(ev){ // event: ListboxChangeEvent
  //console.log("myListBox::onChange...", ev) // ev.value is the current selected stuff...save?
  emit('inFocus', ev.value)
}
</script>