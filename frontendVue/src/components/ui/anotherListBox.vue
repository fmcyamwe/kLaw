<template>
    <div class="card flex justify-center">
        <Listbox
        :options="allFields" 
        multiple 
        checkmark 
        optionLabel="field" 
        class="w-full q-pa-md" 
        @change="onChange"/>
    </div>
    <!--maybe have another side box for answers--toReview**
     <Button v-if="show"
    type="button" 
    label="Save"
    severity="contrast"
    :badge="aBadge"
    @click="doSave"></Button> v-model="selectedOptions" -->
</template>

<style scoped>

</style>
<script setup>
import { ref, watchEffect } from "vue";

//const selectedOptions = ref(); //huh no need for v-model.
const passed = defineProps(['editFields']);
const emit = defineEmits(['isSelected'])


const allFields=ref([])

watchEffect(() => {
   allFields.value = passed?.editFields
   //console.log("watchEffect::anotherListBox", passed) 
});



//const aBadge = computed(() => {return selectedOption.value.length > 0 ? selectedOption.value.length.toString() : ""}) 

//function doSave() {
    //console.log("doSave::myListBox", selectedOption.value)
    //{... selectedOption.value }) //was wrapping it in an object lool //also gotta check for nothing selected
//    emit('saveSelected', selectedOption.value ?? [])  
//}

//function optionClick(ev){ // event: ListboxOptionDblClickEvent
//  console.log("optionClick ?", ev) //umm same as item-click?..prolly but meh
//}


function onChange(ev){ // event: ListboxChangeEvent
  //console.log("anotherListBox::onChange...", ev, selectedOptions.value) // ev.value is the current selected stuff...save?
  emit('isSelected', ev.value)
}
</script>